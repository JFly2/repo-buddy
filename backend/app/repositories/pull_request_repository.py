from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PullRequest

class PullRequestRepository:

    def __init__(self, db: Session):
        self.db = db


    def save(self, pull_request: PullRequest) -> PullRequest:
        self.db.add(pull_request)
        self.db.commit()
        self.db.refresh(pull_request)

        return pull_request

    def find_by_repo_and_number(self, repository_id: int, github_pr_number: int) -> PullRequest | None:
        return self.db.scalar(select(PullRequest).where(PullRequest.repository_id == repository_id, PullRequest.github_pr_number == github_pr_number))

    def find_all_by_repository(self, repository_id: int) -> Sequence[PullRequest]:
        return self.db.scalars(select(PullRequest).where(PullRequest.repository_id == repository_id)).all()




