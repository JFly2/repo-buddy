from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.pull_request import router as pull_request_router
from app.api.routes.auth import router as auth_router
from app.api.routes.repositories import router as repositories_router
from app.api.routes.reviews import router as reviews_router
from app.api.routes.github_webhooks import router as github_webhooks_router

app = FastAPI(title="Repo Buddy API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(repositories_router)
app.include_router(pull_request_router)
app.include_router(reviews_router)
app.include_router(github_webhooks_router)
