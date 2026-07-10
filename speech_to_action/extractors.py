"""
Parameter extraction from transcribed speech.
"""

import re
from datetime import datetime, timedelta
from typing import Any, Optional

from .intents import IntentCategory, INTENT_SCHEMAS


# Filler words to strip from transcripts
FILLER_WORDS = {"um", "uh", "like", "you know", "so", "well", "actually", "basically", "right"}

# Time patterns
TIME_PATTERNS = [
    (r"(\d{1,2})\s*(?:am|pm)", lambda m: _convert_12h(m.group(1), m.group(0))),
    (r"(\d{1,2}):(\d{2})\s*(?:am|pm)?", lambda m: _convert_24h(m.group(1), m.group(2), m.group(0))),
    (r"(\d{1,2})\s*(?:o'?clock)?", lambda m: f"{int(m.group(1)):02d}:00"),
    (r"noon", lambda _: "12:00"),
    (r"midnight", lambda _: "00:00"),
    (r"morning", lambda _: "09:00"),
    (r"afternoon", lambda _: "14:00"),
    (r"evening", lambda _: "18:00"),
]

# Duration patterns
DURATION_PATTERNS = [
    (r"for\s+(\d+)\s*hours?", lambda m: int(m.group(1)) * 60),
    (r"for\s+(\d+)\s*minutes?", lambda m: int(m.group(1))),
    (r"for\s+an?\s+hour", lambda _: 60),
    (r"for\s+half\s+an?\s+hour", lambda _: 30),
    (r"(\d+)\s*h(?:ours?)?", lambda m: int(m.group(1)) * 60),
    (r"(\d+)\s*m(?:in(?:utes?)?)?", lambda m: int(m.group(1))),
]

# Date patterns
DATE_PATTERNS = [
    (r"tomorrow", lambda _: "tomorrow"),
    (r"today", lambda _: "today"),
    (r"next\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)", lambda m: f"next_{m.group(1)}"),
    (r"(monday|tuesday|wednesday|thursday|friday|saturday|sunday)", lambda m: m.group(1)),
    (r"(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?(january|february|march|april|may|june|july|august|september|october|november|december)",
     lambda m: f"{m.group(2)}_{m.group(1)}"),
    (r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2})(?:st|nd|rd|th)?",
     lambda m: f"{m.group(1)}_{m.group(2)}"),
]

# Priority patterns
PRIORITY_PATTERNS = [
    (r"urgent|asap|critical|important", "high"),
    (r"low\s*priority|whenever|not\s*urgent", "low"),
]

# Tone patterns
TONE_PATTERNS = [
    (r"formal|professional|official", "formal"),
    (r"casual|informal|friendly", "casual"),
    (r"urgent|asap|immediately", "urgent"),
]

# Search type patterns
SEARCH_TYPE_PATTERNS = [
    (r"news|recent|latest|headline", "news"),
    (r"image|photo|picture|diagram", "images"),
    (r"paper|research|study|academic|journal|arxiv", "academic"),
]

# Code action patterns
CODE_ACTION_PATTERNS = [
    (r"debug|fix|troubleshoot", "debug"),
    (r"explain|what does|how does", "explain"),
    (r"test|verify|validate", "test"),
    (r"run|execute|start", "run"),
]

# File action patterns
FILE_ACTION_PATTERNS = [
    (r"open|launch|show", "open"),
    (r"save|store|write", "save"),
    (r"delete|remove|trash", "delete"),
    (r"move|transfer|relocate", "move"),
    (r"rename|call|name", "rename"),
    (r"create|new|make", "create"),
]

# System action patterns
SYSTEM_ACTION_PATTERNS = [
    (r"turn\s*off|shutdown|power\s*off|sleep", "shutdown"),
    (r"restart|reboot", "restart"),
    (r"volume\s*(up|down|higher|lower|mute)", "volume"),
    (r"brightness\s*(up|down|higher|lower)", "brightness"),
    (r"lock\s*screen|lock", "lock"),
]

# Recurrence patterns
RECURRENCE_PATTERNS = [
    (r"daily|every\s*day", "daily"),
    (r"weekly|every\s*week", "weekly"),
    (r"monthly|every\s*month", "monthly"),
]


