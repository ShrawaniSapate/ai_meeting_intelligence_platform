import json
from pathlib import Path
from typing import List

from app.models import Meeting


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
MEETINGS_FILE = DATA_DIR / "meetings.json"


def load_meetings() -> List[Meeting]:
    if not MEETINGS_FILE.exists():
        return []
    with MEETINGS_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)
    return [Meeting.model_validate(item) for item in data]


def save_meeting(meeting: Meeting) -> Meeting:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    meetings = load_meetings()
    meetings.append(meeting)
    with MEETINGS_FILE.open("w", encoding="utf-8") as file:
        json.dump([item.model_dump(mode="json") for item in meetings], file, indent=2)
    return meeting


def replace_meetings(meetings: List[Meeting]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with MEETINGS_FILE.open("w", encoding="utf-8") as file:
        json.dump([item.model_dump(mode="json") for item in meetings], file, indent=2)
