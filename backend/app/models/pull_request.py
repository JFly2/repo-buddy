from datetime import UTC, datetime

from sqlalchemy.orm import Mapped,mapped_column,relationship
from sqlalchemy import ForeignKey, UniqueConstraint, Integer, String, DateTime,Text
from app.database import Base

class PullRequest(Base):
    __tablename__ = "pull_requests"
    __table_args__ = (UniqueConstraint(
        "repository_id",
        "github_pr_number",
        name = "uq_pull_requests_repo_number"
    ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    repository_id: Mapped[int] = mapped_column(
        ForeignKey("repositories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    github_pr_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    author: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    head_sha: Mapped[str] = mapped_column(
        String(64),
        nullable=False
    )

    head_branch: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    base_branch: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    state: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default= lambda: datetime.now(UTC),
        onupdate= lambda: datetime.now(UTC),
        nullable=False
    )

    diff: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    repository = relationship("Repository", back_populates="pull_requests")

    reviews = relationship("Review", back_populates= "pull_request", cascade="all, delete-orphan")










