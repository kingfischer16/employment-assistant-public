from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.models.models import User, JobDescription
from app.utils.sanitizer import sanitize_job_title, sanitize_company_name, sanitize_job_description, sanitize_url
from app.services.web_scraping_service import web_scraping_service
from pydantic import BaseModel, validator, model_validator
from typing import List, Optional, Dict, Any
from uuid import UUID
import json

print("APPLICATIONS ROUTER LOADED - MODULE IMPORT SUCCESSFUL")

router = APIRouter()

class JobDescriptionCreateBase(BaseModel):
    title: Optional[str] = ""
    company: Optional[str] = ""
    description: Optional[str] = ""
    company_url: Optional[str] = None
    job_url: Optional[str] = None
    import_from_url: Optional[str] = None

class JobDescriptionCreate(JobDescriptionCreateBase):
    @validator('company_url')
    def validate_company_url(cls, v):
        if v is None or len(v.strip()) == 0:
            return None
        sanitized = sanitize_url(v)
        return sanitized

    @validator('job_url')
    def validate_job_url(cls, v):
        if v is None or len(v.strip()) == 0:
            return None
        sanitized = sanitize_url(v)
        return sanitized

class JobDescriptionUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    description: Optional[str] = None
    company_url: Optional[str] = None
    job_url: Optional[str] = None
    
    @validator('title')
    def validate_title(cls, v):
        if v is not None:
            if len(v.strip()) == 0:
                raise ValueError('Title cannot be empty')
            sanitized = sanitize_job_title(v)
            if len(sanitized) == 0:
                raise ValueError('Title contains invalid content')
            return sanitized
        return v

    @validator('company')
    def validate_company(cls, v):
        if v is not None:
            if len(v.strip()) == 0:
                raise ValueError('Company cannot be empty')
            sanitized = sanitize_company_name(v)
            if len(sanitized) == 0:
                raise ValueError('Company name contains invalid content')
            return sanitized
        return v

    @validator('description')
    def validate_description(cls, v):
        if v is not None:
            if len(v.strip()) == 0:
                raise ValueError('Description cannot be empty')
            sanitized = sanitize_job_description(v)
            if len(sanitized) == 0:
                raise ValueError('Description contains invalid content')
            return sanitized
        return v

    @validator('company_url')
    def validate_company_url_update(cls, v):
        if v is not None and len(v.strip()) > 0:
            sanitized = sanitize_url(v)
            return sanitized
        return v

    @validator('job_url')
    def validate_job_url_update(cls, v):
        if v is not None and len(v.strip()) > 0:
            sanitized = sanitize_url(v)
            return sanitized
        return v

class JobDescriptionResponse(BaseModel):
    id: str
    title: str
    company: str
    description: str
    company_url: Optional[str]
    job_url: Optional[str]
    created_at: str


