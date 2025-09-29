from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.models.models import User, EmploymentHistory
from app.utils.sanitizer import sanitize_job_title, sanitize_company_name, sanitize_general_text
from pydantic import BaseModel, validator
from typing import List, Optional
from datetime import date
import uuid

router = APIRouter()

class EmploymentHistoryCreate(BaseModel):
    job_title: str
    company: str
    start_date: date
    end_date: Optional[date] = None
    responsibilities: Optional[str] = None
    achievements: Optional[str] = None
    employment_type: Optional[str] = None
    salary_range: Optional[str] = None
    
    @validator('job_title')
    def validate_job_title(cls, v):
        if not v or not v.strip():
            raise ValueError('Job title cannot be empty')
        sanitized = sanitize_job_title(v)
        if len(sanitized) == 0:
            raise ValueError('Job title contains invalid content')
        return sanitized
    
    @validator('company')
    def validate_company(cls, v):
        if not v or not v.strip():
            raise ValueError('Company cannot be empty')
        sanitized = sanitize_company_name(v)
        if len(sanitized) == 0:
            raise ValueError('Company name contains invalid content')
        return sanitized
    
    @validator('responsibilities')
    def validate_responsibilities(cls, v):
        if v is not None:
            if not v.strip():
                raise ValueError('Responsibilities cannot be empty if provided')
            sanitized = sanitize_general_text(v, max_length=5000)
            if len(sanitized) == 0:
                raise ValueError('Responsibilities contain invalid content')
            return sanitized
        return v
    
    @validator('achievements')
    def validate_achievements(cls, v):
        if v is not None:
            if not v.strip():
                raise ValueError('Achievements cannot be empty if provided')
            sanitized = sanitize_general_text(v, max_length=3000)
            if len(sanitized) == 0:
                raise ValueError('Achievements contain invalid content')
            return sanitized
        return v
    
    @validator('end_date')
    def validate_dates(cls, v, values):
        if 'start_date' in values and values['start_date'] and v:
            if v < values['start_date']:
                raise ValueError('End date cannot be before start date')
        return v

class EmploymentHistoryUpdate(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    responsibilities: Optional[str] = None
    achievements: Optional[str] = None
    employment_type: Optional[str] = None
    salary_range: Optional[str] = None
    
    @validator('job_title')
    def validate_job_title(cls, v):
        if v is not None:
            if not v.strip():
                raise ValueError('Job title cannot be empty if provided')
            if len(v.strip()) > 100:
                raise ValueError('Job title cannot exceed 100 characters')
            return v.strip()
        return v
    
    @validator('company')
    def validate_company(cls, v):
        if v is not None:
            if not v.strip():
                raise ValueError('Company cannot be empty if provided')
            if len(v.strip()) > 100:
                raise ValueError('Company name cannot exceed 100 characters')
            return v.strip()
        return v

class EmploymentHistoryResponse(BaseModel):
    id: str
    job_title: str
    company: str
    start_date: date
    end_date: Optional[date]
    responsibilities: Optional[str]
    achievements: Optional[str]
    employment_type: Optional[str]
    salary_range: Optional[str]

@router.post("/", response_model=EmploymentHistoryResponse)
def create_employment_history(
    employment: EmploymentHistoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_employment = EmploymentHistory(
        user_id=current_user.id,
        **employment.dict()
    )
    db.add(db_employment)
    try:
        db.commit()
        db.refresh(db_employment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return EmploymentHistoryResponse(
        id=str(db_employment.id),
        job_title=db_employment.job_title,
        company=db_employment.company,
        start_date=db_employment.start_date,
        end_date=db_employment.end_date,
        responsibilities=db_employment.responsibilities,
        achievements=db_employment.achievements,
        employment_type=db_employment.employment_type,
        salary_range=db_employment.salary_range
    )

@router.get("/", response_model=List[EmploymentHistoryResponse])
def get_employment_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    employment_records = db.query(EmploymentHistory).filter(
        EmploymentHistory.user_id == current_user.id
    ).order_by(EmploymentHistory.start_date.desc()).all()
    
    return [
        EmploymentHistoryResponse(
            id=str(emp.id),
            job_title=emp.job_title,
            company=emp.company,
            start_date=emp.start_date,
            end_date=emp.end_date,
            responsibilities=emp.responsibilities,
            achievements=emp.achievements,
            employment_type=emp.employment_type,
            salary_range=emp.salary_range
        )
        for emp in employment_records
    ]

@router.put("/{employment_id}", response_model=EmploymentHistoryResponse)
def update_employment_history(
    employment_id: str,
    employment_update: EmploymentHistoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate UUID format
    try:
        employment_uuid = uuid.UUID(employment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid employment ID format")
    
    # Get employment record
    db_employment = db.query(EmploymentHistory).filter(
        EmploymentHistory.id == employment_uuid,
        EmploymentHistory.user_id == current_user.id
    ).first()
    
    if not db_employment:
        raise HTTPException(status_code=404, detail="Employment record not found")
    
    # Update fields
    update_data = employment_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_employment, field, value)
    
    try:
        db.commit()
        db.refresh(db_employment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return EmploymentHistoryResponse(
        id=str(db_employment.id),
        job_title=db_employment.job_title,
        company=db_employment.company,
        start_date=db_employment.start_date,
        end_date=db_employment.end_date,
        responsibilities=db_employment.responsibilities,
        achievements=db_employment.achievements,
        employment_type=db_employment.employment_type,
        salary_range=db_employment.salary_range
    )

@router.get("/{employment_id}", response_model=EmploymentHistoryResponse)
def get_employment_record(
    employment_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate UUID format
    try:
        employment_uuid = uuid.UUID(employment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid employment ID format")
    
    # Get employment record
    db_employment = db.query(EmploymentHistory).filter(
        EmploymentHistory.id == employment_uuid,
        EmploymentHistory.user_id == current_user.id
    ).first()
    
    if not db_employment:
        raise HTTPException(status_code=404, detail="Employment record not found")
    
    return EmploymentHistoryResponse(
        id=str(db_employment.id),
        job_title=db_employment.job_title,
        company=db_employment.company,
        start_date=db_employment.start_date,
        end_date=db_employment.end_date,
        responsibilities=db_employment.responsibilities,
        achievements=db_employment.achievements,
        employment_type=db_employment.employment_type,
        salary_range=db_employment.salary_range
    )

@router.delete("/{employment_id}")
def delete_employment_record(
    employment_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate UUID format
    try:
        employment_uuid = uuid.UUID(employment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid employment ID format")
    
    # Get employment record
    db_employment = db.query(EmploymentHistory).filter(
        EmploymentHistory.id == employment_uuid,
        EmploymentHistory.user_id == current_user.id
    ).first()
    
    if not db_employment:
        raise HTTPException(status_code=404, detail="Employment record not found")
    
    db.delete(db_employment)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return {"message": "Employment record deleted successfully"}