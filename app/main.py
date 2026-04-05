from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import repos, issues, commits, pull_requests

app = FastAPI(
    title="GitHub Cloud Connector",
    description="A REST API connector for GitHub — supports repos, issues, commits, and pull requests.",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(repos.router, prefix="/repos", tags=["Repositories"])
app.include_router(issues.router, prefix="/issues", tags=["Issues"])
app.include_router(commits.router, prefix="/commits", tags=["Commits"])
app.include_router(pull_requests.router, prefix="/pulls", tags=["Pull Requests"])


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "GitHub Cloud Connector is running."}
