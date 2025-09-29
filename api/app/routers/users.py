from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.services.auth_service import get_current_user
from app.services.token_service import TokenService
from app.models.models import User
from pydantic import BaseModel

router = APIRouter()

class UserProfile(BaseModel):
    id: str
    email: str
    full_name: str
    token_balance: int

@router.get("/me", response_model=UserProfile)
def read_user_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Use simplified TokenService method - reads directly from users table
    balance = TokenService.get_user_token_balance(current_user.id, db)

    return UserProfile(
        id=str(current_user.id),
        email=current_user.email,
        full_name=current_user.full_name,
        token_balance=balance
    )