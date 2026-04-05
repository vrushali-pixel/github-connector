from fastapi import APIRouter, Header, Query
from app.github_client import get_github_client, handle_github_response
from typing import Optional

router = APIRouter()


@router.get("/list")
def list_commits(
    owner: str = Query(..., description="GitHub username or org"),
    repo: str = Query(..., description="Repository name"),
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
    branch: Optional[str] = Query(None, description="Branch name (defaults to default branch)"),
    per_page: int = Query(30, ge=1, le=100),
    page: int = Query(1, ge=1),
):
    """Fetch commits from a repository."""
    params = {"per_page": per_page, "page": page}
    if branch:
        params["sha"] = branch

    with get_github_client(x_github_token) as client:
        response = client.get(
            f"/repos/{owner}/{repo}/commits",
            params=params,
        )
        data = handle_github_response(response)
    return [
        {
            "sha": c["sha"],
            "short_sha": c["sha"][:7],
            "message": c["commit"]["message"].split("\n")[0],
            "author": c["commit"]["author"]["name"],
            "author_email": c["commit"]["author"]["email"],
            "date": c["commit"]["author"]["date"],
            "url": c["html_url"],
        }
        for c in data
    ]


@router.get("/{owner}/{repo}/{sha}")
def get_commit(
    owner: str,
    repo: str,
    sha: str,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
):
    """Get details of a specific commit."""
    with get_github_client(x_github_token) as client:
        response = client.get(f"/repos/{owner}/{repo}/commits/{sha}")
        data = handle_github_response(response)
    return {
        "sha": data["sha"],
        "message": data["commit"]["message"],
        "author": data["commit"]["author"]["name"],
        "date": data["commit"]["author"]["date"],
        "url": data["html_url"],
        "stats": data.get("stats", {}),
        "files_changed": len(data.get("files", [])),
        "files": [
            {
                "filename": f["filename"],
                "status": f["status"],
                "additions": f["additions"],
                "deletions": f["deletions"],
            }
            for f in data.get("files", [])[:10]  # cap at 10 files
        ],
    }
