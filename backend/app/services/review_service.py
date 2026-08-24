from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.integrations.github.client import GitHubClient
from app.repositories.finding_repository import FindingRepository
from app.integrations.ai.client import AIClient
from app.repositories.review_repository import ReviewRepository
from app.models.review import Review
from app.models.finding import Finding
from app.config import settings


def _build_review_comment(review: Review) -> str:
    body = f"""## Repo Buddy Review

### Summary
{review.summary}

### Findings
"""

    for finding in review.findings:
        body += f"""
#### [{finding.severity.upper()}] {finding.title}

**File:** `{finding.file_path}`
**Line:** {finding.line_number}
**Category:** {finding.category}

{finding.message}

**Suggestion:** {finding.suggestion}
"""

    return body


class ReviewService:

    def __init__(self, db: Session):
        self.db = db

    async def review_pull_request(self, pull_request):
        if pull_request.diff is None:
            raise HTTPException(
                status_code=404,
                detail="Pull request has no diff"
            )


        review_repo = ReviewRepository(self.db)
        finding_repo = FindingRepository(self.db)

        ai_client = AIClient(settings.OPENAI_API_KEY)

        existing_review = review_repo.find_by_pull_request_and_sha(pull_request.id, pull_request.head_sha)

        if existing_review:
            return existing_review


        review = Review(
            pull_request_id=pull_request.id,
            head_sha = pull_request.head_sha,
            status="processing",
            summary=None,
            model_name=settings.OPENAI_MODEL
        )

        review_repo.save(review)

        result = await ai_client.review_pull_request(
            title=pull_request.title,
            author=pull_request.author,
            base_branch=pull_request.base_branch,
            head_branch=pull_request.head_branch,
            diff=pull_request.diff
        )

        review.summary = result.summary
        review.status = "completed"

        review_repo.save(review)

        for ai_finding in result.findings:
            finding = Finding(
                review_id=review.id,
                category=ai_finding.category,
                severity=ai_finding.severity,
                file_path=ai_finding.file_path,
                line_number=ai_finding.line_number,
                title=ai_finding.title,
                message=ai_finding.message,
                suggestion=ai_finding.suggestion
            )

            finding_repo.save(finding)

        body = _build_review_comment(review)

        github_client = GitHubClient(
            token=settings.GITHUB_TOKEN
        )

        await github_client.post_review_comment(
            owner=pull_request.repository.owner,
            name=pull_request.repository.name,
            pr_number=pull_request.github_pr_number,
            body=body
        )

        return review
