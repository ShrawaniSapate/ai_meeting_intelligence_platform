from typing import Iterable

from app.models import Task


def build_daily_reminder(tasks: Iterable[Task]) -> str:
    lines = ["Good Morning!", "", "Today's Tasks", ""]
    lines.extend(f"- {task.title}" for task in tasks)
    return "\n".join(lines)
