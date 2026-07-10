"""
Base executor class for all action executors.
"""

from abc import ABC, abstractmethod
from typing import Any


class BaseExecutor(ABC):
    """Base class for all action executors."""

    @abstractmethod
    def execute(self, parameters: dict[str, Any]) -> dict[str, Any]:
        """
        Execute the action with the given parameters.

        Args:
            parameters: Extracted parameters from the speech router.

        Returns:
            Dictionary containing execution result and status.
        """
        pass

    def _success(self, message: str, data: Any = None) -> dict[str, Any]:
        """Return a success response."""
        return {
            "status": "success",
            "message": message,
            "data": data,
        }

    def _error(self, message: str, error_code: str = None) -> dict[str, Any]:
        """Return an error response."""
        return {
            "status": "error",
            "message": message,
            "error_code": error_code,
        }
