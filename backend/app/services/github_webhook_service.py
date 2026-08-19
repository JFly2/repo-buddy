from sqlalchemy.orm import Session

from app.models.pull_request import PullRequest
from app.models.repository import Repository
from app.repositories import pull_request_repository, repository_repository


SUPPORTED_PR_ACTIONS = {"opened", "reopened", "synchronize"}


def ingest_pull_request_event(payload: dict, db: Session) -> PullRequest | None:
    if payload.get("action") not in SUPPORTED_PR_ACTIONS:
        return None

    repo_data = payload["repository"]
    pr_data = payload["pull_request"]

    repository = repository_repository.find_by_github_id(repo_data["id"], db)

    # Repo Buddy only reviews repositories a signed-in user has chosen to watch.
    # Repository creation/linking will happen through the GitHub connection flow.
    if repository is None:
        return None

    pull_request = pull_request_repository.find_by_repo_and_number(
        repository.id,
        pr_data["number"],
        db,
    )

    if pull_request is None:
        pull_request = PullRequest(
            repository_id=repository.id,
            github_pr_number=pr_data["number"],
            title=pr_data["title"],
            author=pr_data["user"]["login"],
            head_sha=pr_data["head"]["sha"],
            base_branch=pr_data["base"]["ref"],
            head_branch=pr_data["head"]["ref"],
            state=pr_data["state"],
            github_url=pr_data["html_url"],
        )
    else:
        pull_request.title = pr_data["title"]
        pull_request.author = pr_data["user"]["login"]
        pull_request.head_sha = pr_data["head"]["sha"]
        pull_request.base_branch = pr_data["base"]["ref"]
        pull_request.head_branch = pr_data["head"]["ref"]
        pull_request.state = pr_data["state"]
        pull_request.github_url = pr_data["html_url"]

    return pull_request_repository.save(pull_request, db)
