from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from pydantic import BaseModel
from typing import List, Optional
import asyncio
import logging

from ..database.database import get_db
from ..services.auth_service import get_current_user
from ..services.generation_service import GenerationService
from ..services.llm_service import get_llm_service, LLMService
from ..services.token_service import TokenService
from ..models.models import User, GeneratedEvaluation, Transaction, JobDescription

logger = logging.getLogger(__name__)

router = APIRouter()

class EvaluationRequest(BaseModel):
    job_description_id: str

class EvaluationResponse(BaseModel):
    id: str
    job_description_id: str
    output_content: str
    version: int
    created_at: str
    tokens_used: int

class EvaluationListResponse(BaseModel):
    evaluations: List[EvaluationResponse]




@router.post("/", response_model=EvaluationResponse)
async def generate_evaluation(
    request: EvaluationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    llm_service: LLMService = Depends(get_llm_service)
):
    """Generate a new job evaluation for the specified job description"""
    
    try:
        job_description_id = UUID(request.job_description_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid job description ID format"
        )
    
    # Verify job description exists and belongs to user
    job_desc = db.query(JobDescription).filter(
        JobDescription.id == job_description_id,
        JobDescription.user_id == current_user.id
    ).first()
    
    if not job_desc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Check LLM service configuration
    if not llm_service.is_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="LLM service is not configured. Please contact administrator."
        )
    
    # Build evaluation prompt first
    generation_service = GenerationService(db)
    
    try:
        prompt = generation_service.build_evaluation_prompt(
            user_id=current_user.id,
            job_description_id=job_description_id
        )
    except Exception as e:
        logger.error(f"Failed to build evaluation prompt: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to prepare evaluation data"
        )
    
    # Create coordinated token debit transaction
    import uuid
    evaluation_id = uuid.uuid4()

    # Deferred token debit - coordinates with router transaction
    transaction = TokenService.atomic_token_debit(
        user_id=current_user.id,
        tokens_required=1,
        generation_type="evaluation",
        generation_id=evaluation_id,
        db=db,
        immediate_commit=False
    )
    # Token is debited in database but not committed yet - will succeed or fail with evaluation creation

    try:
        # Generate content with LLM
        logger.info(f"Generating evaluation for user {current_user.id}, job {job_description_id}")
        output_content = await llm_service.generate_content(prompt)

        if not output_content or len(output_content.strip()) < 50:
            raise ValueError("Generated content is too short or empty")

        # Get the next version number for this job description
        latest_evaluation = db.query(GeneratedEvaluation).filter(
            GeneratedEvaluation.job_description_id == job_description_id,
            GeneratedEvaluation.user_id == current_user.id
        ).order_by(GeneratedEvaluation.version.desc()).first()

        next_version = latest_evaluation.version + 1 if latest_evaluation else 1

        # Create and save evaluation record
        evaluation = GeneratedEvaluation(
            id=evaluation_id,  # Use the same ID we used for the transaction
            user_id=current_user.id,
            job_description_id=job_description_id,
            transaction_id=transaction.id,
            input_prompt=prompt,
            output_content=output_content,
            version=next_version
        )

        db.add(evaluation)
        # Commit both token debit and evaluation creation together
        db.commit()
        db.refresh(evaluation)

        logger.info(f"Successfully generated evaluation {evaluation.id}")

    except Exception as e:
        # Generation failed - rollback the uncommitted transaction
        try:
            TokenService.rollback_transaction(transaction, db, was_committed=False)
            logger.info(f"Rolled back token debit for failed evaluation generation")
        except Exception as rollback_error:
            logger.error(f"Failed to rollback transaction: {str(rollback_error)}")
            # Continue with original error - user will need to contact support

        logger.error(f"LLM generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate evaluation. Your tokens have been preserved."
        )
    
    return EvaluationResponse(
        id=str(evaluation.id),
        job_description_id=str(evaluation.job_description_id),
        output_content=evaluation.output_content,
        version=evaluation.version,
        created_at=evaluation.created_at.isoformat(),
        tokens_used=1
    )

@router.get("/{job_description_id}", response_model=EvaluationListResponse)
def get_evaluations(
    job_description_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all evaluations for a specific job description"""
    
    try:
        job_desc_uuid = UUID(job_description_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid job description ID format"
        )
    
    # Verify job description belongs to user
    job_desc = db.query(JobDescription).filter(
        JobDescription.id == job_desc_uuid,
        JobDescription.user_id == current_user.id
    ).first()
    
    if not job_desc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Get all evaluations for this job description
    evaluations = db.query(GeneratedEvaluation).filter(
        GeneratedEvaluation.job_description_id == job_desc_uuid,
        GeneratedEvaluation.user_id == current_user.id
    ).order_by(GeneratedEvaluation.created_at.desc()).all()
    
    evaluation_responses = [
        EvaluationResponse(
            id=str(eval.id),
            job_description_id=str(eval.job_description_id),
            output_content=eval.output_content,
            version=eval.version,
            created_at=eval.created_at.isoformat(),
            tokens_used=1
        )
        for eval in evaluations
    ]
    
    return EvaluationListResponse(evaluations=evaluation_responses)