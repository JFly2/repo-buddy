from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import Review
from typing import Sequence

class ReviewRepository:

    def __init__(self, db: Session):
        self.db = db

    def save(self, review: Review) -> Review:
        self.db.add(review)
        self.db.commit()
        self.db.refresh(review)

        return review

    def find_by_id(self, review_id: int) -> Review | None:
        return self.db.scalar(select(Review).where(Review.id == review_id))

    def find_all_by_pull_request(self, pull_request_id: int) -> Sequence[Review]:
        return self.db.scalars(select(Review).where(Review.pull_request_id == pull_request_id)).all()

    def find_by_pull_request_and_sha(self, pull_request_id, head_sha):
        return self.db.scalar(select(Review).where(Review.pull_request_id == pull_request_id, Review.head_sha == head_sha))















