"""
Main speech-to-action router that orchestrates classification, extraction, and routing.
"""

import json
import re
from typing import Any, Optional

from .intents import Intent, IntentCategory, INTENT_TRIGGERS, INTENT_SCHEMAS
from .extractors import ParameterExtractor
from .clarifier import ClarificationEngine


class SpeechRouter:
    """
    Main router that processes transcribed speech into structured action plans.

    Usage:
        router = SpeechRouter()
        result = router.route("schedule a meeting with Ali tomorrow at 3pm")
        print(result.to_json())
    """

    def __init__(self, use_llm: bool = False, api_key: Optional[str] = None):
        """
        Initialize the speech router.

        Args:
            use_llm: Whether to use LLM for classification (requires OpenAI API key).
            api_key: OpenAI API key for LLM-based classification.
        """
        self.extractor = ParameterExtractor()
        self.clarifier = ClarificationEngine()
        self.use_llm = use_llm
        self.api_key = api_key
        self._client = None

        if use_llm and api_key:
            try:
                import openai
                self._client = openai.OpenAI(api_key=api_key)
            except ImportError:
                print("Warning: openai package not installed. Falling back to rule-based classification.")
                self.use_llm = False

    def route(self, transcript: str) -> Intent:
        """
        Route a transcribed utterance to a structured action plan.

        Args:
            transcript: The transcribed text from STT.

        Returns:
            Intent object with classified intent, parameters, and clarification info.
        """
        if not transcript or not transcript.strip():
            return Intent(
                intent=IntentCategory.UNCLEAR,
                confidence=0.0,
                parameters=INTENT_SCHEMAS[IntentCategory.UNCLEAR].copy(),
                raw_transcript=transcript or "",
                clarification_needed=True,
                clarification_question="I didn't catch that. Could you try again?",
            )

        # Classify intent
        intent_category, confidence = self._classify(transcript)

        # Extract parameters
        parameters = self.extractor.extract(transcript, intent_category)

        # Build intent object
        intent = Intent(
            intent=intent_category,
            confidence=confidence,
            parameters=parameters,
            raw_transcript=transcript,
        )

        # Check for clarification needs
        intent = self.clarifier.assess(intent)

        return intent

    def route_to_json(self, transcript: str) -> str:
        """
        Route and return the result as a JSON string.

        Args:
            transcript: The transcribed text from STT.

        Returns:
            JSON string of the action plan.
        """
        intent = self.route(transcript)
        return intent.model_dump_json(indent=2)

    def _classify(self, transcript: str) -> tuple[IntentCategory, float]:
        """Classify the intent of the transcript."""
        if self.use_llm and self._client:
            return self._classify_with_llm(transcript)
        return self._classify_with_rules(transcript)

    def _classify_with_rules(self, transcript: str) -> tuple[IntentCategory, float]:
        """Rule-based intent classification using keyword matching."""
        transcript_lower = transcript.lower().strip()

        # Score each intent category
        scores: dict[IntentCategory, float] = {}

        for category, triggers in INTENT_TRIGGERS.items():
            score = 0.0
            for trigger in triggers:
                if trigger in transcript_lower:
                    # Longer triggers get higher scores
                    score = max(score, len(trigger.split()) * 0.3 + 0.4)
            scores[category] = score

        # Check for special patterns
        if re.search(r"\b(send|email|write)\b.*\b(to|email)\b", transcript_lower):
            scores[IntentCategory.EMAIL_COMPOSE] = max(scores.get(IntentCategory.EMAIL_COMPOSE, 0), 0.7)

        if re.search(r"\b(schedule|book|set)\b.*\b(meeting|event|call)\b", transcript_lower):
            scores[IntentCategory.CALENDAR_CREATE] = max(scores.get(IntentCategory.CALENDAR_CREATE, 0), 0.8)

        if re.search(r"\b(search|look|find|what|who)\b", transcript_lower):
            scores[IntentCategory.WEB_SEARCH] = max(scores.get(IntentCategory.WEB_SEARCH, 0), 0.5)

        if re.search(r"\b(run|execute|test|debug)\b", transcript_lower):
            scores[IntentCategory.CODE_RUN] = max(scores.get(IntentCategory.CODE_RUN, 0), 0.6)

        if re.search(r"\b(note|remember|jot|write down)\b", transcript_lower):
            scores[IntentCategory.NOTE_CREATE] = max(scores.get(IntentCategory.NOTE_CREATE, 0), 0.6)

        if re.search(r"\b(task|todo|list|pending)\b", transcript_lower):
            scores[IntentCategory.TASK_CREATE] = max(scores.get(IntentCategory.TASK_CREATE, 0), 0.5)

        # Get the best match
        if not scores or max(scores.values()) == 0:
            # Check if it's chitchat (greetings, etc.)
            chitchat_patterns = [r"\b(hi|hello|hey|thanks|thank you|bye|goodbye)\b"]
            for pattern in chitchat_patterns:
                if re.search(pattern, transcript_lower):
                    return IntentCategory.CHITCHAT, 0.8
            return IntentCategory.UNCLEAR, 0.3

        best_category = max(scores, key=scores.get)
        confidence = min(scores[best_category], 0.99)

        return best_category, confidence

    def _classify_with_llm(self, transcript: str) -> tuple[IntentCategory, float]:
        """LLM-based intent classification using OpenAI API."""
        if not self._client:
            return self._classify_with_rules(transcript)

        try:
            categories = "\n".join([f"- {cat.value}" for cat in IntentCategory])

            response = self._client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": f"""You are an intent classifier. Classify the user's utterance into exactly ONE of these categories:
{categories}

Respond with ONLY a JSON object in this format:
{{"intent": "category_name", "confidence": 0.0-1.0}}"""
                    },
                    {
                        "role": "user",
                        "content": transcript,
                    },
                ],
                temperature=0.1,
                max_tokens=50,
            )

            result = json.loads(response.choices[0].message.content)
            intent_str = result.get("intent", "unclear")
            confidence = float(result.get("confidence", 0.5))

            try:
                intent_category = IntentCategory(intent_str)
            except ValueError:
                intent_category = IntentCategory.UNCLEAR
                confidence = 0.3

            return intent_category, confidence

        except Exception as e:
            print(f"LLM classification failed: {e}. Falling back to rules.")
            return self._classify_with_rules(transcript)

    def batch_route(self, transcripts: list[str]) -> list[Intent]:
        """
        Route multiple transcripts at once.

        Args:
            transcripts: List of transcribed texts.

        Returns:
            List of Intent objects.
        """
        return [self.route(t) for t in transcripts]
