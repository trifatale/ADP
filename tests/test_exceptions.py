"""Tests for custom exception classes."""

from __future__ import annotations

import pytest

from sakila.exceptions import (
    AgentError,
    ConfigurationError,
    DatabaseError,
    LLMError,
    QueryValidationError,
    RateLimitError,
    SakilaError,
    SessionError,
)


@pytest.mark.unit
def test_base_exception_message() -> None:
    """Test that base exception stores and returns message correctly."""
    error = SakilaError("Test error message")
    assert str(error) == "Test error message"
    assert error.message == "Test error message"


@pytest.mark.unit
def test_exception_to_dict() -> None:
    """Test exception serialization to dictionary."""
    error = DatabaseError(
        "Database connection failed",
        details={"host": "localhost", "port": "5432"},
    )

    result = error.to_dict()
    assert result["error_code"] == "DATABASE_ERROR"
    assert result["message"] == "Database connection failed"
    assert isinstance(result["details"], dict)
    assert result["details"]["host"] == "localhost"


@pytest.mark.unit
def test_configuration_error() -> None:
    """Test ConfigurationError with details."""
    error = ConfigurationError(
        "Missing API key",
        details={"required_field": "OPENAI_API_KEY"},
    )

    assert error.error_code == "CONFIGURATION_ERROR"
    assert "Missing API key" in str(error)


@pytest.mark.unit
def test_rate_limit_error_with_retry_after() -> None:
    """Test RateLimitError includes retry_after information."""
    error = RateLimitError(
        "Rate limit exceeded",
        retry_after=60,
    )

    assert error.error_code == "RATE_LIMIT_ERROR"
    assert error.retry_after == 60
    assert error.details["retry_after"] == "60"


@pytest.mark.unit
def test_error_codes_are_unique() -> None:
    """Test that all error codes are unique."""
    errors = [
        ConfigurationError("test"),
        DatabaseError("test"),
        QueryValidationError("test"),
        LLMError("test"),
        AgentError("test"),
        SessionError("test"),
        RateLimitError("test"),
    ]

    error_codes = [e.error_code for e in errors]
    assert len(error_codes) == len(set(error_codes)), "Error codes must be unique"


@pytest.mark.unit
def test_user_message_does_not_expose_internals() -> None:
    """Test that string representation doesn't expose technical details."""
    error = DatabaseError(
        "Database unavailable",
        details={"internal_error": "connection refused at tcp://internal-host:5432"},
    )

    error_str = str(error)
    # User message should not contain internal details
    assert "internal-host" not in error_str
    assert "tcp://" not in error_str
    # But should contain user-friendly message
    assert "Database unavailable" in error_str
