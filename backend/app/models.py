from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    pending = "pending"
    completed = "completed"
    overdue = "overdue"


class Task(BaseModel):
    id: str
    title: str
    assigned_to: Optional[str] = None
    deadline: Optional[str] = None
    status: TaskStatus = TaskStatus.pending
    source_quote: Optional[str] = None


class MeetingInsight(BaseModel):
    action_items: List[Task] = Field(default_factory=list)
    decisions: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)
    questions: List[str] = Field(default_factory=list)
    discussion_points: List[str] = Field(default_factory=list)
    productivity_score: int = 0
    productivity_reasons: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)


class Meeting(BaseModel):
    id: str
    title: str
    created_at: datetime
    transcript: str
    audio_filename: Optional[str] = None
    speakers: List[str] = Field(default_factory=list)
    insight: MeetingInsight


class MeetingCreate(BaseModel):
    title: str = "Untitled Meeting"
    transcript: str


class SearchResult(BaseModel):
    meeting_id: str
    title: str
    answer: str
    matched_text: str

