import httpx
from fastapi import HTTPException, Header
from typing import Optional

GITHUB_API_BASE = "https://api.github.com"


def get_github_client(token: str) -> httpx.Client:
    """Return an authenticated httpx client for GitHub API."""
    return httpx.Client(
        base_url=GITHUB_API_BASE,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        timeout=15.0,
    )


def handle_github_response(response: httpx.Response) -> dict:
    """Raise meaningful HTTP errors from GitHub API responses."""
    if response.status_code == 401:
        raise HTTPException(status_code=401, detail="Invalid or expired GitHub token.")
    if response.status_code == 403:
        raise HTTPException(status_code=403, detail="GitHub API rate limit exceeded or forbidden.")
    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="GitHub resource not found.")
    if response.status_code == 422:
        raise HTTPException(status_code=422, detail=f"Unprocessable input: {response.json()}")
    if not response.is_success:
        raise HTTPException(
            status_code=response.status_code,
            detail=f"GitHub API error: {response.text}",
        )
    return response.json()
