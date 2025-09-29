from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session
from uuid import UUID
from pydantic import BaseModel, validator
from typing import List, Optional
import logging
import html

from ..database.database import get_db
from ..services.auth_service import get_current_user
from ..services.generation_service import GenerationService
from ..services.llm_service import get_llm_service, LLMService
from ..services.token_service import TokenService
from ..services.pdf_service import get_pdf_service, PDFService
from ..models.models import User, GeneratedCV, Transaction, JobDescription
from ..core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

class CVRequest(BaseModel):
    job_description_id: str
    career_level: str = "Mid-Career Professional"
    length_pages: int = 1

class CVUpdateRequest(BaseModel):
    output_content: str

    @validator('output_content')
    def validate_and_sanitize_content(cls, v):
        # Sanitize first, then validate the sanitized content
        sanitized_content = html.escape(v.strip()) if v else ""

        if not sanitized_content or len(sanitized_content) < settings.cv_min_length:
            raise ValueError(f"CV content must be at least {settings.cv_min_length} characters")
        if len(sanitized_content) > settings.cv_max_length:
            raise ValueError(f"CV content must not exceed {settings.cv_max_length} characters")

        return sanitized_content

class CVResponse(BaseModel):
    id: str
    job_description_id: str
    output_content: str
    career_level: str
    length_pages: int
    version: int
    has_been_edited: bool
    created_at: str
    tokens_used: int

class CVListResponse(BaseModel):
    cvs: List[CVResponse]

@router.post("/", response_model=CVResponse)
async def generate_cv(
    request: CVRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    llm_service: LLMService = Depends(get_llm_service)
):
    """Generate a new CV for the specified job description"""

    try:
        job_description_id = UUID(request.job_description_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid job description ID format"
        )

    # Validate career_level and length_pages
    valid_career_levels = ["Entry-Level", "Mid-Career Professional", "Senior", "Manager", "Executive"]
    if request.career_level not in valid_career_levels:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid career level. Must be one of: {valid_career_levels}"
        )

    valid_page_lengths = [1, 2, 3]
    if request.length_pages not in valid_page_lengths:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid page length. Must be one of: {valid_page_lengths}"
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

    # Build CV prompt
    generation_service = GenerationService(db)

    try:
        prompt = generation_service.build_cv_prompt(
            user_id=current_user.id,
            job_description_id=job_description_id,
            career_level=request.career_level,
            length_pages=request.length_pages
        )
    except Exception as e:
        logger.error(f"Failed to build CV prompt: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to prepare CV data"
        )

    # Create coordinated token debit transaction
    import uuid
    cv_id = uuid.uuid4()

    # Deferred token debit - coordinates with router transaction
    transaction = TokenService.atomic_token_debit(
        user_id=current_user.id,
        tokens_required=1,
        generation_type="cv",
        generation_id=cv_id,
        db=db,
        immediate_commit=False
    )
    # Token is debited in database but not committed yet - will succeed or fail with CV creation

    try:
        # Generate content with LLM
        logger.info(f"Generating CV for user {current_user.id}, job {job_description_id}")
        output_content = await llm_service.generate_content(prompt)

        if not output_content or len(output_content.strip()) < 100:
            raise ValueError("Generated content is too short or empty")

        # Get the next version number for this job description
        latest_cv = db.query(GeneratedCV).filter(
            GeneratedCV.job_description_id == job_description_id,
            GeneratedCV.user_id == current_user.id
        ).order_by(GeneratedCV.version.desc()).first()

        next_version = latest_cv.version + 1 if latest_cv else 1

        # Create and save CV record
        cv = GeneratedCV(
            id=cv_id,
            user_id=current_user.id,
            job_description_id=job_description_id,
            transaction_id=transaction.id,
            input_prompt=prompt,
            output_content=output_content,
            career_level=request.career_level,
            length_pages=request.length_pages,
            version=next_version,
            has_been_edited=False
        )

        db.add(cv)
        # Commit both token debit and CV creation together
        db.commit()
        db.refresh(cv)

        logger.info(f"Successfully generated CV {cv.id}")

    except Exception as e:
        # Generation failed - rollback the uncommitted transaction
        try:
            TokenService.rollback_transaction(transaction, db, was_committed=False)
            logger.info(f"Rolled back token debit for failed CV generation")
        except Exception as rollback_error:
            logger.error(f"Failed to rollback transaction: {str(rollback_error)}")
            # Continue with original error - user will need to contact support

        logger.error(f"LLM generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate CV. Your tokens have been preserved."
        )

    return CVResponse(
        id=str(cv.id),
        job_description_id=str(cv.job_description_id),
        output_content=cv.output_content,
        career_level=cv.career_level,
        length_pages=cv.length_pages,
        version=cv.version,
        has_been_edited=cv.has_been_edited,
        created_at=cv.created_at.isoformat(),
        tokens_used=1
    )

