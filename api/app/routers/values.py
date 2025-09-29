from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.models.models import User, Value
from pydantic import BaseModel, validator
from typing import List, Optional
import uuid

router = APIRouter()

class ValueCreate(BaseModel):
    value_name: str
    importance_rating: int
    description: Optional[str] = None
    
    @validator('value_name')
    def validate_value_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Value name cannot be empty')
        if len(v.strip()) > 100:
            raise ValueError('Value name cannot exceed 100 characters')
        return v.strip()
    
    @validator('importance_rating')
    def validate_importance_rating(cls, v):
        if v < 1 or v > 5:
            raise ValueError('Importance rating must be between 1 and 5')
        return v
    
    @validator('description')
    def validate_description(cls, v):
        if v is not None:
            if len(v.strip()) > 500:
                raise ValueError('Description cannot exceed 500 characters')
            return v.strip() if v.strip() else None
        return v

class ValueUpdate(BaseModel):
    value_name: Optional[str] = None
    importance_rating: Optional[int] = None
    description: Optional[str] = None
    
    @validator('importance_rating')
    def validate_importance_rating(cls, v):
        if v is not None:
            if v < 1 or v > 5:
                raise ValueError('Importance rating must be between 1 and 5')
        return v

class ValueResponse(BaseModel):
    id: str
    value_name: str
    importance_rating: int
    description: Optional[str]

@router.post("/", response_model=ValueResponse)
def create_value(
    value: ValueCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    value_data = value.dict()
    value_data['description'] = None  # Always set to null
    db_value = Value(
        user_id=current_user.id,
        **value_data
    )
    db.add(db_value)
    try:
        db.commit()
        db.refresh(db_value)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return ValueResponse(
        id=str(db_value.id),
        value_name=db_value.value_name,
        importance_rating=db_value.importance_rating,
        description=db_value.description
    )

@router.get("/", response_model=List[ValueResponse])
def get_values(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    values = db.query(Value).filter(
        Value.user_id == current_user.id
    ).order_by(Value.importance_rating.desc(), Value.value_name.asc()).all()
    
    return [
        ValueResponse(
            id=str(value.id),
            value_name=value.value_name,
            importance_rating=value.importance_rating,
            description=value.description
        )
        for value in values
    ]

@router.put("/{value_id}", response_model=ValueResponse)
def update_value(
    value_id: str,
    value_update: ValueUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        value_uuid = uuid.UUID(value_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid value ID format")
    
    db_value = db.query(Value).filter(
        Value.id == value_uuid,
        Value.user_id == current_user.id
    ).first()
    
    if not db_value:
        raise HTTPException(status_code=404, detail="Value not found")
    
    update_data = value_update.dict(exclude_unset=True)
    update_data['description'] = None  # Always set to null
    for field, value in update_data.items():
        setattr(db_value, field, value)
    
    try:
        db.commit()
        db.refresh(db_value)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return ValueResponse(
        id=str(db_value.id),
        value_name=db_value.value_name,
        importance_rating=db_value.importance_rating,
        description=db_value.description
    )

@router.delete("/{value_id}")
def delete_value(
    value_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        value_uuid = uuid.UUID(value_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid value ID format")
    
    db_value = db.query(Value).filter(
        Value.id == value_uuid,
        Value.user_id == current_user.id
    ).first()
    
    if not db_value:
        raise HTTPException(status_code=404, detail="Value not found")
    
    db.delete(db_value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return {"message": "Value deleted successfully"}