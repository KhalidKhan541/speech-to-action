"""
Action executors for routing speech intents to actual actions.
"""

from .calendar import CalendarExecutor
from .email import EmailExecutor
from .web import WebExecutor
from .code import CodeExecutor
from .file import FileExecutor
from .system import SystemExecutor
from .note import NoteExecutor
from .task import TaskExecutor

__all__ = [
    "CalendarExecutor",
    "EmailExecutor",
    "WebExecutor",
    "CodeExecutor",
    "FileExecutor",
    "SystemExecutor",
    "NoteExecutor",
    "TaskExecutor",
]
