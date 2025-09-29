from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session
from uuid import UUID
from pydantic import BaseModel, validator
from typing import List, Optional
import asyncio
import logging
import html

from ..database.database import get_db
from ..services.auth_service import get_current_user
from ..services.generation_service import GenerationService
from ..services.llm_service import get_llm_service, LLMService
from ..services.token_service import TokenService
from ..services.pdf_service import get_pdf_service, PDFService
from ..models.models import User, GeneratedCoverLetter, Transaction, JobDescription
from ..core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

class CoverLetterRequest(BaseModel):
    job_description_id: str
    style: str = "professional"
    length_words: int = 150

class CoverLetterUpdateRequest(BaseModel):
    output_content: str

    @validator('output_content')
    def validate_and_sanitize_content(cls, v):
        # Sanitize first, then validate the sanitized content
        sanitized_content = html.escape(v.strip()) if v else ""

        if not sanitized_content or len(sanitized_content) < settings.cover_letter_min_length:
            raise ValueError(f"Cover letter content must be at least {settings.cover_letter_min_length} characters")
        if len(sanitized_content) > settings.cover_letter_max_length:
            raise ValueError(f"Cover letter content must not exceed {settings.cover_letter_max_length} characters")

        return sanitized_content

class CoverLetterResponse(BaseModel):
    id: str
    job_description_id: str
    output_content: str
    style: str
    length_words: int
    version: int
    has_been_edited: bool
    created_at: str
    tokens_used: int

class CoverLetterListResponse(BaseModel):
    cover_letters: List[CoverLetterResponse]




@router.post("/", response_model=CoverLetterResponse)
async def generate_cover_letter(
    request: CoverLetterRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    llm_service: LLMService = Depends(get_llm_service)
):
    """Generate a new cover letter for the specified job description"""

    try:
        job_description_id = UUID(request.job_description_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid job description ID format"
        )

    # Validate style and length_words
    valid_styles = ["professional", "enthusiastic", "creative"]
    if request.style not in valid_styles:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid style. Must be one of: {valid_styles}"
        )

    valid_length_ranges = {
        50: (50, 100),   # Very Short
        100: (100, 150), # Short
        150: (150, 200), # Medium
        200: (200, 250)  # Long
    }

    if request.length_words not in valid_length_ranges:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid length. Must be one of: {list(valid_length_ranges.keys())}"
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

    # Build cover letter prompt
    generation_service = GenerationService(db)

    try:
        prompt = generation_service.build_cover_letter_prompt(
            user_id=current_user.id,
            job_description_id=job_description_id,
            style=request.style,
            length_words=request.length_words
        )
    except Exception as e:
        logger.error(f"Failed to build cover letter prompt: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to prepare cover letter data"
        )

    # Create coordinated token debit transaction
    import uuid
    cover_letter_id = uuid.uuid4()

    # Deferred token debit - coordinates with router transaction
    transaction = TokenService.atomic_token_debit(
        user_id=current_user.id,
        tokens_required=1,
        generation_type="cover_letter",
        generation_id=cover_letter_id,
        db=db,
        immediate_commit=False
    )
    # Token is debited in database but not committed yet - will succeed or fail with cover letter creation

    try:
        # Generate content with LLM
        logger.info(f"Generating cover letter for user {current_user.id}, job {job_description_id}")
        output_content = await llm_service.generate_content(prompt)

        if not output_content or len(output_content.strip()) < 20:
            raise ValueError("Generated content is too short or empty")

        # Get the next version number for this job description
        latest_cover_letter = db.query(GeneratedCoverLetter).filter(
            GeneratedCoverLetter.job_description_id == job_description_id,
            GeneratedCoverLetter.user_id == current_user.id
        ).order_by(GeneratedCoverLetter.version.desc()).first()

        next_version = latest_cover_letter.version + 1 if latest_cover_letter else 1

        # Create and save cover letter record
        cover_letter = GeneratedCoverLetter(
            id=cover_letter_id,
            user_id=current_user.id,
            job_description_id=job_description_id,
            transaction_id=transaction.id,
            input_prompt=prompt,
            output_content=output_content,
            style=request.style,
            length_words=request.length_words,
            version=next_version,
            has_been_edited=False
        )

        db.add(cover_letter)
        # Commit both token debit and cover letter creation together
        db.commit()
        db.refresh(cover_letter)

        logger.info(f"Successfully generated cover letter {cover_letter.id}")

    except Exception as e:
        # Generation failed - rollback the uncommitted transaction
        try:
            TokenService.rollback_transaction(transaction, db, was_committed=False)
            logger.info(f"Rolled back token debit for failed cover letter generation")
        except Exception as rollback_error:
            logger.error(f"Failed to rollback transaction: {str(rollback_error)}")
            # Continue with original error - user will need to contact support

        logger.error(f"LLM generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate cover letter. Your tokens have been preserved."
        )

    return CoverLetterResponse(
        id=str(cover_letter.id),
        job_description_id=str(cover_letter.job_description_id),
        output_content=cover_letter.output_content,
        style=cover_letter.style,
        length_words=cover_letter.length_words,
        version=cover_letter.version,
        has_been_edited=cover_letter.has_been_edited,
        created_at=cover_letter.created_at.isoformat(),
        tokens_used=1
    )

