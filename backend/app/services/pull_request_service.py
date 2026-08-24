from typing import Sequence

from sqlalchemy.orm import Session

from app.integrations.github.client import GitHubClient
from app.models.pull_request import PullRequest
from app.repositories.pull_request_repository import PullRequestRepository
from app.models.repository import Repository


class PullRequestService:

    def __init__(self, db: Session):
        self.db = db

    async def sync_pull_request(self, repository: Repository , pr_number: int) -> PullRequest:

        pull_request_repo = PullRequestRepository(self.db)

        client = GitHubClient(token=None)

        gh_data = await client.get_pull_request(
           repository.owner,
           repository.name,
           pr_number
        )

        diff = await client.get_request_diff(
            repository.owner,
            repository.name,
            pr_number
        )

        existing = pull_request_repo.find_by_repo_and_number(
            repository.id,
            gh_data["number"]
        )

        if existing:
            existing.title = gh_data["title"]
            existing.author = gh_data["user"]["login"]
            existing.head_sha = gh_data["head"]["sha"]
            existing.head_branch = gh_data["head"]["ref"]
            existing.base_branch = gh_data["base"]["ref"]
            existing.state = gh_data["state"]
            existing.diff = diff

            saved_pr = pull_request_repo.save(existing)

            return saved_pr

        else:
            pull_request = PullRequest(
                repository_id = repository.id,
                github_pr_number = gh_data["number"],
                title = gh_data["title"],
                author = gh_data["user"]["login"],
                head_sha = gh_data["head"]["sha"],
                head_branch = gh_data["head"]["ref"],
                base_branch = gh_data["base"]["ref"],
                state = gh_data["state"],
                diff=diff
            )

            saved_pr = pull_request_repo.save(pull_request)

            return saved_pr

    def find_all_by_repository(self, repository_id: int) -> Sequence[PullRequest]:

        pr_repo = PullRequestRepository(self.db)

        return pr_repo.find_all_by_repository(repository_id)














