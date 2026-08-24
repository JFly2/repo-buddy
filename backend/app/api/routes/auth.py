from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.user import UserCreate,UserLogin, UserResponse
from app.schemas.auth import TokenResponse
from app.services.auth_service import AuthService

router = APIRouter(
    prefix="/api/auth",
    tags=["auth"]
)

@router.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):

    auth_serv = AuthService(db)

    return auth_serv.register_user(user_data)

@router.post("/login", response_model=TokenResponse)
def login(user_data: UserLogin, db: Session = Depends(get_db)):

    auth_serv = AuthService(db)

    token = auth_serv.login_user(user_data)

    return {
        "access_token": token,
        "token_type": "bearer"
    }