@router.put("/{cv_id}", response_model=CVResponse)
def update_cv(
    cv_id: str,
    request: CVUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an existing CV content and mark as edited"""

    try:
        cv_uuid = UUID(cv_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid CV ID format"
        )

    # Find CV and verify ownership
    cv = db.query(GeneratedCV).filter(
        GeneratedCV.id == cv_uuid,
        GeneratedCV.user_id == current_user.id
    ).first()

    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CV not found"
        )

    # Content is already sanitized by Pydantic validator
    cv.output_content = request.output_content
    cv.has_been_edited = True

    try:
        db.commit()
        db.refresh(cv)
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to update CV: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save CV changes"
        )

    return CVResponse(
        id=str(cv.id),
        job_description_id=str(cv.job_description_id),
        output_content=cv.output_content,
        career_level=cv.career_level,
        length_pages=cv.length_pages,
        version=cv.version,
        has_been_edited=cv.has_been_edited,
        created_at=cv.created_at.isoformat(),
        tokens_used=1
    )

@router.get("/{job_description_id}", response_model=CVListResponse)
def get_cvs(
    job_description_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all CVs for a specific job description"""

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

    # Get all CVs for this job description
    cvs = db.query(GeneratedCV).filter(
        GeneratedCV.job_description_id == job_desc_uuid,
        GeneratedCV.user_id == current_user.id
    ).order_by(GeneratedCV.created_at.desc()).all()

    cv_responses = [
        CVResponse(
            id=str(cv.id),
            job_description_id=str(cv.job_description_id),
            output_content=cv.output_content,
            career_level=cv.career_level,
            length_pages=cv.length_pages,
            version=cv.version,
            has_been_edited=cv.has_been_edited,
            created_at=cv.created_at.isoformat(),
            tokens_used=1
        )
        for cv in cvs
    ]

    return CVListResponse(cvs=cv_responses)

@router.get("/{cv_id}/pdf")
async def download_cv_pdf(
    cv_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    pdf_service: PDFService = Depends(get_pdf_service)
):
    """Download CV as a PDF file"""

    try:
        cv_uuid = UUID(cv_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid CV ID format"
        )

    # Find CV and verify ownership
    cv = db.query(GeneratedCV).filter(
        GeneratedCV.id == cv_uuid,
        GeneratedCV.user_id == current_user.id
    ).first()

    if not cv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="CV not found"
        )

    # Get associated job description for filename generation
    job_desc = db.query(JobDescription).filter(
        JobDescription.id == cv.job_description_id
    ).first()

    if not job_desc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Associated job description not found"
        )

    try:
        # Generate PDF
        pdf_bytes, filename = pdf_service.generate_cv_pdf(
            cv_content=cv.output_content,
            job_title=job_desc.title,
            company=job_desc.company,
            version=cv.version,
            length_pages=cv.length_pages,
            created_at=cv.created_at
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
        logger.error(f"Failed to generate CV PDF: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate PDF"
        )