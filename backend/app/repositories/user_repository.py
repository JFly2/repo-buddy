
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import User

class UserRepository:

    def __init__(self, db: Session):
        self.db=db

    def find_by_email(self, email) -> User | None:
        return self.db.scalar(
            select(User).where(User.email == email)
        )

    def find_by_username(self, username) -> User | None:
        return self.db.scalar(
            select(User).where(User.username == username)
        )

    def find_by_id(self, id) -> User | None:
        return self.db.scalar(
            select(User).where(User.id == id)
        )

    def save(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        return user
