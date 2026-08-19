import httpx

from app.config import settings


class GitHubClient:
    BASE_URL = "https://api.github.com"

    def __init__(self, token: str | None = None):
        self.token = token or settings.GITHUB_TOKEN

    def _headers(self, accept: str = "application/vnd.github+json") -> dict[str, str]:
        headers = {
            "Accept": accept,
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    async def get_pull_request_diff(self, owner: str, repo: str, number: int) -> str:
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/pulls/{number}"
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                headers=self._headers("application/vnd.github.v3.diff"),
            )
            response.raise_for_status()
            return response.text

    async def post_review_comment(
        self,
        owner: str,
        repo: str,
        number: int,
        body: str,
    ) -> dict:
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/issues/{number}/comments"
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                url,
                headers=self._headers(),
                json={"body": body},
            )
            response.raise_for_status()
            return response.json()
