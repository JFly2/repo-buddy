from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.pull_request import PullRequest


def find_by_repo_and_number( repository_id: int, github_pr_number: int,db: Session) -> PullRequest | None:
    query = select(PullRequest).where(
        PullRequest.repository_id == repository_id,
        PullRequest.github_pr_number == github_pr_number,
    )
    return db.scalar(query)


def save(pull_request: PullRequest, db: Session) -> PullRequest:
    db.add(pull_request)
    db.commit()
    db.refresh(pull_request)
    return pull_request
