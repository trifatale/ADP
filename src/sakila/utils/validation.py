"""SQL query validation utilities."""

from __future__ import annotations

from dataclasses import dataclass
import re

DEFAULT_MAX_QUERY_LENGTH = 5000

DANGEROUS_KEYWORDS = {
    "ALTER",
    "CREATE",
    "DELETE",
    "DROP",
    "EXEC",
    "INSERT",
    "REVOKE",
    "TRUNCATE",
    "UPDATE",
}

_COMMENT_PATTERN = re.compile(r"(--[^\n]*|/\*.*?\*/)", re.DOTALL)
_LEADING_COMMENT_PATTERN = re.compile(r"^(?:\s*(?:--[^\n]*\n|/\*.*?\*/))+", re.DOTALL)
_STATEMENT_START_PATTERN = re.compile(r"^(SELECT|WITH)\b", re.IGNORECASE)


@dataclass(frozen=True)
class ValidationResult:
    """Result of SQL query validation."""

    is_valid: bool
    error_message: str | None = None


def validate_query(sql: str, max_length: int = DEFAULT_MAX_QUERY_LENGTH) -> ValidationResult:
    """Validate SQL queries to enforce read-only constraints."""
    if not sql or not sql.strip():
        return ValidationResult(False, "Query cannot be empty.")

    if len(sql) > max_length:
        return ValidationResult(
            False,
            f"Query exceeds maximum length of {max_length} characters.",
        )

    if _has_multiple_statements(sql):
        return ValidationResult(False, "Multiple SQL statements are not allowed.")

    if _comments_contain_dangerous_keywords(sql):
        return ValidationResult(False, "SQL comments contain unsafe keywords.")

    if not _starts_with_select(sql):
        return ValidationResult(False, "Only SELECT queries are allowed.")

    return ValidationResult(True)


def _has_multiple_statements(sql: str) -> bool:
    segments = [segment.strip() for segment in sql.split(";") if segment.strip()]
    if len(segments) > 1:
        return True
    if ";" in sql and not sql.rstrip().endswith(";"):
        return True
    return False


def _comments_contain_dangerous_keywords(sql: str) -> bool:
    for comment in _COMMENT_PATTERN.findall(sql):
        comment_upper = comment.upper()
        if any(keyword in comment_upper for keyword in DANGEROUS_KEYWORDS):
            return True
    return False


def _starts_with_select(sql: str) -> bool:
    cleaned = _LEADING_COMMENT_PATTERN.sub("", sql).lstrip()
    return bool(_STATEMENT_START_PATTERN.match(cleaned))
