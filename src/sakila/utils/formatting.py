"""Utilities for formatting database query results for display."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any


def format_currency(amount: float | Decimal | None) -> str:
    """
    Format a monetary amount as currency with $ symbol and 2 decimal places.

    Args:
        amount: The amount to format. Can be None.

    Returns:
        Formatted currency string.

    Examples:
        >>> format_currency(10.5)
        '$10.50'
        >>> format_currency(0)
        '$0.00'
        >>> format_currency(None)
        'N/A'
    """
    if amount is None:
        return "N/A"
    return f"${float(amount):.2f}"


def format_date(date_value: date | datetime | str | None) -> str:
    """
    Format a date value in human-readable format.

    Args:
        date_value: The date to format. Can be a date, datetime, string, or None.

    Returns:
        Formatted date string.

    Examples:
        >>> from datetime import date
        >>> format_date(date(2024, 1, 15))
        '2024-01-15'
        >>> format_date(None)
        'N/A'
    """
    if date_value is None:
        return "N/A"

    if isinstance(date_value, str):
        return date_value

    if isinstance(date_value, datetime):
        return date_value.strftime("%Y-%m-%d %H:%M:%S")

    return date_value.strftime("%Y-%m-%d")


def format_value(value: Any) -> str:
    """
    Format a single value for display, handling None and various types.

    Args:
        value: The value to format.

    Returns:
        Formatted string representation.
    """
    if value is None:
        return "N/A"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (date, datetime)):
        return format_date(value)
    if isinstance(value, (Decimal, float)):
        # Check if it looks like currency (2 decimal places max)
        if isinstance(value, Decimal) or (value != 0 and abs(value) < 100000):
            str_val = str(value)
            if "." in str_val:
                decimal_places = len(str_val.split(".")[1])
                if decimal_places <= 2:
                    return format_currency(value)
        return str(value)
    return str(value)


def format_as_table(rows: list[dict[str, Any]], max_col_width: int = 50) -> str:
    """
    Format query results as an aligned table.

    Args:
        rows: List of dictionaries representing rows.
        max_col_width: Maximum column width before truncation.

    Returns:
        Formatted table string.

    Examples:
        >>> rows = [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]
        >>> print(format_as_table(rows))
        id  | name
        --- | -----
        1   | Alice
        2   | Bob
    """
    if not rows:
        return "No results found."

    # Get headers from first row
    headers = list(rows[0].keys())

    # Calculate column widths
    col_widths: dict[str, int] = {}
    for header in headers:
        # Start with header width
        col_widths[header] = len(header)
        # Check all row values
        for row in rows:
            value_str = format_value(row.get(header))
            # Truncate if too long
            if len(value_str) > max_col_width:
                value_str = value_str[: max_col_width - 3] + "..."
            col_widths[header] = max(col_widths[header], len(value_str))

    # Build table
    lines: list[str] = []

    # Header row
    header_row = " | ".join(h.ljust(col_widths[h]) for h in headers)
    lines.append(header_row)

    # Separator
    separator = "-|-".join("-" * col_widths[h] for h in headers)
    lines.append(separator)

    # Data rows
    for row in rows:
        values: list[str] = []
        for header in headers:
            value_str = format_value(row.get(header))
            if len(value_str) > max_col_width:
                value_str = value_str[: max_col_width - 3] + "..."
            values.append(value_str.ljust(col_widths[header]))
        lines.append(" | ".join(values))

    return "\n".join(lines)


def format_as_summary(row: dict[str, Any]) -> str:
    """
    Format a single row as key-value pairs.

    Args:
        row: Dictionary representing a single row.

    Returns:
        Formatted summary string.

    Examples:
        >>> row = {"id": 1, "name": "Alice", "age": 30}
        >>> print(format_as_summary(row))
        id: 1
        name: Alice
        age: 30
    """
    if not row:
        return "No data."

    lines: list[str] = []
    max_key_length = max(len(str(k)) for k in row.keys())

    for key, value in row.items():
        formatted_value = format_value(value)
        lines.append(f"{str(key).ljust(max_key_length)}: {formatted_value}")

    return "\n".join(lines)


def truncate_results(rows: list[dict[str, Any]], limit: int) -> tuple[list[dict[str, Any]], str | None]:
    """
    Truncate results to a limit and return a message if truncated.

    Args:
        rows: List of result rows.
        limit: Maximum number of rows to return.

    Returns:
        Tuple of (truncated_rows, message).
        Message is None if not truncated, otherwise describes how many more rows exist.

    Examples:
        >>> rows = [{"id": i} for i in range(100)]
        >>> truncated, msg = truncate_results(rows, 10)
        >>> len(truncated)
        10
        >>> msg
        '... and 90 more rows'
    """
    if len(rows) <= limit:
        return rows, None

    remaining = len(rows) - limit
    message = f"... and {remaining} more row{'s' if remaining != 1 else ''}"
    return rows[:limit], message


def format_count(count: int, singular: str = "row", plural: str | None = None) -> str:
    """
    Format a count with proper singular/plural form.

    Args:
        count: The count value.
        singular: Singular form of the noun.
        plural: Plural form of the noun. If None, adds 's' to singular.

    Returns:
        Formatted count string.

    Examples:
        >>> format_count(1, "row")
        '1 row'
        >>> format_count(5, "row")
        '5 rows'
        >>> format_count(1, "category", "categories")
        '1 category'
    """
    if plural is None:
        plural = singular + "s"
    return f"{count} {singular if count == 1 else plural}"
