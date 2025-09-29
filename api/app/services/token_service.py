from sqlalchemy.orm import Session
from sqlalchemy import text
from uuid import UUID
from fastapi import HTTPException, status
from typing import Dict
import logging

from ..models.models import Transaction, User

logger = logging.getLogger(__name__)


class TokenService:
    """Service for managing user token operations with atomic database-level balance management"""

    @staticmethod
    def get_user_token_balance(user_id: UUID, db: Session) -> int:
        """Get current token balance for user from the users table

        Args:
            user_id: User UUID
            db: Database session
        Returns:
            Current token balance
        """
        user = db.query(User).filter(User.id == user_id).first()
        return user.token_balance if user else 0

    @staticmethod
    def get_user_token_balance_locked(user_id: UUID, db: Session) -> int:
        """Get current token balance for user with row locking for transactional operations

        Args:
            user_id: User UUID
            db: Database session
        Returns:
            Current token balance
        """
        user = db.query(User).filter(User.id == user_id).with_for_update().first()
        return user.token_balance if user else 0

    @staticmethod
    def atomic_token_debit(
        user_id: UUID,
        tokens_required: int,
        generation_type: str,
        generation_id: UUID,
        db: Session,
        immediate_commit: bool = True
    ) -> Transaction:
        """Atomically check balance and debit tokens using database-level operations

        Args:
            user_id: User UUID
            tokens_required: Number of tokens to debit
            generation_type: Type of generation (cv, cover_letter, evaluation)
            generation_id: UUID of the generation record
            db: Database session
            immediate_commit: If True, commit immediately. If False, defer commit to caller.
        """
        try:
            # Use database-level atomic operation with balance constraint
            # This prevents race conditions at the database level
            result = db.execute(
                text("""
                UPDATE users
                SET token_balance = token_balance - :tokens_required
                WHERE id = :user_id AND token_balance >= :tokens_required
                RETURNING token_balance + :tokens_required as old_balance, token_balance as new_balance
                """),
                {
                    "user_id": user_id,
                    "tokens_required": tokens_required
                }
            )

            row = result.fetchone()
            if not row:
                # Either user doesn't exist or insufficient balance
                # Query to determine which case and provide appropriate error
                user = db.query(User).filter(User.id == user_id).first()
                if not user:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="User not found"
                    )
                else:
                    # Insufficient balance
                    generation_names = {
                        "cv": "CV",
                        "cover_letter": "cover letter",
                        "evaluation": "evaluation"
                    }
                    generation_name = generation_names.get(generation_type, generation_type)

                    raise HTTPException(
                        status_code=status.HTTP_402_PAYMENT_REQUIRED,
                        detail=f"Insufficient tokens. You have {user.token_balance} tokens but need {tokens_required} to generate a {generation_name}."
                    )

            # Create transaction record for audit trail
            transaction = Transaction(
                user_id=user_id,
                transaction_type="debit",
                tokens=-tokens_required,
                balance_after=row.new_balance,
                generation_type=generation_type,
                generation_id=generation_id,
                successful=True
            )

            db.add(transaction)

            if immediate_commit:
                db.commit()  # Commit immediately - truly atomic with balance update
                db.refresh(transaction)
                logger.info(f"Successfully debited {tokens_required} tokens from user {user_id}. Balance: {row.old_balance} -> {row.new_balance}")
            else:
                # Flush to get the transaction ID but don't commit yet
                db.flush()
                db.refresh(transaction)
                logger.info(f"Prepared token debit of {tokens_required} tokens from user {user_id}. Balance: {row.old_balance} -> {row.new_balance} (deferred commit)")

            return transaction

        except HTTPException:
            # HTTPExceptions are expected (user not found, insufficient balance)
            raise
        except Exception as e:
            db.rollback()  # Rollback on unexpected errors
            logger.error(f"Failed to process atomic token debit: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process token payment"
            )

    @staticmethod
    def credit_tokens(
        user_id: UUID,
        tokens_to_credit: int,
        reason: str,
        db: Session,
        generation_type: str = None,
        generation_id: UUID = None
    ) -> Transaction:
        """Credit tokens to a user's balance atomically"""
        try:
            # Atomic credit to user balance
            result = db.execute(
                text("""
                UPDATE users
                SET token_balance = token_balance + :tokens_to_credit
                WHERE id = :user_id
                RETURNING token_balance - :tokens_to_credit as old_balance, token_balance as new_balance
                """),
                {
                    "user_id": user_id,
                    "tokens_to_credit": tokens_to_credit
                }
            )

            row = result.fetchone()
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )

            # Create transaction record for audit trail
            transaction = Transaction(
                user_id=user_id,
                transaction_type="credit",
                tokens=tokens_to_credit,
                balance_after=row.new_balance,
                generation_type=generation_type,
                generation_id=generation_id,
                successful=True,
                reason=reason
            )

            db.add(transaction)
            db.commit()  # Commit immediately - truly atomic
            db.refresh(transaction)

            logger.info(f"Successfully credited {tokens_to_credit} tokens to user {user_id}. New balance: {row.new_balance}")
            return transaction

        except HTTPException:
            raise
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to credit tokens: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to credit tokens"
            )

    @staticmethod
    def rollback_transaction(transaction: Transaction, db: Session, was_committed: bool = True) -> None:
        """Rollback a failed transaction by crediting tokens back to user

        Args:
            transaction: The transaction to rollback
            db: Database session
            was_committed: True if transaction was committed, False if it needs to be rolled back
        """
        try:
            if was_committed:
                # Transaction was already committed, need to create compensating credit
                TokenService.credit_tokens(
                    user_id=transaction.user_id,
                    tokens_to_credit=abs(transaction.tokens),
                    reason="Refund for failed generation",
                    db=db,
                    generation_type=transaction.generation_type,
                    generation_id=transaction.generation_id
                )

                # Mark original transaction as failed
                transaction.successful = False
                transaction.reason = "Generation failed - tokens refunded"
                db.add(transaction)  # Update the transaction
                db.commit()

                logger.info(f"Successfully rolled back committed transaction {transaction.id}")
            else:
                # Transaction wasn't committed yet, just rollback the session
                db.rollback()
                logger.info(f"Rolled back uncommitted transaction for user {transaction.user_id}")

        except Exception as e:
            logger.error(f"Failed to rollback transaction: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process token refund"
            )