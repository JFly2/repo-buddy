# Repo Buddy

Repo Buddy is an AI-powered GitHub code review assistant that automatically analyzes pull requests and posts structured review feedback directly to GitHub.

When a watched repository receives a pull request event, Repo Buddy synchronizes the pull request and its diff, sends the code changes to an OpenAI model for analysis, stores the generated review and findings in PostgreSQL, and posts formatted feedback back to the pull request. A React dashboard lets users connect repositories, track pull requests, and inspect persisted AI review findings.

## Features

- Connect and manage watched GitHub repositories
- Automatically process pull requests through GitHub webhooks
- Verify webhook requests using HMAC-SHA256 signatures
- Synchronize pull request metadata and raw diffs
- Analyze code changes with OpenAI structured outputs
- Detect bugs, missing tests, and code-quality issues
- Store reviews and individual findings in PostgreSQL
- Post formatted AI review feedback directly to GitHub pull requests
- Prevent duplicate reviews using the pull request head commit SHA
- Register and authenticate users with JWT authentication
- Track pull requests from a React dashboard
- Search pull requests across watched repositories
- View AI-generated summaries, findings, severity, file locations, and suggested fixes
- Open the original pull request directly on GitHub

## Tech Stack

**Frontend:** React, Vite, React Router, Lucide React, CSS  
**Backend:** Python, FastAPI  
**Database:** PostgreSQL, SQLAlchemy, Alembic  
**AI:** OpenAI API, structured outputs  
**GitHub Integration:** GitHub REST API, GitHub Webhooks, httpx  
**Authentication:** JWT, bcrypt

## How It Works

```text
GitHub Pull Request
        ↓
GitHub Webhook
        ↓
Webhook Signature Verification
        ↓
Pull Request + Diff Synchronization
        ↓
Head SHA Duplicate Check
        ↓
OpenAI Code Review
        ↓
Structured Review + Findings
        ↓
PostgreSQL Persistence
        ↓
Formatted GitHub Review Comment
        ↓
Repo Buddy Dashboard
```

Repo Buddy reviews pull requests when they are opened, reopened, or updated with new commits. Each review is associated with the pull request's current head SHA. If that SHA has already been reviewed, Repo Buddy reuses the existing review instead of making another AI request or posting duplicate feedback.

## Screenshots

### Dashboard

![Repo Buddy Dashboard](screenshots/dashboard.png)

### Pull Request Review

![Repo Buddy Review](screenshots/review.png)

### Authentication

![Repo Buddy Login](screenshots/sign-up.png)

## Project Structure

```text
repo-buddy/
├── backend/
│   ├── alembic/                 # Database migrations
│   ├── app/
│   │   ├── api/                 # FastAPI routes and dependencies
│   │   ├── integrations/
│   │   │   ├── ai/              # OpenAI integration and review generation
│   │   │   └── github/          # GitHub API and webhook integration
│   │   ├── models/              # SQLAlchemy models
│   │   ├── repositories/        # Database access layer
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── services/            # Application and business logic
│   │   ├── config.py            # Application configuration
│   │   └── main.py              # FastAPI entry point
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/          # Reusable UI components
│   │   ├── pages/               # Authentication, dashboard, and review pages
│   │   ├── api.js               # Backend API client
│   │   ├── App.jsx              # Routing and authentication state
│   │   ├── main.jsx             # React entry point
│   │   └── styles.css           # Application styling
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── .env
└── README.md
```

## Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/JFly2/repo-buddy.git
cd repo-buddy
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=your_postgresql_connection_string
JWT_SECRET_KEY=your_jwt_secret
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=your_openai_model
GITHUB_TOKEN=your_github_token
GITHUB_WEBHOOK_SECRET=your_webhook_secret
```

Do not commit `.env`, API keys, secrets, or access tokens to Git.

### 3. Start the Backend

Navigate to the backend:

```bash
cd backend
```

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

Load the environment variables:

```bash
set -a
source ../.env
set +a
```

Apply the database migrations:

```bash
alembic upgrade head
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload --env-file ../.env
```

The backend runs at:

```text
http://127.0.0.1:8000
```

FastAPI's interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

### 4. Start the Frontend

Open another terminal and navigate to the frontend:

```bash
cd frontend
```

Install the frontend dependencies:

```bash
npm install
```

Start the Vite development server:

```bash
npm run dev
```

The frontend runs at:

```text
http://localhost:5173
```

By default, the frontend expects the FastAPI backend at:

```text
http://127.0.0.1:8000
```

To use a different backend URL, create a `.env` file inside `frontend/`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## GitHub Webhook Setup

For local webhook development, expose the FastAPI server using a tunneling service such as ngrok:

```bash
ngrok http 8000
```

In the GitHub repository's webhook settings, configure:

- **Payload URL:** `https://<your-public-domain>/api/github/webhooks`
- **Content type:** `application/json`
- **Secret:** the same value as `GITHUB_WEBHOOK_SECRET`
- **Events:** Pull requests

