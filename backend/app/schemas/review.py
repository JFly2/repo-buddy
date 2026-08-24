
from pydantic import BaseModel,Field


class FindingResponse(BaseModel):
    id: int
    category: str
    severity: str
    file_path: str | None
    line_number: int | None
    title: str
    message: str
    suggestion: str | None

    model_config = {"from_attributes": True}


class ReviewResponse(BaseModel):
    id: int
    pull_request_id: int
    status: str
    summary: str | None
    model_name: str | None
    findings: list[FindingResponse] = Field(default_factory=list)

    model_config = {"from_attributes": True}
