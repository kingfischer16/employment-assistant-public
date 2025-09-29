from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.models.models import User, CulturePreference
from pydantic import BaseModel, validator
from typing import List, Optional
import uuid

router = APIRouter()

class CulturePreferenceCreate(BaseModel):
    preference_type: str
    description: Optional[str] = None
    importance_level: Optional[str] = None
    
    @validator('preference_type')
    def validate_preference_type(cls, v):
        if not v or not v.strip():
            raise ValueError('Preference type cannot be empty')
        return v.strip()
    
    # Description field removed from validation
    
    @validator('importance_level')
    def validate_importance_level(cls, v):
        if v is not None:
            allowed_levels = ['must-have', 'preferred', 'nice-to-have']
            if v.lower() not in allowed_levels:
                raise ValueError(f'Importance level must be one of: {", ".join(allowed_levels)}')
            return v.lower()
        return v

class CulturePreferenceUpdate(BaseModel):
    preference_type: Optional[str] = None
    description: Optional[str] = None
    importance_level: Optional[str] = None

class CulturePreferenceResponse(BaseModel):
    id: str
    preference_type: str
    description: Optional[str]
    importance_level: Optional[str]

@router.post("/", response_model=CulturePreferenceResponse)
def create_culture_preference(
    preference: CulturePreferenceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    preference_data = preference.dict()
    preference_data['description'] = None  # Always set to null
    db_preference = CulturePreference(
        user_id=current_user.id,
        **preference_data
    )
    db.add(db_preference)
    try:
        db.commit()
        db.refresh(db_preference)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return CulturePreferenceResponse(
        id=str(db_preference.id),
        preference_type=db_preference.preference_type,
        description=db_preference.description,
        importance_level=db_preference.importance_level
    )

@router.get("/", response_model=List[CulturePreferenceResponse])
def get_culture_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    preferences = db.query(CulturePreference).filter(
        CulturePreference.user_id == current_user.id
    ).all()
    
    return [
        CulturePreferenceResponse(
            id=str(pref.id),
            preference_type=pref.preference_type,
            description=pref.description,
            importance_level=pref.importance_level
        )
        for pref in preferences
    ]

@router.put("/{preference_id}", response_model=CulturePreferenceResponse)
def update_culture_preference(
    preference_id: str,
    preference_update: CulturePreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        preference_uuid = uuid.UUID(preference_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid preference ID format")
    
    db_preference = db.query(CulturePreference).filter(
        CulturePreference.id == preference_uuid,
        CulturePreference.user_id == current_user.id
    ).first()
    
    if not db_preference:
        raise HTTPException(status_code=404, detail="Culture preference not found")
    
    update_data = preference_update.dict(exclude_unset=True)
    update_data['description'] = None  # Always set to null
    for field, value in update_data.items():
        setattr(db_preference, field, value)
    
    try:
        db.commit()
        db.refresh(db_preference)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return CulturePreferenceResponse(
        id=str(db_preference.id),
        preference_type=db_preference.preference_type,
        description=db_preference.description,
        importance_level=db_preference.importance_level
    )

@router.delete("/{preference_id}")
def delete_culture_preference(
    preference_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        preference_uuid = uuid.UUID(preference_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid preference ID format")
    
    db_preference = db.query(CulturePreference).filter(
        CulturePreference.id == preference_uuid,
        CulturePreference.user_id == current_user.id
    ).first()
    
    if not db_preference:
        raise HTTPException(status_code=404, detail="Culture preference not found")
    
    db.delete(db_preference)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return {"message": "Culture preference deleted successfully"}