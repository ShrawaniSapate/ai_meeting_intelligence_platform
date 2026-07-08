from app.models import MeetingInsight
from app.services.analyzer import analyze_transcript


def extract_meeting_intelligence(transcript: str) -> MeetingInsight:
    """Integration point for an LLM extraction chain."""
    return analyze_transcript(transcript)

