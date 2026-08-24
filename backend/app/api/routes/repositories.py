from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.dependencies.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.repository import RepositoryResponse, CreateRepositoryRequest
from app.services.repository_service import RepositoryService

router = APIRouter(
    prefix = "/api/repositories",
    tags = ["repositories"]
)

@router.post("", response_model=RepositoryResponse)
async def create_repository(
        request: CreateRepositoryRequest,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    repo_service = RepositoryService(db)

    repository = await repo_service.create_repository(
        owner=request.owner,
        name=request.name,
        user= current_user,
    )

    return repository

@router.get("/{github_repo_id}", response_model=RepositoryResponse)
def get_repository(
        github_repo_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    repo_service = RepositoryService(db)

    repository = repo_service.get_repository(github_repo_id,current_user)

    return repository

@router.get("", response_model=list[RepositoryResponse])
def get_all_repositories(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    repo_service = RepositoryService(db)

    repositories = repo_service.get_all_repositories(current_user.id)

    return repositories

@router.delete("/{github_repo_id}", status_code=204)
def delete_repository(
        github_repo_id: int,
        current_user = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    repo_service = RepositoryService(db)
    repo_service.delete_repository(github_repo_id, current_user)

