"""Custom exception classes for the Sakila chatbot application."""

from __future__ import annotations


class SakilaError(Exception):
    """Base exception for all Sakila chatbot errors."""

    def __init__(self, message: str, error_code: str | None = None, details: dict[str, str] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.__class__.__name__
        self.details = details or {}

    def __str__(self) -> str:
        """Return user-friendly message without technical details."""
        return self.message

    def to_dict(self) -> dict[str, str | dict[str, str]]:
        """Convert exception to dictionary for API responses."""
        result: dict[str, str | dict[str, str]] = {
            "error_code": self.error_code,
            "message": self.message,
        }
        if self.details:
            result["details"] = self.details
        return result


class ConfigurationError(SakilaError):
    """Raised when configuration is invalid or missing."""

    def __init__(self, message: str, details: dict[str, str] | None = None) -> None:
        super().__init__(
            message=message,
            error_code="CONFIGURATION_ERROR",
            details=details,
        )


class DatabaseError(SakilaError):
    """Raised when database operations fail."""

    def __init__(self, message: str, details: dict[str, str] | None = None) -> None:
        super().__init__(
            message=message,
            error_code="DATABASE_ERROR",
            details=details,
        )


class QueryValidationError(SakilaError):
    """Raised when SQL query validation fails."""

    def __init__(self, message: str, details: dict[str, str] | None = None) -> None:
        super().__init__(
            message=message,
            error_code="QUERY_VALIDATION_ERROR",
            details=details,
        )


class LLMError(SakilaError):
    """Raised when LLM API calls fail."""

    def __init__(self, message: str, details: dict[str, str] | None = None) -> None:
        super().__init__(
            message=message,
            error_code="LLM_ERROR",
            details=details,
        )


class AgentError(SakilaError):
    """Raised when agent processing fails."""

    def __init__(self, message: str, details: dict[str, str] | None = None) -> None:
        super().__init__(
            message=message,
            error_code="AGENT_ERROR",
            details=details,
        )


class SessionError(SakilaError):
    """Raised when session management fails."""

    def __init__(self, message: str, details: dict[str, str] | None = None) -> None:
        super().__init__(
            message=message,
            error_code="SESSION_ERROR",
            details=details,
        )


class RateLimitError(SakilaError):
    """Raised when rate limit is exceeded."""

    def __init__(self, message: str, retry_after: int | None = None, details: dict[str, str] | None = None) -> None:
        details = details or {}
        if retry_after is not None:
            details["retry_after"] = str(retry_after)
        super().__init__(
            message=message,
            error_code="RATE_LIMIT_ERROR",
            details=details,
        )
        self.retry_after = retry_after
