# AI Meeting Intelligence Platform

An AI project management assistant that turns meeting audio or transcripts into action items, owners, deadlines, decisions, risks, questions, productivity insights, and searchable meeting memory.

## Features

- Upload MP3, WAV, or M4A meeting audio
- Paste transcripts for instant analysis
- Extract action items, owners, deadlines, decisions, risks, questions, and discussion points
- Show pending, completed, and overdue task metrics
- Calculate an AI productivity score with suggestions
- Search previous meetings using keyword-based semantic matching
- Ready for Whisper, LLM, PostgreSQL, Redis, S3, email, calendar, Docker, Nginx, Prometheus, Grafana, and AWS EC2 expansion

## Tech Stack

- Backend: Python, FastAPI
- Frontend: HTML, CSS, JavaScript
- AI layer: rule-based local analyzer now, Whisper and LLM adapter planned
- Storage: local JSON now, PostgreSQL planned
- DevOps: Docker, Docker Compose, GitHub Actions, Nginx
- Monitoring: Prometheus and Grafana

## Run Locally

```powershell
cd ai_meeting_intelligence_platform
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend
```

Open:

```text
http://127.0.0.1:8000
```

If PowerShell says `running scripts is disabled`, do not worry. That only blocks the `Activate.ps1` shortcut. The commands above avoid that problem by calling the virtual environment Python directly.

## Run With Docker

```powershell
docker compose up --build
```

Services:

- App: `http://localhost:8000`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000`

## API Endpoints

- `GET /api/health`
- `POST /api/meetings`
- `POST /api/meetings/upload`
- `GET /api/meetings`
- `GET /api/dashboard`
- `PATCH /api/tasks/{task_id}?status=completed`
- `GET /api/search?q=AWS deployment`

## Next Integration Steps

1. Add Whisper transcription in `backend/app/services/transcription.py`.
2. Add an LLM extraction service in `backend/app/services/llm.py`.
3. Replace local JSON storage with PostgreSQL models and migrations.
4. Store uploaded audio in AWS S3.
5. Add JWT auth and Google OAuth login.
6. Add Google Calendar and Outlook Calendar connectors.
7. Add a scheduled email reminder worker.
8. Export weekly productivity reports as PDF.

## Resume Keywords

FastAPI, Python, REST API, PostgreSQL, Redis, Docker, GitHub Actions, CI/CD, AWS EC2, AWS S3, Nginx, Prometheus, Grafana, JWT Authentication, OAuth, Speech-to-Text, NLP, LLM Integration, AI Automation, Cloud Deployment, Monitoring.