class ParameterExtractor:
    """Extracts structured parameters from transcribed speech."""

    def __init__(self):
        self.time_patterns = TIME_PATTERNS
        self.duration_patterns = DURATION_PATTERNS
        self.date_patterns = DATE_PATTERNS

    def extract(self, transcript: str, intent: IntentCategory) -> dict[str, Any]:
        """Extract parameters based on the classified intent."""
        cleaned = self._clean_transcript(transcript)
        schema = INTENT_SCHEMAS.get(intent, {}).copy()

        extractors = {
            IntentCategory.CALENDAR_CREATE: self._extract_calendar_create,
            IntentCategory.CALENDAR_QUERY: self._extract_calendar_query,
            IntentCategory.EMAIL_COMPOSE: self._extract_email_compose,
            IntentCategory.EMAIL_QUERY: self._extract_email_query,
            IntentCategory.WEB_SEARCH: self._extract_web_search,
            IntentCategory.CODE_RUN: self._extract_code_run,
            IntentCategory.FILE_MANAGE: self._extract_file_manage,
            IntentCategory.SYSTEM_CONTROL: self._extract_system_control,
            IntentCategory.NOTE_CREATE: self._extract_note_create,
            IntentCategory.TASK_CREATE: self._extract_task_create,
            IntentCategory.TASK_QUERY: self._extract_task_query,
            IntentCategory.CHITCHAT: self._extract_chitchat,
            IntentCategory.UNCLEAR: self._extract_unclear,
        }

        extractor = extractors.get(intent, self._extract_generic)
        extracted = extractor(cleaned, transcript)

        # Merge extracted with schema defaults
        for key, value in extracted.items():
            if key in schema:
                schema[key] = value

        return schema

    def _clean_transcript(self, transcript: str) -> str:
        """Remove filler words and normalize whitespace."""
        words = transcript.split()
        cleaned_words = [w for w in words if w.lower().strip(".,!?") not in FILLER_WORDS]
        return " ".join(cleaned_words).strip()

    def _extract_time(self, text: str) -> Optional[str]:
        """Extract time from text."""
        for pattern, converter in self.time_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return converter(match)
        return None

    def _extract_duration(self, text: str) -> Optional[int]:
        """Extract duration in minutes from text."""
        for pattern, converter in self.duration_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return converter(match)
        return None

    def _extract_date(self, text: str) -> Optional[str]:
        """Extract date from text."""
        for pattern, converter in self.date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return converter(match)
        return None

    def _extract_names(self, text: str) -> list[str]:
        """Extract names mentioned after common prepositions."""
        names = []
        # Match "with [Name]" or "to [Name]" patterns
        name_patterns = [
            r"with\s+([A-Z][a-z]+(?:\s+and\s+[A-Z][a-z]+)*)",
            r"to\s+([A-Z][a-z]+(?:\s+and\s+[A-Z][a-z]+)*)",
            r"from\s+([A-Z][a-z]+(?:\s+and\s+[A-Z][a-z]+)*)",
        ]
        for pattern in name_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if "and" in match:
                    names.extend(n.strip() for n in match.split("and"))
                else:
                    names.append(match.strip())
        return names

    def _extract_recurrence(self, text: str) -> str:
        """Extract recurrence pattern from text."""
        for pattern, value in RECURRENCE_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return value
        return "none"

    def _extract_priority(self, text: str) -> str:
        """Extract priority from text."""
        for pattern, value in PRIORITY_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                return value
        return "medium"

    def _extract_calendar_create(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract calendar.create parameters."""
        # Extract title - text between action verb and prepositions
        title = self._extract_event_title(cleaned)

        return {
            "title": title,
            "date": self._extract_date(cleaned),
            "time": self._extract_time(cleaned),
            "duration_minutes": self._extract_duration(cleaned),
            "attendees": self._extract_names(cleaned),
            "location": self._extract_location(cleaned),
            "recurrence": self._extract_recurrence(cleaned),
        }

    def _extract_event_title(self, text: str) -> Optional[str]:
        """Extract event title from text."""
        # Remove common prepositions and names to isolate the title
        cleaned = re.sub(r"\b(with|at|for|on|in|tomorrow|today|next|this)\b", "", text, flags=re.IGNORECASE)
        cleaned = re.sub(r"\b\d+\s*(?:am|pm|oclock|hours?|minutes?)\b", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()

        # Take the first few meaningful words as title
        words = cleaned.split()
        if words:
            # Limit to first 5 words
            return " ".join(words[:5])
        return None

    def _extract_location(self, text: str) -> Optional[str]:
        """Extract location from text."""
        location_patterns = [
            r"at\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
            r"in\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
            r"location[:\s]+(.+?)(?:\s+with|\s+for|\s+at|\s+$)",
        ]
        for pattern in location_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        return None

    def _extract_calendar_query(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract calendar.query parameters."""
        date_range = "today"
        specific_date = None

        if re.search(r"tomorrow", cleaned, re.IGNORECASE):
            date_range = "tomorrow"
        elif re.search(r"this\s*week", cleaned, re.IGNORECASE):
            date_range = "this_week"
        elif re.search(r"next\s*week", cleaned, re.IGNORECASE):
            date_range = "this_week"
        else:
            date = self._extract_date(cleaned)
            if date and date not in ("today", "tomorrow"):
                date_range = "specific_date"
                specific_date = date

        return {
            "date_range": date_range,
            "specific_date": specific_date,
        }

    def _extract_email_compose(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract email.compose parameters."""
        # Extract recipients
        to = []
        to_match = re.search(r"(?:to|send\s+to|email)\s+(.+?)(?:\s+about|\s+with\s+subject|\s*$)", cleaned, re.IGNORECASE)
        if to_match:
            names = to_match.group(1).strip()
            if "and" in names:
                to = [n.strip() for n in names.split("and")]
            else:
                to = [names]

        # Extract subject
        subject = None
        subject_match = re.search(r"(?:about|regarding|subject[:\s]+)(.+?)(?:\s+and\s+say|\s+with\s+the\s+message|\s*$)", cleaned, re.IGNORECASE)
        if subject_match:
            subject = subject_match.group(1).strip()

        # Extract body intent
        body_intent = None
        body_match = re.search(r"(?:say|tell|message|body[:\s]+|content[:\s]+)(.+?)(?:\s*$)", cleaned, re.IGNORECASE)
        if body_match:
            body_intent = body_match.group(1).strip()

        # Extract tone
        tone = "formal"
        for pattern, value in TONE_PATTERNS:
            if re.search(pattern, cleaned, re.IGNORECASE):
                tone = value
                break

        return {
            "to": to,
            "subject": subject,
            "body_intent": body_intent,
            "tone": tone,
            "attachments": [],
        }

    def _extract_email_query(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract email.query parameters."""
        from_person = None
        from_match = re.search(r"from\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", cleaned)
        if from_match:
            from_person = from_match.group(1)

        time_range = "all"
        if re.search(r"today", cleaned, re.IGNORECASE):
            time_range = "today"
        elif re.search(r"yesterday", cleaned, re.IGNORECASE):
            time_range = "yesterday"
        elif re.search(r"this\s*week", cleaned, re.IGNORECASE):
            time_range = "this_week"

        subject_keywords = []
        kw_match = re.search(r"(?:about|regarding|subject[:\s]+)(.+?)(?:\s+from|\s*$)", cleaned, re.IGNORECASE)
        if kw_match:
            subject_keywords = kw_match.group(1).split()

        return {
            "from_person": from_person,
            "subject_keywords": subject_keywords,
            "time_range": time_range,
        }

    def _extract_web_search(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract web.search parameters."""
        # Extract query - remove action words
        query = re.sub(r"\b(search\s+for|look\s+up|find|what\s+is|who\s+is|google)\b", "", cleaned, flags=re.IGNORECASE)
        query = re.sub(r"\s+", " ", query).strip()

        # Determine search type
        search_type = "general"
        for pattern, value in SEARCH_TYPE_PATTERNS:
            if re.search(pattern, cleaned, re.IGNORECASE):
                search_type = value
                break

        # Time filter
        time_filter = "any"
        if re.search(r"recent|latest|new|today", cleaned, re.IGNORECASE):
            time_filter = "past_week"
        elif re.search(r"this\s*month", cleaned, re.IGNORECASE):
            time_filter = "past_month"

        return {
            "query": query,
            "search_type": search_type,
            "time_filter": time_filter,
        }

    def _extract_code_run(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract code.run parameters."""
        # Determine action
        action = "run"
        for pattern, value in CODE_ACTION_PATTERNS:
            if re.search(pattern, cleaned, re.IGNORECASE):
                action = value
                break

        # Detect language
        language = None
        lang_patterns = [
            (r"python|\.py", "python"),
            (r"javascript|js|\.js", "javascript"),
            (r"bash|shell|terminal|\.sh", "bash"),
        ]
        for pattern, value in lang_patterns:
            if re.search(pattern, cleaned, re.IGNORECASE):
                language = value
                break

        # Extract target
        target = re.sub(r"\b(run|execute|test|debug|the|this|code|function|script)\b", "", cleaned, flags=re.IGNORECASE)
        target = re.sub(r"\s+", " ", target).strip() or None

        return {
            "language": language,
            "action": action,
            "target": target,
        }

    def _extract_file_manage(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract file.manage parameters."""
        # Determine action
        action = None
        for pattern, value in FILE_ACTION_PATTERNS:
            if re.search(pattern, cleaned, re.IGNORECASE):
                action = value
                break

        # Extract filename
        filename = None
        file_match = re.search(r"(?:file|document|folder)\s+(?:called|named)?\s*['\"]?(.+?)['\"]?(?:\s+to|\s+in|\s*$)", cleaned, re.IGNORECASE)
        if file_match:
            filename = file_match.group(1).strip()

        # Extract destination
        destination = None
        dest_match = re.search(r"(?:to|in|into)\s+(.+?)(?:\s+folder|\s*$)", cleaned, re.IGNORECASE)
        if dest_match:
            destination = dest_match.group(1).strip()

        return {
            "action": action,
            "filename": filename,
            "destination": destination,
            "file_type": None,
        }

    def _extract_system_control(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract system.control parameters."""
        action = None
        for pattern, value in SYSTEM_ACTION_PATTERNS:
            if re.search(pattern, cleaned, re.IGNORECASE):
                action = value
                break

        target = None
        if re.search(r"volume", cleaned, re.IGNORECASE):
            target = "volume"
        elif re.search(r"brightness", cleaned, re.IGNORECASE):
            target = "brightness"
        elif re.search(r"screen", cleaned, re.IGNORECASE):
            target = "screen"

        value = None
        vol_match = re.search(r"volume\s*(up|down|higher|lower|mute)", cleaned, re.IGNORECASE)
        if vol_match:
            value = vol_match.group(1)

        bright_match = re.search(r"brightness\s*(up|down|higher|lower)", cleaned, re.IGNORECASE)
        if bright_match:
            value = bright_match.group(1)

        return {
            "action": action,
            "target": target,
            "value": value,
        }

    def _extract_note_create(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract note.create parameters."""
        # Extract note content - text after action verb
        content = re.sub(r"\b(take\s+a\s+note|write\s+this\s+down|remember\s+that|jot\s+down|make\s+a\s+note)\b", "", cleaned, flags=re.IGNORECASE)
        content = re.sub(r"\s+", " ", content).strip() or raw

        # Infer tags from content
        tags = []
        tag_keywords = {
            "meeting": "meeting",
            "deadline": "deadline",
            "idea": "idea",
            "todo": "todo",
            "important": "important",
        }
        for keyword, tag in tag_keywords.items():
            if re.search(keyword, content, re.IGNORECASE):
                tags.append(tag)

        return {
            "content": content,
            "tags": tags,
            "notebook": "default",
        }

    def _extract_task_create(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract task.create parameters."""
        # Extract task title
        title = re.sub(r"\b(add\s+a\s+task|todo|add\s+to\s+my\s+list|i\s+need\s+to|create\s+a\s+task)\b", "", cleaned, flags=re.IGNORECASE)
        title = re.sub(r"\s+", " ", title).strip()

        return {
            "title": title or None,
            "due_date": self._extract_date(cleaned),
            "priority": self._extract_priority(cleaned),
            "project": None,
        }

    def _extract_task_query(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract task.query parameters."""
        return {"raw_intent": "list all tasks"}

    def _extract_chitchat(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract chitchat parameters."""
        return {"raw_intent": raw}

    def _extract_unclear(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Extract unclear parameters."""
        return {"raw_intent": raw}

    def _extract_generic(self, cleaned: str, raw: str) -> dict[str, Any]:
        """Generic extraction fallback."""
        return {}


def _convert_12h(hour_str: str, full_match: str) -> str:
    """Convert 12-hour time to 24-hour format."""
    hour = int(hour_str)
    if "pm" in full_match.lower() and hour != 12:
        hour += 12
    elif "am" in full_match.lower() and hour == 12:
        hour = 0
    return f"{hour:02d}:00"


def _convert_24h(hour_str: str, minute_str: str, full_match: str) -> str:
    """Convert time to 24-hour format."""
    hour = int(hour_str)
    minute = int(minute_str)
    if "pm" in full_match.lower() and hour != 12:
        hour += 12
    elif "am" in full_match.lower() and hour == 12:
        hour = 0
    return f"{hour:02d}:{minute:02d}"
