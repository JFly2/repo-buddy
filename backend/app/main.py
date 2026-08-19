from fastapi import FastAPI

from app.api.routes.auth import router as auth_router
from app.api.routes.github_webhooks import router as github_webhook_router
from app.api.routes.repositories import router as repositories_router


app = FastAPI(title="Repo Buddy API")


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(repositories_router)
app.include_router(github_webhook_router)