@router.post("/", response_model=JobDescriptionResponse)
def create_job_application(
    data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    from fastapi import HTTPException
    import sys

    print("ENDPOINT CALLED - START OF FUNCTION", file=sys.stderr, flush=True)
    print(f"DEBUG: Received data: {data}", file=sys.stderr, flush=True)

    # Check if this is an import request
    import_from_url = data.get('import_from_url', '').strip() if data.get('import_from_url') else ''

    if import_from_url:
        try:
            result = web_scraping_service.extract_job_description(import_from_url)
            print(f"DEBUG: Scraping result: {result}", file=sys.stderr, flush=True)
            if result['success']:
                # Use imported data, but allow user overrides
                user_title = data.get('title', '').strip() if data.get('title') else ''
                user_company = data.get('company', '').strip() if data.get('company') else ''
                user_description = data.get('description', '').strip() if data.get('description') else ''

                title = user_title if user_title else result['title']
                company = user_company if user_company else result['company']
                description = user_description if user_description else result['description']
                job_url = import_from_url
                company_url = data.get('company_url')

                print(f"DEBUG: Final values - title: '{title}', company: '{company}', description length: {len(description) if description else 0}", file=sys.stderr, flush=True)
            else:
                # Check if this is a helpful specific error message
                error_msg = result['error']
                if any(phrase in error_msg.lower() for phrase in ['dynamic content', 'authentication', 'single page', 'search results page', 'anti-bot protection']):
                    # Pass through helpful messages without generic prefix
                    raise HTTPException(status_code=400, detail=error_msg)
                else:
                    # Use generic prefix for generic errors
                    raise HTTPException(status_code=400, detail=f"Failed to import from URL: {error_msg}")
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to import from URL: {str(e)}")
    else:
        # Normal creation without import - validate required fields
        title = data.get('title', '').strip()
        company = data.get('company', '').strip()
        description = data.get('description', '').strip()

        if not title:
            raise HTTPException(status_code=400, detail="Title is required")
        if not company:
            raise HTTPException(status_code=400, detail="Company is required")
        if not description:
            raise HTTPException(status_code=400, detail="Description is required")

        title = sanitize_job_title(title)
        company = sanitize_company_name(company)
        description = sanitize_job_description(description)
        job_url = data.get('job_url')
        company_url = data.get('company_url')

    # Final validation that we have content
    if not title or not title.strip():
        raise HTTPException(status_code=400, detail="Could not obtain a valid job title")
    if not company or not company.strip():
        raise HTTPException(status_code=400, detail="Could not obtain a valid company name")
    if not description or not description.strip():
        raise HTTPException(status_code=400, detail="Could not obtain a valid job description")

    db_job_desc = JobDescription(
        user_id=current_user.id,
        title=title,
        company=company,
        description=description,
        company_url=company_url,
        job_url=job_url
    )
    db.add(db_job_desc)
    db.commit()
    db.refresh(db_job_desc)

    return JobDescriptionResponse(
        id=str(db_job_desc.id),
        title=db_job_desc.title,
        company=db_job_desc.company,
        description=db_job_desc.description,
        company_url=db_job_desc.company_url,
        job_url=db_job_desc.job_url,
        created_at=db_job_desc.created_at.isoformat()
    )

@router.get("/", response_model=List[JobDescriptionResponse])
def get_user_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    job_descriptions = db.query(JobDescription).filter(JobDescription.user_id == current_user.id).all()
    return [
        JobDescriptionResponse(
            id=str(job.id),
            title=job.title,
            company=job.company,
            description=job.description,
            company_url=job.company_url,
            job_url=job.job_url,
            created_at=job.created_at.isoformat()
        )
        for job in job_descriptions
    ]

@router.get("/{job_id}", response_model=JobDescriptionResponse)
def get_job_application(
    job_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    job_desc = db.query(JobDescription).filter(
        JobDescription.id == job_id,
        JobDescription.user_id == current_user.id
    ).first()
    
    if not job_desc:
        raise HTTPException(status_code=404, detail="Job application not found")
    
    return JobDescriptionResponse(
        id=str(job_desc.id),
        title=job_desc.title,
        company=job_desc.company,
        description=job_desc.description,
        company_url=job_desc.company_url,
        job_url=job_desc.job_url,
        created_at=job_desc.created_at.isoformat()
    )

@router.put("/{job_id}", response_model=JobDescriptionResponse)
def update_job_application(
    job_id: UUID,
    job_update: JobDescriptionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    job_desc = db.query(JobDescription).filter(
        JobDescription.id == job_id,
        JobDescription.user_id == current_user.id
    ).first()
    
    if not job_desc:
        raise HTTPException(status_code=404, detail="Job application not found")
    
    update_data = job_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(job_desc, field, value)
    
    db.commit()
    db.refresh(job_desc)
    
    return JobDescriptionResponse(
        id=str(job_desc.id),
        title=job_desc.title,
        company=job_desc.company,
        description=job_desc.description,
        company_url=job_desc.company_url,
        job_url=job_desc.job_url,
        created_at=job_desc.created_at.isoformat()
    )

@router.delete("/{job_id}")
def delete_job_application(
    job_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    job_desc = db.query(JobDescription).filter(
        JobDescription.id == job_id,
        JobDescription.user_id == current_user.id
    ).first()

    if not job_desc:
        raise HTTPException(status_code=404, detail="Job application not found")

    db.delete(job_desc)
    db.commit()

    return {"message": "Job application deleted successfully"}