Repo Buddy validates the `X-Hub-Signature-256` header before processing webhook payloads.

## Authentication

Repo Buddy uses JWT-based authentication.

Users can register and log in through the React frontend. After authentication, the frontend stores the access token locally and includes it as a Bearer token when making protected requests to the FastAPI backend.

```text
Authorization: Bearer <access_token>
```

Protected backend routes use the authenticated user to determine which repositories and pull request data the user can access.

## Pull Request Review Pipeline

When GitHub sends a supported pull request webhook event, Repo Buddy:

1. Verifies the webhook signature.
2. Identifies the associated watched repository.
3. Synchronizes the pull request metadata.
4. Retrieves the raw pull request diff from GitHub.
5. Checks whether the current head SHA has already been reviewed.
6. Sends new code changes to the OpenAI API.
7. Receives a structured review response.
8. Persists the review and individual findings in PostgreSQL.
9. Formats the review into a GitHub-friendly comment.
10. Posts the feedback to the originating pull request.

If the same head SHA has already been reviewed, Repo Buddy avoids another AI request and duplicate GitHub comment.

## AI Review Output

The AI review is returned as structured data rather than unrestricted text.

A review can contain an overall summary and multiple findings. Individual findings can include:

- Category
- Severity
- File path
- Line number
- Explanation
- Suggested fix

This structured format allows the same review data to be persisted in PostgreSQL, displayed consistently in the frontend, and converted into formatted GitHub comments.

## Frontend Dashboard

After signing in, users can connect GitHub repositories and monitor their pull requests from the Repo Buddy dashboard.

The dashboard provides an overview of:

- Watched repositories
- Tracked pull requests
- Completed AI reviews
- Issues flagged across reviews
- Review status for each pull request

Users can also search through tracked pull requests.

Selecting a pull request opens its detailed review page, where Repo Buddy displays the AI-generated summary and structured findings.

Each finding can display its severity, category, file location, explanation, and suggested fix.

The review page also provides a direct link back to the original pull request on GitHub.

## Duplicate Review Protection

Repo Buddy associates each generated review with the pull request's head commit SHA.

For example:

```text
PR #42
Head SHA: abc1234
        ↓
Review generated
        ↓
abc1234 stored with review
```

If GitHub sends another event for PR #42 while the head SHA is still `abc1234`, Repo Buddy recognizes that the code has already been reviewed.

If new commits change the head SHA:

```text
abc1234 → def5678
```

Repo Buddy treats the pull request as a new code state and can generate another review.

This prevents unnecessary AI requests and duplicate GitHub comments while still allowing updated pull requests to be reviewed.

## Database

Repo Buddy uses PostgreSQL with SQLAlchemy for persistence and Alembic for schema migrations.

The database stores application data including:

- Users
- Watched repositories
- Pull requests
- Reviews
- Review findings

Separating reviews and findings allows each pull request review to contain multiple structured issues while preserving review history across different commit SHAs.

## API Documentation

While the backend is running locally, FastAPI automatically exposes interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

This can be used to inspect and test Repo Buddy's REST endpoints during development.

## Current Status

Repo Buddy is functional end-to-end.

The backend can receive authenticated GitHub webhook events, synchronize pull request metadata and diffs, run structured AI code reviews, persist reviews and findings, prevent duplicate reviews of the same commit, and post formatted feedback to the originating GitHub pull request.

The React frontend is connected to the backend and provides user authentication, repository management, pull request tracking, search, review status, and detailed views of persisted AI review results.
