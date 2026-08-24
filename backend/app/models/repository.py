from datetime import UTC, datetime
from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Repository(Base):
    __tablename__ = "repositories"
    __table_args__ = (
        UniqueConstraint("github_repo_id", name="uq_repositories_github_repo_id"),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )
    github_repo_id: Mapped[int] = mapped_column(
        nullable=False,
        index=True
    )
    owner: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    full_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # The user who added/watches this repository in Repo Buddy.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id",
        ondelete="CASCADE"),
        nullable=False,
        index=True
    )


    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda :datetime.now(UTC),
        nullable=False
    )

    user = relationship("User", back_populates="repositories")

    pull_requests = relationship("PullRequest", back_populates="repository", cascade="all, delete-orphan")







