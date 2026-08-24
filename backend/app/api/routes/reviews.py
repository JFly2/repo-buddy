from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.dependencies.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.repositories.pull_request_repository import PullRequestRepository
from app.repositories.review_repository import ReviewRepository
from app.schemas.review import ReviewResponse
from app.services.repository_service import RepositoryService
from app.services.review_service import ReviewService

router = APIRouter(
    prefix= "/api/repositories",
    tags = ["reviews"]
)

@router.post("/{github_repo_id}/pull-requests/{pr_number}/reviews", response_model=ReviewResponse)
async def create_review(
        github_repo_id: int,
        pr_number: int,
        current_user: User = Depends(get_current_user),
        db: Session =  Depends(get_db)
):

    repo_service = RepositoryService(db)

    repository = repo_service.get_repository(github_repo_id, current_user)

    pr_repo = PullRequestRepository(db)

    pull_request = pr_repo.find_by_repo_and_number(repository.id, pr_number)

    if pull_request is None:
        raise HTTPException(
            status_code=404,
            detail= "Pull request does not exist"
        )

    review_service = ReviewService(db)

    review = await review_service.review_pull_request(pull_request)

    return review


@router.get("/{github_repo_id}/pull-requests/{pr_number}/reviews", response_model=ReviewResponse)
def get_review(
        github_repo_id: int,
        pr_number: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):

    repo_service = RepositoryService(db)

    repository = repo_service.get_repository(github_repo_id, current_user)

    pr_repo = PullRequestRepository(db)

    pull_request = pr_repo.find_by_repo_and_number(repository.id, pr_number)

    if pull_request is None:
        raise HTTPException(
            status_code=404,
            detail="Pull request does not exist"
        )

    review_repo = ReviewRepository(db)

    review = review_repo.find_by_pull_request_and_sha(pull_request.id, pull_request.head_sha)

    if review is None:
        raise HTTPException(
            status_code=404,
            detail="This pull request has not been reviewed yet"
        )

    return review


