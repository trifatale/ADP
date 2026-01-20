"""Tests for formatting utilities."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from sakila.utils.formatting import (
    format_as_summary,
    format_as_table,
    format_count,
    format_currency,
    format_date,
    format_value,
    truncate_results,
)


@pytest.mark.unit
def test_format_currency_valid_amounts() -> None:
    """Test currency formatting with valid amounts."""
    assert format_currency(10.5) == "$10.50"
    assert format_currency(0) == "$0.00"
    assert format_currency(1000.99) == "$1000.99"
    assert format_currency(Decimal("25.50")) == "$25.50"


@pytest.mark.unit
def test_format_currency_negative() -> None:
    """Test currency formatting with negative amounts."""
    assert format_currency(-10.50) == "$-10.50"


@pytest.mark.unit
def test_format_currency_none() -> None:
    """Test currency formatting with None."""
    assert format_currency(None) == "N/A"


@pytest.mark.unit
def test_format_date_with_date_object() -> None:
    """Test date formatting with date object."""
    test_date = date(2024, 1, 15)
    assert format_date(test_date) == "2024-01-15"


@pytest.mark.unit
def test_format_date_with_datetime_object() -> None:
    """Test date formatting with datetime object."""
    test_datetime = datetime(2024, 1, 15, 14, 30, 0)
    assert format_date(test_datetime) == "2024-01-15 14:30:00"


@pytest.mark.unit
def test_format_date_with_none() -> None:
    """Test date formatting with None."""
    assert format_date(None) == "N/A"


@pytest.mark.unit
def test_format_value_handles_none() -> None:
    """Test value formatting handles None."""
    assert format_value(None) == "N/A"


@pytest.mark.unit
def test_format_value_handles_boolean() -> None:
    """Test value formatting handles booleans."""
    assert format_value(True) == "Yes"
    assert format_value(False) == "No"


@pytest.mark.unit
def test_format_as_table_empty_results() -> None:
    """Test table formatting with empty results."""
    assert format_as_table([]) == "No results found."


@pytest.mark.unit
def test_format_as_table_with_data() -> None:
    """Test table formatting with actual data."""
    rows = [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
    ]

    result = format_as_table(rows)
    assert "Alice" in result
    assert "Bob" in result
    assert "id" in result
    assert "name" in result
    # Should have separator line
    assert "---" in result or "-|-" in result


@pytest.mark.unit
def test_format_as_table_handles_varying_widths() -> None:
    """Test table formatting with varying column widths."""
    rows = [
        {"id": 1, "name": "A"},
        {"id": 2, "name": "Very Long Name Here"},
    ]

    result = format_as_table(rows)
    lines = result.split("\n")
    # All lines should have similar structure (accounting for column widths)
    assert len(lines) >= 3  # Header, separator, at least one row


@pytest.mark.unit
def test_format_as_summary_single_row() -> None:
    """Test summary formatting for single row."""
    row = {"id": 1, "name": "Alice", "age": 30}
    result = format_as_summary(row)

    assert "id" in result
    assert "name" in result
    assert "age" in result
    assert "Alice" in result
    assert "30" in result


@pytest.mark.unit
def test_format_as_summary_empty_row() -> None:
    """Test summary formatting with empty row."""
    assert format_as_summary({}) == "No data."


@pytest.mark.unit
def test_truncate_results_below_limit() -> None:
    """Test truncation when results are below limit."""
    rows = [{"id": i} for i in range(5)]
    truncated, message = truncate_results(rows, 10)

    assert len(truncated) == 5
    assert message is None


@pytest.mark.unit
def test_truncate_results_above_limit() -> None:
    """Test truncation when results exceed limit."""
    rows = [{"id": i} for i in range(100)]
    truncated, message = truncate_results(rows, 10)

    assert len(truncated) == 10
    assert message == "... and 90 more rows"


@pytest.mark.unit
def test_truncate_results_message_singular() -> None:
    """Test truncation message uses singular form correctly."""
    rows = [{"id": i} for i in range(11)]
    _, message = truncate_results(rows, 10)

    assert message == "... and 1 more row"


@pytest.mark.unit
def test_format_count_singular() -> None:
    """Test count formatting with singular."""
    assert format_count(1, "row") == "1 row"


@pytest.mark.unit
def test_format_count_plural() -> None:
    """Test count formatting with plural."""
    assert format_count(5, "row") == "5 rows"
    assert format_count(0, "row") == "0 rows"


@pytest.mark.unit
def test_format_count_custom_plural() -> None:
    """Test count formatting with custom plural form."""
    assert format_count(1, "category", "categories") == "1 category"
    assert format_count(5, "category", "categories") == "5 categories"
