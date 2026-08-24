# Repo Buddy

Repo Buddy is an AI-powered code review application that automatically analyzes GitHub pull requests and posts structured review feedback directly to the pull request.

When a watched repository receives a pull request event, Repo Buddy retrieves the latest PR diff, sends the code changes to an OpenAI model for analysis, stores the review and findings in PostgreSQL, and posts the resulting feedback back to GitHub. Reviews are tied to the pull request's head commit SHA to prevent duplicate reviews of the same code.

## Features

- GitHub repository integration and pull request synchronization
- Automatic reviews triggered by GitHub webhooks
- HMAC-SHA256 webhook signature verification
- AI-powered analysis of pull request diffs using OpenAI
- Structured findings including severity, category, file, line number, explanation, and suggested fix
- Review and finding persistence in PostgreSQL
- Automatic GitHub pull request comments with formatted review feedback
- Commit SHA-based duplicate review protection
- JWT-based user authentication

## Tech Stack

**Backend:** Python, FastAPI  
**Database:** PostgreSQL, SQLAlchemy, Alembic  
**AI:** OpenAI API with structured outputs  
**GitHub Integration:** GitHub REST API, GitHub Webhooks, httpx  
**Authentication:** JWT, bcrypt

## How It Works

```text
GitHub Pull Request Event
        ↓
GitHub Webhook
        ↓
Signature Verification
        ↓
Pull Request + Diff Sync
        ↓
Duplicate SHA Check
        ↓
OpenAI Code Review
        ↓
Structured Review + Findings
        ↓
PostgreSQL Persistence
        ↓
Formatted GitHub PR Comment
```

Repo Buddy currently reviews pull requests when they are opened, reopened, or updated with new commits. If the current head commit SHA has already been reviewed, the existing review is reused instead of making another AI request or posting a duplicate comment.

## Project Structure

```text
backend/
├── alembic/                 # Database migrations
├── app/
│   ├── api/                 # FastAPI routes and dependencies
│   ├── integrations/
│   │   ├── ai/              # OpenAI client and review generation
│   │   └── github/          # GitHub API client and webhook verification
│   ├── models/              # SQLAlchemy models
│   ├── repositories/        # Database access layer
│   ├── schemas/             # Pydantic request/response schemas
│   ├── services/            # Application/business logic
│   ├── config.py            # Environment configuration
│   └── main.py              # FastAPI application
└── requirements.txt
```

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/JFly2/repo-buddy.git
cd repo-buddy/backend
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root with the required configuration:

```env
DATABASE_URL=your_postgresql_connection_string
JWT_SECRET_KEY=your_jwt_secret
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=your_openai_model
GITHUB_TOKEN=your_github_token
GITHUB_WEBHOOK_SECRET=your_webhook_secret
```

Do not commit `.env` or any API keys/tokens to Git.

### 5. Apply database migrations

From `backend/`, load the root environment variables and run Alembic:

```bash
set -a
source ../.env
set +a
alembic upgrade head
```

### 6. Run the API

```bash
uvicorn app.main:app --reload --env-file ../.env
```

FastAPI documentation is available at `http://127.0.0.1:8000/docs` while the application is running locally.

## GitHub Webhook Setup

For local webhook development, expose port `8000` using a tunneling service such as ngrok:

```bash
ngrok http 8000
```

Create a repository webhook on GitHub with:

- **Payload URL:** `https://<your-public-domain>/api/github/webhooks`
- **Content type:** `application/json`
- **Secret:** the same value as `GITHUB_WEBHOOK_SECRET`
- **Events:** Pull requests

Repo Buddy verifies every webhook using the `X-Hub-Signature-256` signature before processing it.

## Current Status

The backend review pipeline is functional end-to-end: GitHub pull request events can automatically trigger diff synchronization, AI analysis, database persistence, duplicate detection, and a formatted Repo Buddy review comment on the originating pull request.
