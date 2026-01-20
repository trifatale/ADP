"""Tests for SQL query validation utilities."""

from __future__ import annotations

import pytest

from sakila.utils.validation import validate_query


@pytest.mark.unit
def test_validate_query_allows_select() -> None:
    result = validate_query("select * from film")
    assert result.is_valid is True
    assert result.error_message is None


@pytest.mark.unit
@pytest.mark.parametrize("statement", ["INSERT", "UPDATE", "DELETE", "TRUNCATE", "DROP"])
def test_validate_query_rejects_non_select(statement: str) -> None:
    result = validate_query(f"{statement} FROM film")
    assert result.is_valid is False
    assert result.error_message is not None


@pytest.mark.unit
def test_validate_query_rejects_multiple_statements() -> None:
    result = validate_query("SELECT * FROM film; DROP TABLE film;")
    assert result.is_valid is False
    assert result.error_message is not None


@pytest.mark.unit
def test_validate_query_rejects_dangerous_comment() -> None:
    result = validate_query("SELECT * FROM film -- DROP TABLE film")
    assert result.is_valid is False
    assert result.error_message is not None


@pytest.mark.unit
def test_validate_query_rejects_long_query() -> None:
    result = validate_query("SELECT 1234567890", max_length=10)
    assert result.is_valid is False
    assert result.error_message is not None
