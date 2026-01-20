"""Structured logging configuration using structlog."""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog
from structlog.types import EventDict, Processor

from sakila.config import get_settings


def add_log_level(logger: logging.Logger, method_name: str, event_dict: EventDict) -> EventDict:
    """Add the log level to the event dict."""
    if method_name == "warn":
        # structlog uses "warn", stdlib uses "warning"
        event_dict["level"] = "warning"
    else:
        event_dict["level"] = method_name
    return event_dict


def censor_sensitive_data(logger: logging.Logger, method_name: str, event_dict: EventDict) -> EventDict:
    """Censor sensitive data from logs."""
    sensitive_keys = {
        "password",
        "api_key",
        "secret",
        "token",
        "authorization",
        "auth",
        "credential",
        "private_key",
    }

    def _censor_value(key: str, value: Any) -> Any:
        """Censor value if key is sensitive."""
        if isinstance(key, str):
            key_lower = key.lower()
            if any(sens in key_lower for sens in sensitive_keys):
                return "***REDACTED***"
        if isinstance(value, dict):
            return {k: _censor_value(k, v) for k, v in value.items()}
        if isinstance(value, list):
            return [_censor_value("", v) if isinstance(v, dict) else v for v in value]
        return value

    return {k: _censor_value(k, v) for k, v in event_dict.items()}


def configure_logging(log_level: str | None = None, json_logs: bool = False) -> None:
    """
    Configure structured logging for the application.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
                  If None, will use setting from configuration.
        json_logs: If True, use JSON output format. Otherwise use console format.
    """
    if log_level is None:
        settings = get_settings()
        log_level = settings.log_level

    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, log_level),
    )

    # Configure structlog processors
    processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
        censor_sensitive_data,
    ]

    # Add appropriate renderer based on format
    if json_logs:
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(
            structlog.dev.ConsoleRenderer(
                colors=True,
                exception_formatter=structlog.dev.plain_traceback,
            )
        )

    # Configure structlog
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None) -> structlog.BoundLogger:
    """
    Get a structured logger instance.

    Args:
        name: Logger name. If None, uses the calling module's name.

    Returns:
        Configured structlog logger instance.
    """
    return structlog.get_logger(name)


# Configure logging on module import with sensible defaults
# This will be reconfigured when the application starts
try:
    configure_logging(log_level="INFO", json_logs=False)
except Exception:
    # If configuration fails during import (e.g., no .env file yet),
    # use basic configuration
    logging.basicConfig(level=logging.INFO)
