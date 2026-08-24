from datetime import datetime, UTC
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String, Text, DateTime, Integer
from app.database import Base

class Review(Base):
    __tablename__ = "reviews"

    id:Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    pull_request_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("pull_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String(60),
        nullable=False
    )

    summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    model_name: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda : datetime.now(UTC),
        nullable=False
    )

    head_sha: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    pull_request = relationship("PullRequest", back_populates="reviews")

    findings = relationship("Finding", back_populates="review", cascade="all, delete-orphan")

    


