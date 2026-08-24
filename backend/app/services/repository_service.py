from typing import Sequence

import httpx
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.integrations.github.client import GitHubClient
from app.models import Repository, User
from app.repositories.repository_repository import RepositoryRepository


class RepositoryService:

    def __init__(self, db: Session):
        self.db = db

    async def create_repository(
            self,
            owner: str,
            name: str,
            user: User
    ) -> Repository:
        repo_repository = RepositoryRepository(self.db)
        client = GitHubClient(token=None)

        try:
            gh_data = await client.get_repository(owner, name)
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                raise HTTPException(
                    status_code=404,
                    detail="Repository not found on GitHub"
                )
            raise HTTPException(
                status_code=502,
                detail="GitHub request failed"
            )

        existing = repo_repository.find_by_github_id(
            gh_data["id"]
        )

        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Repository already exists"
            )

        repository = Repository(
            github_repo_id=gh_data["id"],
            owner=gh_data["owner"]["login"],
            name=gh_data["name"],
            full_name=gh_data["full_name"],
            user_id=user.id,
        )

        return repo_repository.save(repository)

    def get_repository(
            self,
            github_repo_id: int,
            user: User,
    ) -> Repository:
        repo_repository = RepositoryRepository(self.db)
        repository = repo_repository.find_by_github_id(github_repo_id)

        if repository is None or repository.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Repository not found"
            )

        return repository

    def get_all_repositories(
            self,
            user_id: int
    ) -> Sequence[Repository]:
        repo_repository = RepositoryRepository(self.db)

        return repo_repository.find_all_by_user(user_id)

    def delete_repository(
            self,
            github_repo_id: int,
            user: User
    ) -> None:
        repo_repository = RepositoryRepository(self.db)
        repository = repo_repository.find_by_github_id(github_repo_id)

        if repository is None or repository.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Unauthorized request"
            )

        repo_repository.delete(repository)
