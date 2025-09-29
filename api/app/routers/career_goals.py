from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.models.models import User, CareerGoal
from pydantic import BaseModel, validator
from typing import List, Optional
import uuid

router = APIRouter()

class CareerGoalCreate(BaseModel):
    goal_type: str
    title: str
    description: Optional[str] = None
    timeline: Optional[str] = None
    category: Optional[str] = None
    
    @validator('goal_type')
    def validate_goal_type(cls, v):
        if not v or not v.strip():
            raise ValueError('Goal type cannot be empty')
        allowed_types = ['short-term', 'long-term']
        if v.lower() not in allowed_types:
            raise ValueError(f'Goal type must be one of: {", ".join(allowed_types)}')
        return v.lower()
    
    @validator('title')
    def validate_title(cls, v):
        if not v or not v.strip():
            raise ValueError('Title cannot be empty')
        if len(v.strip()) > 150:
            raise ValueError('Title cannot exceed 150 characters')
        return v.strip()
    
    # Description field removed from validation

class CareerGoalUpdate(BaseModel):
    goal_type: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    timeline: Optional[str] = None
    category: Optional[str] = None

class CareerGoalResponse(BaseModel):
    id: str
    goal_type: str
    title: str
    description: Optional[str]
    timeline: Optional[str]
    category: Optional[str]

@router.post("/", response_model=CareerGoalResponse)
def create_career_goal(
    goal: CareerGoalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    goal_data = goal.dict()
    goal_data['description'] = None  # Always set to null
    db_goal = CareerGoal(
        user_id=current_user.id,
        **goal_data
    )
    db.add(db_goal)
    try:
        db.commit()
        db.refresh(db_goal)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return CareerGoalResponse(
        id=str(db_goal.id),
        goal_type=db_goal.goal_type,
        title=db_goal.title,
        description=db_goal.description,
        timeline=db_goal.timeline,
        category=db_goal.category
    )

@router.get("/", response_model=List[CareerGoalResponse])
def get_career_goals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    goals = db.query(CareerGoal).filter(
        CareerGoal.user_id == current_user.id
    ).order_by(CareerGoal.goal_type.asc(), CareerGoal.title.asc()).all()
    
    return [
        CareerGoalResponse(
            id=str(goal.id),
            goal_type=goal.goal_type,
            title=goal.title,
            description=goal.description,
            timeline=goal.timeline,
            category=goal.category
        )
        for goal in goals
    ]

@router.put("/{goal_id}", response_model=CareerGoalResponse)
def update_career_goal(
    goal_id: str,
    goal_update: CareerGoalUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        goal_uuid = uuid.UUID(goal_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid goal ID format")
    
    db_goal = db.query(CareerGoal).filter(
        CareerGoal.id == goal_uuid,
        CareerGoal.user_id == current_user.id
    ).first()
    
    if not db_goal:
        raise HTTPException(status_code=404, detail="Career goal not found")
    
    update_data = goal_update.dict(exclude_unset=True)
    update_data['description'] = None  # Always set to null
    for field, value in update_data.items():
        setattr(db_goal, field, value)
    
    try:
        db.commit()
        db.refresh(db_goal)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return CareerGoalResponse(
        id=str(db_goal.id),
        goal_type=db_goal.goal_type,
        title=db_goal.title,
        description=db_goal.description,
        timeline=db_goal.timeline,
        category=db_goal.category
    )

@router.delete("/{goal_id}")
def delete_career_goal(
    goal_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        goal_uuid = uuid.UUID(goal_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid goal ID format")
    
    db_goal = db.query(CareerGoal).filter(
        CareerGoal.id == goal_uuid,
        CareerGoal.user_id == current_user.id
    ).first()
    
    if not db_goal:
        raise HTTPException(status_code=404, detail="Career goal not found")
    
    db.delete(db_goal)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Database constraint error")
    
    return {"message": "Career goal deleted successfully"}