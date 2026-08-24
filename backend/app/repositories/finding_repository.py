from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import Finding, Review
from typing import Sequence


class FindingRepository:

    def __init__(self, db: Session):
        self.db = db

    def save(self, finding: Finding) -> Finding:
        self.db.add(finding)
        self.db.commit()
        self.db.refresh(finding)

        return finding

    def find_by_id(self, finding_id: int) -> Finding | None:
        return self.db.scalar(select(Finding).where(Finding.id == finding_id))

    def find_all_by_review(self, review_id: int) -> Sequence[Finding]:
        return self.db.scalars(select(Finding).where(Finding.review_id == review_id)).all()












