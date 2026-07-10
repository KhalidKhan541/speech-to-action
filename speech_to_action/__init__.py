"""
Speech-to-Action Routing Agent

An intelligent speech-to-action routing agent that analyzes transcribed user speech,
classifies intent, extracts structured parameters, and routes requests to action executors.
"""

from .router import SpeechRouter
from .intents import Intent, IntentCategory
from .extractors import ParameterExtractor
from .clarifier import ClarificationEngine

__version__ = "1.0.0"
__all__ = [
    "SpeechRouter",
    "Intent",
    "IntentCategory",
    "ParameterExtractor",
    "ClarificationEngine",
]
