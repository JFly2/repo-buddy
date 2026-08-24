from pydantic import BaseModel


class PullRequestResponse(BaseModel):
    id: int
    repository_id: int
    github_pr_number: int
    title: str
    author: str
    head_sha: str
    base_branch: str
    head_branch: str
    state: str
    diff: str | None

    model_config = {"from_attributes": True}
