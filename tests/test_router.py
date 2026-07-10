"""
Tests for the speech-to-action router.
"""

import json
import pytest

from speech_to_action import SpeechRouter
from speech_to_action.intents import IntentCategory


@pytest.fixture
def router():
    """Create a SpeechRouter instance for testing."""
    return SpeechRouter()


class TestSpeechRouter:
    """Test cases for SpeechRouter."""

    def test_route_calendar_create(self, router):
        """Test calendar.create intent classification."""
        result = router.route("schedule a meeting with Ali tomorrow at 3pm")
        assert result.intent == IntentCategory.CALENDAR_CREATE
        assert result.confidence > 0.5
        assert result.parameters.get("attendees") == ["Ali"]
        assert result.parameters.get("time") == "15:00"
        assert result.parameters.get("date") == "tomorrow"

    def test_route_calendar_create_with_duration(self, router):
        """Test calendar.create with duration extraction."""
        result = router.route("book a call with Hamza for an hour")
        assert result.intent == IntentCategory.CALENDAR_CREATE
        assert result.parameters.get("duration_minutes") == 60

    def test_route_web_search(self, router):
        """Test web.search intent classification."""
        result = router.route("search for recent papers on diffusion models")
        assert result.intent == IntentCategory.WEB_SEARCH
        assert "diffusion models" in result.parameters.get("query", "")
        assert result.parameters.get("search_type") == "academic"

    def test_route_email_compose(self, router):
        """Test email.compose intent classification."""
        result = router.route("send an email to John about the project update")
        assert result.intent == IntentCategory.EMAIL_COMPOSE
        assert "John" in result.parameters.get("to", [])

    def test_route_email_compose_no_recipient(self, router):
        """Test email.compose with missing recipient triggers clarification."""
        result = router.route("send an email")
        assert result.intent == IntentCategory.EMAIL_COMPOSE
        assert result.clarification_needed is True
        assert result.clarification_question is not None

    def test_route_task_create(self, router):
        """Test task.create intent classification."""
        result = router.route("add a task to review the PR")
        assert result.intent == IntentCategory.TASK_CREATE
        assert result.parameters.get("title") is not None

    def test_route_note_create(self, router):
        """Test note.create intent classification."""
        result = router.route("take a note remember to buy groceries")
        assert result.intent == IntentCategory.NOTE_CREATE
        assert result.parameters.get("content") is not None

    def test_route_chitchat(self, router):
        """Test chitchat intent classification."""
        result = router.route("hello how are you")
        assert result.intent == IntentCategory.CHITCHAT

    def test_route_empty_input(self, router):
        """Test empty input handling."""
        result = router.route("")
        assert result.intent == IntentCategory.UNCLEAR
        assert result.clarification_needed is True

    def test_route_none_input(self, router):
        """Test None input handling."""
        result = router.route(None)
        assert result.intent == IntentCategory.UNCLEAR

    def test_route_json_output(self, router):
        """Test JSON output format."""
        json_str = router.route_to_json("schedule a meeting tomorrow")
        data = json.loads(json_str)
        assert "intent" in data
        assert "confidence" in data
        assert "parameters" in data
        assert "raw_transcript" in data

    def test_batch_route(self, router):
        """Test batch routing."""
        transcripts = [
            "schedule a meeting",
            "search for something",
            "hello",
        ]
        results = router.batch_route(transcripts)
        assert len(results) == 3
        assert all(r.intent is not None for r in results)

    def test_confidence_range(self, router):
        """Test that confidence is always between 0 and 1."""
        test_cases = [
            "schedule a meeting",
            "hello",
            "asdfghjkl",
            "",
        ]
        for transcript in test_cases:
            result = router.route(transcript)
            assert 0.0 <= result.confidence <= 1.0


class TestTimeExtraction:
    """Test time extraction from transcripts."""

    def test_12h_format(self, router):
        """Test 12-hour time format."""
        result = router.route("meeting at 3pm")
        assert result.parameters.get("time") == "15:00"

    def test_12h_morning(self, router):
        """Test morning time format."""
        result = router.route("meeting at 9am")
        assert result.parameters.get("time") == "09:00"

    def test_24h_format(self, router):
        """Test 24-hour time format."""
        result = router.route("meeting at 14:30")
        assert result.parameters.get("time") == "14:30"

    def test_noon(self, router):
        """Test noon keyword."""
        result = router.route("meeting at noon")
        assert result.parameters.get("time") == "12:00"


class TestDateExtraction:
    """Test date extraction from transcripts."""

    def test_tomorrow(self, router):
        """Test tomorrow date extraction."""
        result = router.route("meeting tomorrow")
        assert result.parameters.get("date") == "tomorrow"

    def test_today(self, router):
        """Test today date extraction."""
        result = router.route("meeting today")
        assert result.parameters.get("date") == "today"

    def test_next_monday(self, router):
        """Test next weekday extraction."""
        result = router.route("meeting next Monday")
        assert result.parameters.get("date") == "next_monday"


class TestDurationExtraction:
    """Test duration extraction from transcripts."""

    def test_hours(self, router):
        """Test hour-based duration."""
        result = router.route("meeting for 2 hours")
        assert result.parameters.get("duration_minutes") == 120

    def test_minutes(self, router):
        """Test minute-based duration."""
        result = router.route("meeting for 30 minutes")
        assert result.parameters.get("duration_minutes") == 30

    def test_an_hour(self, router):
        """Test 'an hour' duration."""
        result = router.route("meeting for an hour")
        assert result.parameters.get("duration_minutes") == 60
