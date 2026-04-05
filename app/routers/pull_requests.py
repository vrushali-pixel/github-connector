from fastapi import APIRouter, Header, Query
from app.github_client import get_github_client, handle_github_response
from app.schemas import CreatePRRequest

router = APIRouter()


@router.get("/list")
def list_pull_requests(
    owner: str = Query(..., description="GitHub username or org"),
    repo: str = Query(..., description="Repository name"),
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
    state: str = Query("open", enum=["open", "closed", "all"]),
    per_page: int = Query(30, ge=1, le=100),
    page: int = Query(1, ge=1),
):
    """List pull requests in a repository."""
    with get_github_client(x_github_token) as client:
        response = client.get(
            f"/repos/{owner}/{repo}/pulls",
            params={"state": state, "per_page": per_page, "page": page},
        )
        data = handle_github_response(response)
    return [
        {
            "id": pr["id"],
            "number": pr["number"],
            "title": pr["title"],
            "state": pr["state"],
            "author": pr["user"]["login"],
            "head": pr["head"]["ref"],
            "base": pr["base"]["ref"],
            "draft": pr["draft"],
            "mergeable": pr.get("mergeable"),
            "url": pr["html_url"],
            "created_at": pr["created_at"],
            "updated_at": pr["updated_at"],
        }
        for pr in data
    ]


@router.post("/create", status_code=201)
def create_pull_request(
    payload: CreatePRRequest,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
):
    """Create a new pull request. (Bonus feature)"""
    body = {
        "title": payload.title,
        "head": payload.head,
        "base": payload.base,
    }
    if payload.body:
        body["body"] = payload.body

    with get_github_client(x_github_token) as client:
        response = client.post(
            f"/repos/{payload.owner}/{payload.repo}/pulls",
            json=body,
        )
        data = handle_github_response(response)
    return {
        "id": data["id"],
        "number": data["number"],
        "title": data["title"],
        "state": data["state"],
        "url": data["html_url"],
        "head": data["head"]["ref"],
        "base": data["base"]["ref"],
        "created_at": data["created_at"],
    }


@router.get("/{owner}/{repo}/{pr_number}")
def get_pull_request(
    owner: str,
    repo: str,
    pr_number: int,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
):
    """Get details of a specific pull request."""
    with get_github_client(x_github_token) as client:
        response = client.get(f"/repos/{owner}/{repo}/pulls/{pr_number}")
        data = handle_github_response(response)
    return {
        "id": data["id"],
        "number": data["number"],
        "title": data["title"],
        "state": data["state"],
        "body": data["body"],
        "author": data["user"]["login"],
        "head": data["head"]["ref"],
        "base": data["base"]["ref"],
        "draft": data["draft"],
        "mergeable": data.get("mergeable"),
        "commits": data["commits"],
        "additions": data["additions"],
        "deletions": data["deletions"],
        "changed_files": data["changed_files"],
        "url": data["html_url"],
        "created_at": data["created_at"],
        "updated_at": data["updated_at"],
    }


@router.put("/{owner}/{repo}/{pr_number}/merge")
def merge_pull_request(
    owner: str,
    repo: str,
    pr_number: int,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
    merge_method: str = Query("merge", enum=["merge", "squash", "rebase"]),
    commit_message: str = Query(None, description="Optional commit message"),
):
    """Merge a pull request."""
    body = {"merge_method": merge_method}
    if commit_message:
        body["commit_message"] = commit_message

    with get_github_client(x_github_token) as client:
        response = client.put(
            f"/repos/{owner}/{repo}/pulls/{pr_number}/merge",
            json=body,
        )
        data = handle_github_response(response)
    return {
        "merged": data.get("merged", True),
        "sha": data.get("sha"),
        "message": data.get("message"),
    }


@router.patch("/{owner}/{repo}/{pr_number}/close")
def close_pull_request(
    owner: str,
    repo: str,
    pr_number: int,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
):
    """Close a pull request without merging."""
    with get_github_client(x_github_token) as client:
        response = client.patch(
            f"/repos/{owner}/{repo}/pulls/{pr_number}",
            json={"state": "closed"},
        )
        data = handle_github_response(response)
    return {
        "number": data["number"],
        "title": data["title"],
        "state": data["state"],
        "url": data["html_url"],
    }
