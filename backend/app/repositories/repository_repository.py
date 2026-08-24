from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Repository


class RepositoryRepository:

    def __init__(self, db: Session):
        self.db = db

    def save(self, repository: Repository) -> Repository:
        self.db.add(repository)
        self.db.commit()
        self.db.refresh(repository)

        return repository

    def find_by_github_id(self, github_repo_id: int) -> Repository | None:
        return self.db.scalar(
            select(Repository).where(
                Repository.github_repo_id == github_repo_id
            )
        )

    def find_all_by_user(self, user_id: int) -> Sequence[Repository]:
        return self.db.scalars(
            select(Repository).where(
                Repository.user_id == user_id
            )
        ).all()

    def delete(self, repository: Repository) -> None:
        self.db.delete(repository)
        self.db.commit()

