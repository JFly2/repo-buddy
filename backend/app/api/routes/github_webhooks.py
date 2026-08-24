from app.database import get_db
from app.integrations.github.webhook import verify_github_signature
from fastapi import Request, HTTPException, status, APIRouter, Depends

from app.repositories.repository_repository import RepositoryRepository
from app.services.pull_request_service import PullRequestService
from app.services.review_service import ReviewService

router = APIRouter(
    prefix= "/api/github",
    tags= ["github-webhooks"]
)

@router.post("/webhooks")
async def github_webhook(request: Request, db = Depends(get_db)):

    body = await request.body()

    signature = request.headers.get("X-Hub-Signature-256")

    if not verify_github_signature(body, signature):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Github signature"
        )

    event_type = request.headers.get("X-Github-Event")

    if event_type != "pull_request":
        return "accepted"

    payload = await request.json()

    action = payload["action"]

    if action not in ["opened", "reopened","synchronize"]:
        return "accepted"

    github_repo_id = payload["repository"]["id"]
    pr_number = payload["pull_request"]["number"]


    repo_repository = RepositoryRepository(db)

    repository = repo_repository.find_by_github_id(github_repo_id)

    if repository is None:
        return "accepted"

    pr_service = PullRequestService(db)

    pull_request = await pr_service.sync_pull_request(repository, pr_number)

    review_service = ReviewService(db)

    await review_service.review_pull_request(pull_request)

    return {
        "accepted": True,
        "event": event_type
    }

