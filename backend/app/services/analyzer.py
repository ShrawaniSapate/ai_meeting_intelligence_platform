import re
import uuid
from collections import Counter
from typing import Iterable, List

from app.models import MeetingInsight, Task


OWNER_PATTERNS = [
    re.compile(
        r"(?P<owner>[A-Z][a-zA-Z]+)\s+(?:will|should|needs to|has to|is going to)\s+(?P<task>.+?)(?:\s+by\s+(?P<deadline>[^.?!]+))?[.?!]",
        re.IGNORECASE,
    ),
    re.compile(
        r"assign(?:ed)?\s+(?P<owner>[A-Z][a-zA-Z]+)\s+to\s+(?P<task>.+?)(?:\s+by\s+(?P<deadline>[^.?!]+))?[.?!]",
        re.IGNORECASE,
    ),
]

DECISION_MARKERS = ("decided", "approved", "agreed", "confirmed", "finalized")
RISK_MARKERS = ("risk", "blocked", "issue", "delay", "concern", "problem")
QUESTION_MARKERS = ("?", "can we", "should we", "what about", "how do we")
DEADLINE_WORDS = ("today", "tomorrow", "friday", "monday", "tuesday", "wednesday", "thursday", "saturday", "sunday", "next week")


def analyze_transcript(transcript: str) -> MeetingInsight:
    sentences = _split_sentences(transcript)
    tasks = _extract_tasks(sentences)
    decisions = _extract_by_markers(sentences, DECISION_MARKERS)
    risks = _extract_by_markers(sentences, RISK_MARKERS)
    questions = [sentence for sentence in sentences if _contains_any(sentence, QUESTION_MARKERS)]
    discussion_points = _important_points(sentences)

    score = _score_meeting(tasks, decisions, risks, questions, transcript)
    reasons = _score_reasons(tasks, decisions, risks, score)

    return MeetingInsight(
        action_items=tasks,
        decisions=decisions,
        risks=risks,
        questions=questions,
        discussion_points=discussion_points,
        productivity_score=score,
        productivity_reasons=reasons,
        suggestions=_suggestions(tasks, decisions, risks, questions),
    )


def identify_speakers(transcript: str) -> List[str]:
    speakers = re.findall(r"\b(Speaker\s+\d+|[A-Z][a-zA-Z]+):", transcript)
    return sorted(set(speakers))


def search_transcripts(query: str, meetings: Iterable) -> List:
    query_terms = _keywords(query)
    scored = []
    for meeting in meetings:
        chunks = _split_sentences(meeting.transcript)
        best_score = 0
        best_chunk = ""
        for chunk in chunks:
            chunk_terms = _keywords(chunk)
            score = len(query_terms.intersection(chunk_terms))
            if score > best_score:
                best_score = score
                best_chunk = chunk
        if best_score:
            scored.append((best_score, meeting, best_chunk))
    return sorted(scored, key=lambda item: item[0], reverse=True)


def _extract_tasks(sentences: List[str]) -> List[Task]:
    tasks = []
    for sentence in sentences:
        for pattern in OWNER_PATTERNS:
            match = pattern.search(sentence + ".")
            if not match:
                continue
            task_text = _clean_task(match.group("task"))
            deadline = match.groupdict().get("deadline")
            tasks.append(
                Task(
                    id=str(uuid.uuid4()),
                    title=task_text,
                    assigned_to=match.group("owner").title(),
                    deadline=deadline.strip() if deadline else _deadline_hint(sentence),
                    source_quote=sentence,
                )
            )
            break
    return tasks


def _extract_by_markers(sentences: List[str], markers: Iterable[str]) -> List[str]:
    return [sentence for sentence in sentences if _contains_any(sentence, markers)]


def _important_points(sentences: List[str]) -> List[str]:
    candidates = [s for s in sentences if len(s.split()) >= 6]
    return candidates[:8]


def _score_meeting(tasks: List[Task], decisions: List[str], risks: List[str], questions: List[str], transcript: str) -> int:
    score = 55
    score += min(len(tasks) * 8, 24)
    score += min(len(decisions) * 7, 21)
    score -= min(len(risks) * 6, 18)
    score -= 8 if _has_repetition(transcript) else 0
    score += 5 if questions else 0
    return max(5, min(score, 100))


def _score_reasons(tasks: List[Task], decisions: List[str], risks: List[str], score: int) -> List[str]:
    reasons = []
    if decisions:
        reasons.append("Clear decisions were captured.")
    if tasks:
        reasons.append("Tasks include visible owners or responsibilities.")
    if risks:
        reasons.append("Risks were raised and should be tracked.")
    if score < 70:
        reasons.append("The meeting needs clearer ownership and fewer unresolved points.")
    return reasons or ["Meeting content was captured for review."]


def _suggestions(tasks: List[Task], decisions: List[str], risks: List[str], questions: List[str]) -> List[str]:
    suggestions = []
    if not tasks:
        suggestions.append("Assign clear owners before closing the meeting.")
    if not decisions:
        suggestions.append("Record final decisions explicitly.")
    if risks:
        suggestions.append("Convert each risk into a mitigation task.")
    if questions:
        suggestions.append("Move unanswered questions into follow-up tasks.")
    return suggestions or ["Keep the current structure: decisions, owners, and deadlines are visible."]


def _split_sentences(text: str) -> List[str]:
    normalized = re.sub(r"\s+", " ", text.strip())
    return [part.strip() for part in re.split(r"(?<=[.?!])\s+", normalized) if part.strip()]


def _contains_any(text: str, markers: Iterable[str]) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in markers)


def _deadline_hint(text: str):
    lowered = text.lower()
    for word in DEADLINE_WORDS:
        if word in lowered:
            return word.title()
    return None


def _clean_task(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\s+(today|tomorrow|friday|monday|tuesday|wednesday|thursday|saturday|sunday|next week)$", "", text, flags=re.IGNORECASE)
    return text[:1].upper() + text[1:]


def _keywords(text: str) -> set:
    stopwords = {"the", "a", "an", "we", "did", "do", "what", "when", "to", "for", "and", "of", "in", "on", "regarding", "about"}
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return {word for word in words if len(word) > 2 and word not in stopwords}


def _has_repetition(text: str) -> bool:
    words = _keywords(text)
    if not words:
        return False
    counts = Counter(re.findall(r"[a-zA-Z0-9]+", text.lower()))
    repeated = [word for word in words if counts[word] >= 6]
    return len(repeated) >= 3
