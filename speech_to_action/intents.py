"""
Intent definitions and schemas for the speech-to-action router.
"""

from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field


class IntentCategory(str, Enum):
    """All supported intent categories."""
    CALENDAR_CREATE = "calendar.create"
    CALENDAR_QUERY = "calendar.query"
    EMAIL_COMPOSE = "email.compose"
    EMAIL_QUERY = "email.query"
    WEB_SEARCH = "web.search"
    CODE_RUN = "code.run"
    FILE_MANAGE = "file.manage"
    SYSTEM_CONTROL = "system.control"
    NOTE_CREATE = "note.create"
    TASK_CREATE = "task.create"
    TASK_QUERY = "task.query"
    CHITCHAT = "chitchat"
    UNCLEAR = "unclear"


class Intent(BaseModel):
    """Represents a classified intent with parameters."""
    intent: IntentCategory
    confidence: float = Field(ge=0.0, le=1.0)
    parameters: dict[str, Any] = {}
    raw_transcript: str
    clarification_needed: bool = False
    clarification_question: Optional[str] = None


# Intent trigger keywords for rule-based classification
INTENT_TRIGGERS: dict[IntentCategory, list[str]] = {
    IntentCategory.CALENDAR_CREATE: [
        "schedule", "book", "set a meeting", "remind me",
        "add to calendar", "create event", "plan a meeting",
    ],
    IntentCategory.CALENDAR_QUERY: [
        "what's on my calendar", "do i have anything",
        "when is my next meeting", "check my schedule",
        "what meetings do i have",
    ],
    IntentCategory.EMAIL_COMPOSE: [
        "send an email", "write to", "draft a message",
        "email", "compose an email", "send a mail",
    ],
    IntentCategory.EMAIL_QUERY: [
        "did", "reply", "check my inbox", "any emails from",
        "check email", "new emails",
    ],
    IntentCategory.WEB_SEARCH: [
        "search for", "look up", "find information about",
        "what is", "who is", "google", "search",
    ],
    IntentCategory.CODE_RUN: [
        "run this code", "execute", "test the function",
        "debug", "run the script", "execute code",
    ],
    IntentCategory.FILE_MANAGE: [
        "open", "save", "delete", "move", "rename",
        "create a file", "file", "folder",
    ],
    IntentCategory.SYSTEM_CONTROL: [
        "turn off", "restart", "volume", "brightness",
        "lock screen", "shutdown", "sleep",
    ],
    IntentCategory.NOTE_CREATE: [
        "take a note", "write this down", "remember that",
        "jot down", "make a note", "note",
    ],
    IntentCategory.TASK_CREATE: [
        "add a task", "todo", "add to my list",
        "i need to", "create a task", "task",
    ],
    IntentCategory.TASK_QUERY: [
        "what are my tasks", "what's pending",
        "show my todos", "list tasks", "my tasks",
    ],
}


# Default parameter schemas per intent
INTENT_SCHEMAS: dict[IntentCategory, dict[str, Any]] = {
    IntentCategory.CALENDAR_CREATE: {
        "title": None,
        "date": None,
        "time": None,
        "duration_minutes": None,
        "attendees": [],
        "location": None,
        "recurrence": "none",
    },
    IntentCategory.CALENDAR_QUERY: {
        "date_range": "today",
        "specific_date": None,
    },
    IntentCategory.EMAIL_COMPOSE: {
        "to": [],
        "subject": None,
        "body_intent": None,
        "tone": "formal",
        "attachments": [],
    },
    IntentCategory.EMAIL_QUERY: {
        "from_person": None,
        "subject_keywords": [],
        "time_range": "all",
    },
    IntentCategory.WEB_SEARCH: {
        "query": None,
        "search_type": "general",
        "time_filter": "any",
    },
    IntentCategory.CODE_RUN: {
        "language": None,
        "action": "run",
        "target": None,
    },
    IntentCategory.FILE_MANAGE: {
        "action": None,
        "filename": None,
        "destination": None,
        "file_type": None,
    },
    IntentCategory.SYSTEM_CONTROL: {
        "action": None,
        "target": None,
        "value": None,
    },
    IntentCategory.NOTE_CREATE: {
        "content": None,
        "tags": [],
        "notebook": "default",
    },
    IntentCategory.TASK_CREATE: {
        "title": None,
        "due_date": None,
        "priority": "medium",
        "project": None,
    },
    IntentCategory.TASK_QUERY: {
        "raw_intent": "list all tasks",
    },
    IntentCategory.CHITCHAT: {
        "raw_intent": None,
    },
    IntentCategory.UNCLEAR: {
        "raw_intent": None,
    },
}
