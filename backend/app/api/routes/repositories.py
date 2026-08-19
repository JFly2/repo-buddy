from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.repositories.repository_repository import find_all_by_user_id
from app.schemas.repository import RepositoryResponse


router = APIRouter(
    prefix="/api/repositories",
    tags=["repositories"],
)


@router.get("", response_model=list[RepositoryResponse])
def get_repositories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return find_all_by_user_id(current_user.id, db)
