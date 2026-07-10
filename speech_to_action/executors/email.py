"""
Email action executor stub.
"""

from typing import Any

from .base import BaseExecutor


class EmailExecutor(BaseExecutor):
    """Executor for email-related actions (compose, query)."""

    def execute(self, parameters: dict[str, Any]) -> dict[str, Any]:
        """
        Execute email action.

        In production, this would integrate with Gmail, Outlook, etc.
        """
        to = parameters.get("to", [])
        subject = parameters.get("subject", "No Subject")
        body_intent = parameters.get("body_intent", "")
        tone = parameters.get("tone", "formal")

        return self._success(
            f"Email prepared for {', '.join(to) if to else 'no recipient'}",
            {
                "action": "compose",
                "email": {
                    "to": to,
                    "subject": subject,
                    "body_intent": body_intent,
                    "tone": tone,
                    "attachments": parameters.get("attachments", []),
                },
            },
        )
