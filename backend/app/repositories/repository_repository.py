from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.repository import Repository


def find_by_github_id(github_repo_id: int, db: Session) -> Repository | None:
    return db.scalar(select(Repository).where(Repository.github_repo_id == github_repo_id))


def find_all_by_user_id(user_id: int, db: Session) -> list[Repository]:
    return list(db.scalars(select(Repository).where(Repository.user_id == user_id)).all())


def save(repository: Repository, db: Session) -> Repository:
    db.add(repository)
    db.commit()
    db.refresh(repository)
    return repository
