from fastapi import APIRouter, Header, Query
from app.github_client import get_github_client, handle_github_response
from typing import Optional

router = APIRouter()


@router.get("/user")
def list_user_repos(
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
    per_page: int = Query(30, ge=1, le=100),
    page: int = Query(1, ge=1),
):
    """List repositories for the authenticated user."""
    with get_github_client(x_github_token) as client:
        response = client.get(
            "/user/repos",
            params={"per_page": per_page, "page": page, "sort": "updated"},
        )
        data = handle_github_response(response)
    return [
        {
            "id": r["id"],
            "name": r["name"],
            "full_name": r["full_name"],
            "private": r["private"],
            "description": r["description"],
            "url": r["html_url"],
            "language": r["language"],
            "stars": r["stargazers_count"],
            "forks": r["forks_count"],
            "updated_at": r["updated_at"],
        }
        for r in data
    ]


@router.get("/{owner}/{repo}")
def get_repo(
    owner: str,
    repo: str,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
):
    """Get details of a specific repository."""
    with get_github_client(x_github_token) as client:
        response = client.get(f"/repos/{owner}/{repo}")
        data = handle_github_response(response)
    return {
        "id": data["id"],
        "name": data["name"],
        "full_name": data["full_name"],
        "description": data["description"],
        "private": data["private"],
        "url": data["html_url"],
        "default_branch": data["default_branch"],
        "language": data["language"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "open_issues": data["open_issues_count"],
        "created_at": data["created_at"],
        "updated_at": data["updated_at"],
    }


@router.get("/org/{org}")
def list_org_repos(
    org: str,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
    per_page: int = Query(30, ge=1, le=100),
    page: int = Query(1, ge=1),
):
    """List repositories for a GitHub organization."""
    with get_github_client(x_github_token) as client:
        response = client.get(
            f"/orgs/{org}/repos",
            params={"per_page": per_page, "page": page, "sort": "updated"},
        )
        data = handle_github_response(response)
    return [
        {
            "id": r["id"],
            "name": r["name"],
            "full_name": r["full_name"],
            "private": r["private"],
            "description": r["description"],
            "url": r["html_url"],
            "language": r["language"],
            "stars": r["stargazers_count"],
        }
        for r in data
    ]
