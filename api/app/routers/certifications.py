from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.models.models import User, Certification
from pydantic import BaseModel, validator
from typing import List, Optional
from datetime import date
import uuid

router = APIRouter()

class CertificationCreate(BaseModel):
    certification_name: str
    issuing_organization: str
    issue_date: date
    expiry_date: Optional[date] = None
    credential_id: Optional[str] = None
    verification_url: Optional[str] = None
    description: Optional[str] = None
    
    @validator('certification_name')
    def validate_certification_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Certification name cannot be empty')
        if len(v.strip()) > 150:
            raise ValueError('Certification name cannot exceed 150 characters')
        return v.strip()
    
    @validator('issuing_organization')
    def validate_issuing_organization(cls, v):
        if not v or not v.strip():
            raise ValueError('Issuing organization cannot be empty')
        if len(v.strip()) > 150:
            raise ValueError('Issuing organization cannot exceed 150 characters')
        return v.strip()
    
    @validator('expiry_date')
    def validate_expiry_date(cls, v, values):
        if v and 'issue_date' in values and values['issue_date']:
            if v < values['issue_date']:
                raise ValueError('Expiry date cannot be before issue date')
        return v
    
    @validator('description')
    def validate_description(cls, v):
        if v is not None:
            if len(v.strip()) > 200:
                raise ValueError('Description cannot exceed 200 characters')
            return v.strip() if v.strip() else None
        return v

class CertificationUpdate(BaseModel):
    certification_name: Optional[str] = None
    issuing_organization: Optional[str] = None
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    credential_id: Optional[str] = None
    verification_url: Optional[str] = None
    description: Optional[str] = None

class CertificationResponse(BaseModel):
    id: str
    certification_name: str
    issuing_organization: str
    issue_date: date
    expiry_date: Optional[date]
    credential_id: Optional[str]
    verification_url: Optional[str]
    description: Optional[str]

@router.post("/", response_model=CertificationResponse)
def create_certification(
    certification: CertificationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_certification = Certification(
        user_id=current_user.id,
        **certification.dict()
    )
    db.add(db_certification)
    try:
        db.commit()
        db.refresh(db_certification)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return CertificationResponse(
        id=str(db_certification.id),
        certification_name=db_certification.certification_name,
        issuing_organization=db_certification.issuing_organization,
        issue_date=db_certification.issue_date,
        expiry_date=db_certification.expiry_date,
        credential_id=db_certification.credential_id,
        verification_url=db_certification.verification_url,
        description=db_certification.description
    )

@router.get("/", response_model=List[CertificationResponse])
def get_certifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    certifications = db.query(Certification).filter(
        Certification.user_id == current_user.id
    ).order_by(Certification.issue_date.desc()).all()
    
    return [
        CertificationResponse(
            id=str(cert.id),
            certification_name=cert.certification_name,
            issuing_organization=cert.issuing_organization,
            issue_date=cert.issue_date,
            expiry_date=cert.expiry_date,
            credential_id=cert.credential_id,
            verification_url=cert.verification_url,
            description=cert.description
        )
        for cert in certifications
    ]

@router.put("/{certification_id}", response_model=CertificationResponse)
def update_certification(
    certification_id: str,
    certification_update: CertificationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        certification_uuid = uuid.UUID(certification_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid certification ID format")
    
    db_certification = db.query(Certification).filter(
        Certification.id == certification_uuid,
        Certification.user_id == current_user.id
    ).first()
    
    if not db_certification:
        raise HTTPException(status_code=404, detail="Certification not found")
    
    update_data = certification_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_certification, field, value)
    
    try:
        db.commit()
        db.refresh(db_certification)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return CertificationResponse(
        id=str(db_certification.id),
        certification_name=db_certification.certification_name,
        issuing_organization=db_certification.issuing_organization,
        issue_date=db_certification.issue_date,
        expiry_date=db_certification.expiry_date,
        credential_id=db_certification.credential_id,
        verification_url=db_certification.verification_url,
        description=db_certification.description
    )

@router.delete("/{certification_id}")
def delete_certification(
    certification_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        certification_uuid = uuid.UUID(certification_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid certification ID format")
    
    db_certification = db.query(Certification).filter(
        Certification.id == certification_uuid,
        Certification.user_id == current_user.id
    ).first()
    
    if not db_certification:
        raise HTTPException(status_code=404, detail="Certification not found")
    
    db.delete(db_certification)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return {"message": "Certification deleted successfully"}