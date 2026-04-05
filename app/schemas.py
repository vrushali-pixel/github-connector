from pydantic import BaseModel, Field
from typing import Optional


class CreateIssueRequest(BaseModel):
    owner: str = Field(..., description="GitHub username or org name")
    repo: str = Field(..., description="Repository name")
    title: str = Field(..., description="Issue title")
    body: Optional[str] = Field(None, description="Issue body / description")
    labels: Optional[list[str]] = Field(default=[], description="Labels to attach")


class UpdateIssueRequest(BaseModel):
    title: Optional[str] = Field(None, description="New issue title")
    body: Optional[str] = Field(None, description="New issue body")
    state: Optional[str] = Field(None, description="'open' or 'closed'", pattern="^(open|closed)$")
    labels: Optional[list[str]] = Field(None, description="Replace labels with this list")


class CreatePRRequest(BaseModel):
    owner: str = Field(..., description="GitHub username or org name")
    repo: str = Field(..., description="Repository name")
    title: str = Field(..., description="Pull request title")
    head: str = Field(..., description="Branch to merge from")
    base: str = Field(..., description="Branch to merge into")
    body: Optional[str] = Field(None, description="PR description")
