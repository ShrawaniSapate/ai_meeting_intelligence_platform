from app.models import Task


def create_calendar_event(task: Task) -> dict:
    """Integration point for Google Calendar and Outlook Calendar APIs."""
    return {
        "provider": "pending",
        "task_id": task.id,
        "title": task.title,
        "deadline": task.deadline,
    }