@router.put("/{cover_letter_id}", response_model=CoverLetterResponse)
def update_cover_letter(
    cover_letter_id: str,
    request: CoverLetterUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an existing cover letter content and mark as edited"""

    try:
        cover_letter_uuid = UUID(cover_letter_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid cover letter ID format"
        )

    # Find cover letter and verify ownership
    cover_letter = db.query(GeneratedCoverLetter).filter(
        GeneratedCoverLetter.id == cover_letter_uuid,
        GeneratedCoverLetter.user_id == current_user.id
    ).first()

    if not cover_letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cover letter not found"
        )

    # Content is already sanitized by Pydantic validator
    cover_letter.output_content = request.output_content
    cover_letter.has_been_edited = True

    try:
        db.commit()
        db.refresh(cover_letter)
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to update cover letter: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save cover letter changes"
        )

    return CoverLetterResponse(
        id=str(cover_letter.id),
        job_description_id=str(cover_letter.job_description_id),
        output_content=cover_letter.output_content,
        style=cover_letter.style,
        length_words=cover_letter.length_words,
        version=cover_letter.version,
        has_been_edited=cover_letter.has_been_edited,
        created_at=cover_letter.created_at.isoformat(),
        tokens_used=1
    )

@router.get("/{job_description_id}", response_model=CoverLetterListResponse)
def get_cover_letters(
    job_description_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all cover letters for a specific job description"""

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

    # Get all cover letters for this job description
    cover_letters = db.query(GeneratedCoverLetter).filter(
        GeneratedCoverLetter.job_description_id == job_desc_uuid,
        GeneratedCoverLetter.user_id == current_user.id
    ).order_by(GeneratedCoverLetter.created_at.desc()).all()

    cover_letter_responses = [
        CoverLetterResponse(
            id=str(cl.id),
            job_description_id=str(cl.job_description_id),
            output_content=cl.output_content,
            style=cl.style,
            length_words=cl.length_words,
            version=cl.version,
            has_been_edited=cl.has_been_edited,
            created_at=cl.created_at.isoformat(),
            tokens_used=1
        )
        for cl in cover_letters
    ]

    return CoverLetterListResponse(cover_letters=cover_letter_responses)

@router.get("/{cover_letter_id}/pdf")
async def download_cover_letter_pdf(
    cover_letter_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    pdf_service: PDFService = Depends(get_pdf_service)
):
    """Download cover letter as a PDF file"""

    try:
        cover_letter_uuid = UUID(cover_letter_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid cover letter ID format"
        )

    # Find cover letter and verify ownership
    cover_letter = db.query(GeneratedCoverLetter).filter(
        GeneratedCoverLetter.id == cover_letter_uuid,
        GeneratedCoverLetter.user_id == current_user.id
    ).first()

    if not cover_letter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cover letter not found"
        )

    # Get associated job description for filename generation
    job_desc = db.query(JobDescription).filter(
        JobDescription.id == cover_letter.job_description_id
    ).first()

    if not job_desc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated job description not found"
        )

    try:
        # Generate PDF
        pdf_bytes, filename = pdf_service.generate_cover_letter_pdf(
            content=cover_letter.output_content,
            job_title=job_desc.title,
            company=job_desc.company,
            version=cover_letter.version,
            length_words=cover_letter.length_words,
            created_at=cover_letter.created_at
        )

        # Return PDF with proper headers for download
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "Content-Length": str(len(pdf_bytes))
            }
        )

    except Exception as e:
        logger.error(f"Failed to generate cover letter PDF: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate PDF"
        )