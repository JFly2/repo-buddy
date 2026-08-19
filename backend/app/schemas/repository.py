from pydantic import BaseModel


class RepositoryResponse(BaseModel):
    id: int
    github_repo_id: int
    owner: str
    name: str
    full_name: str

    model_config = {"from_attributes": True}
