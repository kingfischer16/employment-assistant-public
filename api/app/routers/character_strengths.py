from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.models.models import User, CharacterStrength
from pydantic import BaseModel, validator
from typing import List, Optional
import uuid

router = APIRouter()

class CharacterStrengthCreate(BaseModel):
    strength_name: str
    description: Optional[str] = None
    self_rating: Optional[int] = None
    
    @validator('strength_name')
    def validate_strength_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Strength name cannot be empty')
        if len(v.strip()) > 100:
            raise ValueError('Strength name cannot exceed 100 characters')
        return v.strip()
    
    @validator('self_rating')
    def validate_self_rating(cls, v):
        if v is not None:
            if v < 1 or v > 5:
                raise ValueError('Self rating must be between 1 and 5')
        return v
    
    @validator('description')
    def validate_description(cls, v):
        if v is not None:
            if len(v.strip()) > 200:
                raise ValueError('Description cannot exceed 200 characters')
            return v.strip() if v.strip() else None
        return v

class CharacterStrengthUpdate(BaseModel):
    strength_name: Optional[str] = None
    description: Optional[str] = None
    self_rating: Optional[int] = None

class CharacterStrengthResponse(BaseModel):
    id: str
    strength_name: str
    description: Optional[str]
    self_rating: Optional[int]

@router.post("/", response_model=CharacterStrengthResponse)
def create_character_strength(
    strength: CharacterStrengthCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_strength = CharacterStrength(
        user_id=current_user.id,
        **strength.dict()
    )
    db.add(db_strength)
    try:
        db.commit()
        db.refresh(db_strength)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return CharacterStrengthResponse(
        id=str(db_strength.id),
        strength_name=db_strength.strength_name,
        description=db_strength.description,
        self_rating=db_strength.self_rating
    )

@router.get("/", response_model=List[CharacterStrengthResponse])
def get_character_strengths(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    strengths = db.query(CharacterStrength).filter(
        CharacterStrength.user_id == current_user.id
    ).order_by(CharacterStrength.strength_name.asc()).all()
    
    return [
        CharacterStrengthResponse(
            id=str(strength.id),
            strength_name=strength.strength_name,
            description=strength.description,
            self_rating=strength.self_rating
        )
        for strength in strengths
    ]

@router.put("/{strength_id}", response_model=CharacterStrengthResponse)
def update_character_strength(
    strength_id: str,
    strength_update: CharacterStrengthUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        strength_uuid = uuid.UUID(strength_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid strength ID format")
    
    db_strength = db.query(CharacterStrength).filter(
        CharacterStrength.id == strength_uuid,
        CharacterStrength.user_id == current_user.id
    ).first()
    
    if not db_strength:
        raise HTTPException(status_code=404, detail="Character strength not found")
    
    update_data = strength_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_strength, field, value)
    
    try:
        db.commit()
        db.refresh(db_strength)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return CharacterStrengthResponse(
        id=str(db_strength.id),
        strength_name=db_strength.strength_name,
        description=db_strength.description,
        self_rating=db_strength.self_rating
    )

@router.delete("/{strength_id}")
def delete_character_strength(
    strength_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        strength_uuid = uuid.UUID(strength_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid strength ID format")
    
    db_strength = db.query(CharacterStrength).filter(
        CharacterStrength.id == strength_uuid,
        CharacterStrength.user_id == current_user.id
    ).first()
    
    if not db_strength:
        raise HTTPException(status_code=404, detail="Character strength not found")
    
    db.delete(db_strength)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return {"message": "Character strength deleted successfully"}