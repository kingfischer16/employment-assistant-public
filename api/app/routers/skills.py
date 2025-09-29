from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.models.models import User, Skill
from pydantic import BaseModel, validator
from typing import List, Optional
from datetime import date
import uuid

router = APIRouter()

class SkillCreate(BaseModel):
    skill_name: str
    proficiency_level: Optional[str] = None
    years_experience: Optional[int] = None
    last_used_date: Optional[date] = None
    description: Optional[str] = None
    
    @validator('skill_name')
    def validate_skill_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Skill name cannot be empty')
        if len(v.strip()) > 100:
            raise ValueError('Skill name cannot exceed 100 characters')
        return v.strip()
    
    @validator('proficiency_level')
    def validate_proficiency_level(cls, v):
        if v is not None:
            allowed_levels = ['beginner', 'intermediate', 'advanced', 'expert']
            if v.lower() not in allowed_levels:
                raise ValueError(f'Proficiency level must be one of: {", ".join(allowed_levels)}')
            return v.lower()
        return v
    
    @validator('years_experience')
    def validate_years_experience(cls, v):
        if v is not None:
            if v < 0 or v > 50:
                raise ValueError('Years of experience must be between 0 and 50')
        return v
    
    @validator('description')
    def validate_description(cls, v):
        if v is not None:
            if not v.strip():
                raise ValueError('Description cannot be empty if provided')
            if len(v.strip()) > 1000:
                raise ValueError('Description cannot exceed 1000 characters')
            return v.strip()
        return v

class SkillUpdate(BaseModel):
    skill_name: Optional[str] = None
    proficiency_level: Optional[str] = None
    years_experience: Optional[int] = None
    last_used_date: Optional[date] = None
    description: Optional[str] = None
    
    @validator('skill_name')
    def validate_skill_name(cls, v):
        if v is not None:
            if not v.strip():
                raise ValueError('Skill name cannot be empty if provided')
            if len(v.strip()) > 100:
                raise ValueError('Skill name cannot exceed 100 characters')
            return v.strip()
        return v

class SkillResponse(BaseModel):
    id: str
    skill_name: str
    proficiency_level: Optional[str]
    years_experience: Optional[int]
    last_used_date: Optional[date]
    description: Optional[str]

@router.post("/", response_model=SkillResponse)
def create_skill(
    skill: SkillCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_skill = Skill(
        user_id=current_user.id,
        **skill.dict()
    )
    db.add(db_skill)
    try:
        db.commit()
        db.refresh(db_skill)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return SkillResponse(
        id=str(db_skill.id),
        skill_name=db_skill.skill_name,
        proficiency_level=db_skill.proficiency_level,
        years_experience=db_skill.years_experience,
        last_used_date=db_skill.last_used_date,
        description=db_skill.description
    )

@router.get("/", response_model=List[SkillResponse])
def get_skills(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    skills = db.query(Skill).filter(
        Skill.user_id == current_user.id
    ).order_by(Skill.skill_name.asc()).all()
    
    return [
        SkillResponse(
            id=str(skill.id),
            skill_name=skill.skill_name,
            proficiency_level=skill.proficiency_level,
            years_experience=skill.years_experience,
            last_used_date=skill.last_used_date,
            description=skill.description
        )
        for skill in skills
    ]

@router.put("/{skill_id}", response_model=SkillResponse)
def update_skill(
    skill_id: str,
    skill_update: SkillUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate UUID format
    try:
        skill_uuid = uuid.UUID(skill_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid skill ID format")
    
    # Get skill record
    db_skill = db.query(Skill).filter(
        Skill.id == skill_uuid,
        Skill.user_id == current_user.id
    ).first()
    
    if not db_skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    # Update fields
    update_data = skill_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_skill, field, value)
    
    try:
        db.commit()
        db.refresh(db_skill)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return SkillResponse(
        id=str(db_skill.id),
        skill_name=db_skill.skill_name,
        proficiency_level=db_skill.proficiency_level,
        years_experience=db_skill.years_experience,
        last_used_date=db_skill.last_used_date,
        description=db_skill.description
    )

@router.get("/{skill_id}", response_model=SkillResponse)
def get_skill(
    skill_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate UUID format
    try:
        skill_uuid = uuid.UUID(skill_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid skill ID format")
    
    # Get skill record
    db_skill = db.query(Skill).filter(
        Skill.id == skill_uuid,
        Skill.user_id == current_user.id
    ).first()
    
    if not db_skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    return SkillResponse(
        id=str(db_skill.id),
        skill_name=db_skill.skill_name,
        proficiency_level=db_skill.proficiency_level,
        years_experience=db_skill.years_experience,
        last_used_date=db_skill.last_used_date,
        description=db_skill.description
    )

@router.delete("/{skill_id}")
def delete_skill(
    skill_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate UUID format
    try:
        skill_uuid = uuid.UUID(skill_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid skill ID format")
    
    # Get skill record
    db_skill = db.query(Skill).filter(
        Skill.id == skill_uuid,
        Skill.user_id == current_user.id
    ).first()
    
    if not db_skill:
        raise HTTPException(status_code=404, detail="Skill not found")
    
    db.delete(db_skill)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return {"message": "Skill deleted successfully"}