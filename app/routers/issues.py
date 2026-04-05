from fastapi import APIRouter, Header, Query
from app.github_client import get_github_client, handle_github_response
from app.schemas import CreateIssueRequest, UpdateIssueRequest
from typing import Optional

router = APIRouter()


@router.get("/list")
def list_issues(
    owner: str = Query(..., description="GitHub username or org"),
    repo: str = Query(..., description="Repository name"),
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
    state: str = Query("open", enum=["open", "closed", "all"]),
    per_page: int = Query(30, ge=1, le=100),
    page: int = Query(1, ge=1),
):
    """List issues from a repository."""
    with get_github_client(x_github_token) as client:
        response = client.get(
            f"/repos/{owner}/{repo}/issues",
            params={"state": state, "per_page": per_page, "page": page},
        )
        data = handle_github_response(response)
    # Filter out pull requests (GitHub returns PRs as issues too)
    issues = [i for i in data if "pull_request" not in i]
    return [
        {
            "id": i["id"],
            "number": i["number"],
            "title": i["title"],
            "state": i["state"],
            "body": i["body"],
            "author": i["user"]["login"],
            "labels": [l["name"] for l in i["labels"]],
            "url": i["html_url"],
            "created_at": i["created_at"],
            "updated_at": i["updated_at"],
        }
        for i in issues
    ]


@router.post("/create", status_code=201)
def create_issue(
    payload: CreateIssueRequest,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
):
    """Create a new issue in a repository."""
    body = {"title": payload.title}
    if payload.body:
        body["body"] = payload.body
    if payload.labels:
        body["labels"] = payload.labels

    with get_github_client(x_github_token) as client:
        response = client.post(
            f"/repos/{payload.owner}/{payload.repo}/issues",
            json=body,
        )
        data = handle_github_response(response)
    return {
        "id": data["id"],
        "number": data["number"],
        "title": data["title"],
        "state": data["state"],
        "url": data["html_url"],
        "created_at": data["created_at"],
    }


@router.get("/{owner}/{repo}/{issue_number}")
def get_issue(
    owner: str,
    repo: str,
    issue_number: int,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
):
    """Get a specific issue by number."""
    with get_github_client(x_github_token) as client:
        response = client.get(f"/repos/{owner}/{repo}/issues/{issue_number}")
        data = handle_github_response(response)
    return {
        "id": data["id"],
        "number": data["number"],
        "title": data["title"],
        "state": data["state"],
        "body": data["body"],
        "author": data["user"]["login"],
        "labels": [l["name"] for l in data["labels"]],
        "comments": data["comments"],
        "url": data["html_url"],
        "created_at": data["created_at"],
        "updated_at": data["updated_at"],
    }


@router.patch("/{owner}/{repo}/{issue_number}")
def update_issue(
    owner: str,
    repo: str,
    issue_number: int,
    payload: UpdateIssueRequest,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
):
    """Update an existing issue (title, body, state, labels)."""
    body = {}
    if payload.title is not None:
        body["title"] = payload.title
    if payload.body is not None:
        body["body"] = payload.body
    if payload.state is not None:
        body["state"] = payload.state
    if payload.labels is not None:
        body["labels"] = payload.labels

    with get_github_client(x_github_token) as client:
        response = client.patch(
            f"/repos/{owner}/{repo}/issues/{issue_number}",
            json=body,
        )
        data = handle_github_response(response)
    return {
        "id": data["id"],
        "number": data["number"],
        "title": data["title"],
        "state": data["state"],
        "url": data["html_url"],
        "updated_at": data["updated_at"],
    }


@router.delete("/{owner}/{repo}/{issue_number}/lock")
def unlock_issue(
    owner: str,
    repo: str,
    issue_number: int,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
):
    """Unlock a locked issue."""
    with get_github_client(x_github_token) as client:
        response = client.delete(
            f"/repos/{owner}/{repo}/issues/{issue_number}/lock"
        )
    if response.status_code == 204:
        return {"message": f"Issue #{issue_number} unlocked successfully."}
    handle_github_response(response)


@router.put("/{owner}/{repo}/{issue_number}/lock")
def lock_issue(
    owner: str,
    repo: str,
    issue_number: int,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
    lock_reason: str = Query("resolved", enum=["off-topic", "too heated", "resolved", "spam"]),
):
    """Lock an issue with a reason."""
    with get_github_client(x_github_token) as client:
        response = client.put(
            f"/repos/{owner}/{repo}/issues/{issue_number}/lock",
            json={"lock_reason": lock_reason},
        )
    if response.status_code == 204:
        return {"message": f"Issue #{issue_number} locked as '{lock_reason}'."}
    handle_github_response(response)


@router.post("/{owner}/{repo}/{issue_number}/comments")
def add_comment(
    owner: str,
    repo: str,
    issue_number: int,
    x_github_token: str = Header(..., description="GitHub Personal Access Token"),
    body: str = Query(..., description="Comment text"),
):
    """Add a comment to an issue."""
    with get_github_client(x_github_token) as client:
        response = client.post(
            f"/repos/{owner}/{repo}/issues/{issue_number}/comments",
            json={"body": body},
        )
        data = handle_github_response(response)
    return {
        "id": data["id"],
        "author": data["user"]["login"],
        "body": data["body"],
        "url": data["html_url"],
        "created_at": data["created_at"],
    }
