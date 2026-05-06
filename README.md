# ResumeIQ — AI Resume Analyzer

A 2-tier Flask web app that analyzes resumes against job descriptions using the Claude API, returning a match score, strengths, skill gaps, and actionable recommendations.

## Tech Stack

| Layer    | Technology                          |
|----------|-------------------------------------|
| Backend  | Python · Flask · SQLAlchemy         |
| Database | SQLite (via Flask-SQLAlchemy)        |
| AI       | Google Gemini 1.5 Flash (free tier) |
| Frontend | Jinja2 templates · Vanilla CSS/JS   |
| Deploy   | Docker · Docker Compose             |

## Features

- **Resume upload** — PDF or plain text
- **AI-powered analysis** — match score (0–100), strengths, gaps, recommendations
- **Analysis history** — all past runs stored in SQLite and browsable
- **REST API** — `GET /api/analysis/<id>` returns JSON
- **Docker-ready** — single command to run

## Quick Start

### 1. Clone & configure

```bash
git clone <your-repo>
cd resume-analyzer
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY and SECRET_KEY
```

### 2a. Run locally (venv)

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Visit http://localhost:5000

### 2b. Run with Docker

```bash
docker-compose up --build
```

Visit http://localhost:5000

## Project Structure

```
resume-analyzer/
├── app/
│   ├── __init__.py          # App factory, db init
│   ├── services.py          # Claude API + PDF extraction
│   ├── models/
│   │   └── analysis.py      # SQLAlchemy model
│   ├── routes/
│   │   ├── main.py          # Home page
│   │   └── analysis.py      # Analyze, result, history, API
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── analyze.html
│       ├── result.html
│       └── history.html
├── run.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## API Reference

```
GET /api/analysis/<id>
```

Response:
```json
{
  "id": 1,
  "job_title": "Senior Backend Engineer",
  "match_score": 82,
  "summary": "Strong match with minor gaps in cloud infrastructure...",
  "strengths": ["..."],
  "gaps": ["..."],
  "recommendations": ["..."],
  "created_at": "2025-01-15T10:30:00"
}
```

## Environment Variables

| Variable          | Required | Description                     |
|-------------------|----------|---------------------------------|
| `GEMINI_API_KEY`  | ✅       | Your Google Gemini API key      |
| `SECRET_KEY`      | ✅       | Flask session secret            |
| `DATABASE_URL`    | ❌       | SQLite path (default provided)  |
