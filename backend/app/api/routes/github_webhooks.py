from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.integrations.github.webhook import verify_github_signature
from app.services.github_webhook_service import ingest_pull_request_event


router = APIRouter(
    prefix="/api/github",
    tags=["github"],
)


@router.post("/webhooks", status_code=202)
async def github_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_github_event: str | None = Header(default=None),
    x_hub_signature_256: str | None = Header(default=None),
):
    body = await request.body()

    if not verify_github_signature(
        body,
        x_hub_signature_256,
        settings.GITHUB_WEBHOOK_SECRET,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid GitHub webhook signature",
        )

    if x_github_event != "pull_request":
        return {"status": "ignored", "event": x_github_event}

    payload = await request.json()
    pull_request = ingest_pull_request_event(payload, db)

    if pull_request is None:
        return {"status": "ignored"}

    return {
        "status": "accepted",
        "pull_request_id": pull_request.id,
    }
