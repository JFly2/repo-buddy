from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


def find_by_email(email: str, db: Session) -> User | None:
    query = select(User).where(User.email == email)
    return db.scalar(query)

def find_by_id(user_id: int, db: Session) -> User | None:
    return db.get(User, user_id)

def find_by_username(username: str, db: Session) -> User | None:
    query = select(User).where(User.username == username)
    return db.scalar(query)

def save(user: User, db: Session) -> User:
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
