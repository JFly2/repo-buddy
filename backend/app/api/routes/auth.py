from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.auth import TokenResponse
from app.schemas.user import UserCreate, UserResponse, UserLogin
from app.services.auth_service import register_user, login_user

router = APIRouter(
    prefix="/api/auth",
    tags=["auth"]
)


@router.post("/register", response_model=UserResponse, status_code=201)
def register(
        user_data: UserCreate,
        db: Session = Depends(get_db)
):
    return register_user(user_data, db)

@router.post("/login", response_model=TokenResponse)
def login(
        user_data: UserLogin,
        db: Session = Depends(get_db)
):
    token = login_user(user_data, db)

    return {
        "access_token": token,
        "token_type": "bearer"
    }

@router.get("/me", response_model=UserResponse)
def get_me(
        current_user: User = Depends(get_current_user)
):
    return current_user
