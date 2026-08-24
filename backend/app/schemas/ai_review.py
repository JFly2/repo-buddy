from email.policy import default

from pydantic import BaseModel, Field

class AIFinding(BaseModel):
    category: str
    severity: str
    file_path: str | None
    line_number: int | None
    title: str
    message: str
    suggestion: str | None

class AIReviewResult(BaseModel):
    summary: str
    findings: list[AIFinding] = Field(default_factory=list)


