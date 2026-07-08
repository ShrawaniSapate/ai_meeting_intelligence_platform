import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import Meeting, MeetingCreate, SearchResult, TaskStatus
from app.services.analyzer import analyze_transcript, identify_speakers, search_transcripts
from app.services.storage import load_meetings, replace_meetings, save_meeting


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = BASE_DIR.parent / "data" / "uploads"

app = FastAPI(
    title="AI Meeting Intelligence Platform",
    description="AI project management assistant for meeting audio, transcripts, tasks, decisions, and productivity insights.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

try:
    from prometheus_fastapi_instrumentator import Instrumentator

    Instrumentator().instrument(app).expose(app)
except Exception:
    pass

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "meeting-intelligence"}


@app.post("/api/meetings", response_model=Meeting)
def create_meeting(payload: MeetingCreate):
    meeting = _build_meeting(payload.title, payload.transcript)
    return save_meeting(meeting)


@app.post("/api/meetings/upload", response_model=Meeting)
async def upload_meeting(
    title: str = Form("Uploaded Meeting"),
    transcript: Optional[str] = Form(None),
    audio: UploadFile = File(...),
):
    if not audio.filename.lower().endswith((".mp3", ".wav", ".m4a")):
        raise HTTPException(status_code=400, detail="Upload an MP3, WAV, or M4A file.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4()}-{audio.filename}"
    destination = UPLOAD_DIR / stored_name
    with destination.open("wb") as file:
        shutil.copyfileobj(audio.file, file)

    transcript_text = transcript or _placeholder_transcript(audio.filename)
    meeting = _build_meeting(title, transcript_text, audio_filename=stored_name)
    return save_meeting(meeting)


@app.get("/api/meetings")
def list_meetings():
    return load_meetings()


@app.get("/api/dashboard")
def dashboard():
    meetings = load_meetings()
    tasks = [task for meeting in meetings for task in meeting.insight.action_items]
    completed = [task for task in tasks if task.status == TaskStatus.completed]
    pending = [task for task in tasks if task.status == TaskStatus.pending]
    overdue = [task for task in tasks if task.status == TaskStatus.overdue]
    avg_score = round(sum(m.insight.productivity_score for m in meetings) / len(meetings), 1) if meetings else 0

    return {
        "meetings": len(meetings),
        "completed_tasks": len(completed),
        "pending_tasks": len(pending),
        "overdue_tasks": len(overdue),
        "productivity_score": avg_score,
        "recent_tasks": tasks[-8:],
    }


@app.patch("/api/tasks/{task_id}")
def update_task(task_id: str, status: TaskStatus):
    meetings = load_meetings()
    for meeting in meetings:
        for task in meeting.insight.action_items:
            if task.id == task_id:
                task.status = status
                replace_meetings(meetings)
                return task
    raise HTTPException(status_code=404, detail="Task not found.")


@app.get("/api/search", response_model=list[SearchResult])
def search(q: str):
    if len(q.strip()) < 3:
        raise HTTPException(status_code=400, detail="Search query must be at least 3 characters.")
    results = []
    for _, meeting, matched_text in search_transcripts(q, load_meetings())[:5]:
        results.append(
            SearchResult(
                meeting_id=meeting.id,
                title=meeting.title,
                answer=matched_text,
                matched_text=matched_text,
            )
        )
    return results


def _build_meeting(title: str, transcript: str, audio_filename: Optional[str] = None) -> Meeting:
    return Meeting(
        id=str(uuid.uuid4()),
        title=title,
        created_at=datetime.now(timezone.utc),
        transcript=transcript,
        audio_filename=audio_filename,
        speakers=identify_speakers(transcript),
        insight=analyze_transcript(transcript),
    )


def _placeholder_transcript(filename: str) -> str:
    return (
        f"Audio file {filename} was uploaded. Connect Whisper or another speech-to-text provider "
        "to generate the transcript automatically. Speaker 1: Shrawani will review the uploaded "
        "meeting and assign owners by Friday. Speaker 2: We decided to track follow-up tasks in the dashboard."
    )
