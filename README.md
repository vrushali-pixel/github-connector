# GitHub Cloud Connector

A lightweight REST API connector built with **FastAPI (Python)** that integrates with the GitHub API. Supports authentication via Personal Access Token (PAT) and exposes endpoints to manage repositories, issues, and commits.

---

## Features

- ✅ Authenticate via GitHub Personal Access Token (PAT)
- ✅ List & inspect repositories (user + org)
- ✅ List, get, and create GitHub issues
- ✅ Fetch commits and commit details
- ✅ Clean error handling (401, 403, 404, 422)
- ✅ Interactive API docs via Swagger UI (`/docs`)

---

## Tech Stack

| Layer     | Technology          |
|-----------|---------------------|
| Language  | Python 3.11+        |
| Framework | FastAPI             |
| HTTP      | httpx               |
| Validation| Pydantic v2         |
| Server    | Uvicorn             |

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/github-connector.git
cd github-connector
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment (optional)

```bash
cp .env.example .env
# Edit .env if needed — token is passed per-request via header
```

### 5. Run the server

```bash
uvicorn app.main:app --reload
```

Server will start at: `http://localhost:8000`

---

## Authentication

All endpoints require your **GitHub Personal Access Token** passed as a request header:

```
x-github-token: ghp_your_token_here
```

### How to get a PAT:
1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click **Generate new token**
3. Select scopes: `repo`, `read:org`
4. Copy the generated token

> ⚠️ Never hardcode your token in code. Always pass it via the header.

---

## API Endpoints

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/`      | Health check |

---

### Repositories

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/repos/user` | List authenticated user's repos |
| GET | `/repos/{owner}/{repo}` | Get a specific repo |
| GET | `/repos/org/{org}` | List an org's repos |

**Query Parameters (list endpoints):** `per_page` (default: 30), `page` (default: 1)

---

### Issues

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/issues/list?owner=&repo=` | List issues from a repo |
| POST | `/issues/create` | Create a new issue |
| GET | `/issues/{owner}/{repo}/{issue_number}` | Get a specific issue |

**Create Issue — Request Body:**
```json
{
  "owner": "octocat",
  "repo": "Hello-World",
  "title": "Found a bug",
  "body": "Something isn't working",
  "labels": ["bug"]
}
```

---

### Commits

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/commits/list?owner=&repo=` | List commits from a repo |
| GET | `/commits/{owner}/{repo}/{sha}` | Get a specific commit |

**Optional Query Parameters:** `branch`, `per_page`, `page`

---

### Pull Requests *(Bonus)*

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/pulls/list?owner=&repo=` | List pull requests |
| POST | `/pulls/create` | Create a pull request |
| GET | `/pulls/{owner}/{repo}/{pr_number}` | Get a specific PR |
| PUT | `/pulls/{owner}/{repo}/{pr_number}/merge` | Merge a PR |
| PATCH | `/pulls/{owner}/{repo}/{pr_number}/close` | Close a PR |

**Create PR — Request Body:**
```json
{
  "owner": "octocat",
  "repo": "Hello-World",
  "title": "Fix: correct typo in README",
  "head": "feature-branch",
  "base": "main",
  "body": "This PR fixes a small typo."
}
```

---

### Extended Issue Actions

| Method | Endpoint | Description |
|--------|----------|-------------|
| PATCH | `/issues/{owner}/{repo}/{issue_number}` | Update issue (title/body/state/labels) |
| POST | `/issues/{owner}/{repo}/{issue_number}/comments` | Add a comment |
| PUT | `/issues/{owner}/{repo}/{issue_number}/lock` | Lock an issue |
| DELETE | `/issues/{owner}/{repo}/{issue_number}/lock` | Unlock an issue |

---

## Interactive Docs

Once running, visit:

- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Example Usage (curl)

```bash
# List your repos
curl -X GET "http://localhost:8000/repos/user" \
  -H "x-github-token: ghp_your_token"

# List issues
curl -X GET "http://localhost:8000/issues/list?owner=octocat&repo=Hello-World" \
  -H "x-github-token: ghp_your_token"

# Create an issue
curl -X POST "http://localhost:8000/issues/create" \
  -H "x-github-token: ghp_your_token" \
  -H "Content-Type: application/json" \
  -d '{"owner": "octocat", "repo": "Hello-World", "title": "Test Issue", "body": "Hello!"}'

# Fetch commits
curl -X GET "http://localhost:8000/commits/list?owner=octocat&repo=Hello-World" \
  -H "x-github-token: ghp_your_token"
```

---

## Project Structure

```
github-connector/
├── app/
│   ├── main.py              # FastAPI app & router registration
│   ├── github_client.py     # Authenticated httpx client + error handling
│   ├── schemas.py           # Pydantic request/response models
│   └── routers/
│       ├── repos.py         # /repos endpoints
│       ├── issues.py        # /issues endpoints
│       └── commits.py       # /commits endpoints
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Security Notes

- Token is passed per-request in the header — never stored on the server
- `.env` is excluded from version control via `.gitignore`
- GitHub API errors (rate limits, invalid token, 404) are handled gracefully

---

## Author

Built as part of a Back-end Developer Assignment.
