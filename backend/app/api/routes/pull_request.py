from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.dependencies.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.services.repository_service import RepositoryService
from app.services.pull_request_service import PullRequestService
from app.schemas.pull_request import PullRequestResponse

router = APIRouter(
    prefix="/api/repositories",
    tags = ["pull-requests"]
)

@router.post("/{github_repo_id}/pull-requests/{pr_number}", response_model=PullRequestResponse)
async def sync_pull_request(
        github_repo_id: int,
        pr_number: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    repo_service = RepositoryService(db)

    repository = repo_service.get_repository(github_repo_id, current_user)

    pr_service = PullRequestService(db)

    pull_request = await pr_service.sync_pull_request(repository, pr_number)

    return pull_request

@router.get("/{github_repo_id}/pull-requests", response_model=list[PullRequestResponse])
def find_all_by_repository(
        github_repo_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    repo_service = RepositoryService(db)

    repository = repo_service.get_repository(
        github_repo_id,
        current_user
    )

    pr_service = PullRequestService(db)

    return pr_service.find_all_by_repository(repository.id)

