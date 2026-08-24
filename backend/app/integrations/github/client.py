import httpx
from app.config import settings

class GitHubClient:
    BASE_URL = "https://api.github.com"

    def __init__(self, token:str | None):
        self.token = token or settings.GITHUB_TOKEN

    def headers(self) -> dict[str,str]:
        headers = {
           "Accept": "application/vnd.github+json"
       }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        return headers

    async def get_repository(self, owner: str, name: str) -> dict:
        url = f"{self.BASE_URL}/repos/{owner}/{name}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                headers = self.headers(),
            )
            response.raise_for_status()

            return response.json()

    async def get_pull_request(self, owner: str, name: str, pr_number: int) -> dict:

        url = f"{self.BASE_URL}/repos/{owner}/{name}/pulls/{pr_number}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                headers = self.headers(),
            )

            response.raise_for_status()

            return response.json()

    async def get_request_diff(self, owner: str, name:str, pr_number: int) -> str:

        url = f"{self.BASE_URL}/repos/{owner}/{name}/pulls/{pr_number}"

        headers = self.headers()

        headers["Accept"] = "application/vnd.github.diff"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                headers=headers
            )

            response.raise_for_status()

            return response.text

    async def post_review_comment(self, owner: str, name: str, pr_number: int, body: str):

        url = f"{self.BASE_URL}/repos/{owner}/{name}/issues/{pr_number}/comments"

        request = {
            "body": body
        }

        headers = self.headers()

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                url,
                headers=headers,
                json = request
            )

            response.raise_for_status()

            return response.json()
















