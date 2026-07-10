"""
Clarification engine for handling ambiguous or incomplete intents.
"""

from typing import Optional

from .intents import Intent, IntentCategory


class ClarificationEngine:
    """Determines when clarification is needed and generates questions."""

    # Critical parameters per intent that trigger clarification
    CRITICAL_PARAMS: dict[IntentCategory, list[str]] = {
        IntentCategory.CALENDAR_CREATE: ["title", "date"],
        IntentCategory.EMAIL_COMPOSE: ["to"],
        IntentCategory.EMAIL_QUERY: [],
        IntentCategory.WEB_SEARCH: ["query"],
        IntentCategory.CODE_RUN: ["target"],
        IntentCategory.FILE_MANAGE: ["action", "filename"],
        IntentCategory.SYSTEM_CONTROL: ["action"],
        IntentCategory.NOTE_CREATE: ["content"],
        IntentCategory.TASK_CREATE: ["title"],
        IntentCategory.CALENDAR_QUERY: [],
        IntentCategory.TASK_QUERY: [],
        IntentCategory.CHITCHAT: [],
        IntentCategory.UNCLEAR: [],
    }

    # Clarification questions per missing parameter
    CLARIFICATION_QUESTIONS: dict[str, str] = {
        "title": "What would you like to call this event?",
        "date": "When should I schedule this?",
        "time": "What time works for you?",
        "to": "Who would you like to send this to?",
        "query": "What would you like me to search for?",
        "target": "What would you like me to run?",
        "action": "What would you like me to do with the file?",
        "filename": "Which file are you referring to?",
        "content": "What would you like me to note down?",
        "from_person": "Who is the email from?",
    }

    def assess(self, intent: Intent) -> Intent:
        """
        Assess whether clarification is needed and update the intent accordingly.

        Args:
            intent: The classified intent to assess.

        Returns:
            Updated intent with clarification fields set if needed.
        """
        # Check confidence threshold
        if intent.confidence < 0.6:
            intent.clarification_needed = True
            intent.clarification_question = "I'm not sure what you'd like me to do. Could you rephrase that?"
            return intent

        # Check for missing critical parameters
        critical_params = self.CRITICAL_PARAMS.get(intent.intent, [])
        missing = self._find_missing_params(intent, critical_params)

        if missing:
            intent.clarification_needed = True
            intent.clarification_question = self._generate_question(missing[0])
            return intent

        intent.clarification_needed = False
        intent.clarification_question = None
        return intent

    def _find_missing_params(self, intent: Intent, critical_params: list[str]) -> list[str]:
        """Find which critical parameters are missing or empty."""
        missing = []
        for param in critical_params:
            value = intent.parameters.get(param)
            if value is None or value == [] or value == "":
                missing.append(param)
        return missing

    def _generate_question(self, missing_param: str) -> str:
        """Generate a clarification question for a missing parameter."""
        return self.CLARIFICATION_QUESTIONS.get(
            missing_param,
            f"Could you provide more details about the {missing_param}?"
        )

    def handle_ambiguous(self, transcript: str) -> Optional[str]:
        """
        Handle ambiguous inputs that could match multiple intents.

        Args:
            transcript: The raw transcribed text.

        Returns:
            A clarification question or None if not ambiguous.
        """
        ambiguous_signals = [
            ("search", "email"),
            ("open", "run"),
            ("create", "delete"),
            ("schedule", "remind"),
        ]

        words = transcript.lower().split()
        for signal_pair in ambiguous_signals:
            if all(any(s in word for word in words) for s in signal_pair):
                return f"I notice you mentioned both '{signal_pair[0]}' and '{signal_pair[1]}'. Which would you like me to do?"

        return None
