from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories import user_repository
from app.repositories.user_repository import find_by_email, find_by_username
from app.schemas.user import UserCreate, UserLogin
from app.security.jwt import create_access_token
from app.security.passwords import hash_password, verify_password


def register_user(user_data: UserCreate, db: Session) -> User | None:

    existing_email = find_by_email(user_data.email, db)
    existing_username = find_by_username(user_data.username, db)

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already taken"
        )

    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hash_password(user_data.password)
    )

    user_repository.save(user, db)

    return user

def login_user(user_data: UserLogin, db: Session) -> str:
    existing_user = user_repository.find_by_email(user_data.email, db)

    if existing_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )


    if not verify_password(user_data.password, existing_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    return create_access_token(existing_user.id)











