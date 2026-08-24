from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import User
from app.schemas.user import UserCreate, UserLogin
from app.repositories.user_repository import UserRepository
from app.security.jwt import create_access_token
from app.security.passwords import hash_password, verify_password


class AuthService:

    def __init__(self, db: Session):
        self.db = db


    def register_user(self, request: UserCreate) -> User:
        user_repo = UserRepository(self.db)

        existing_email = user_repo.find_by_email(request.email)
        existing_username = user_repo.find_by_username(request.username)

        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email or username already exists"
            )

        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email or username already exists"
            )

        hashed_password = hash_password(request.password)

        user = User (
            email = request.email,
            username = request.username,
            hashed_password = hashed_password
        )

        user_repo.save(user)

        return user

    def login_user(self, login_response: UserLogin) -> dict:
        user_repo = UserRepository(self.db)

        existing_user = user_repo.find_by_email(login_response.email)

        if existing_user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email does not exist"
            )

        if not verify_password(login_response.password, existing_user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        jwt_token = create_access_token(existing_user.id)

        return jwt_token
















