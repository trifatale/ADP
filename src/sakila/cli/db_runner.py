"""CLI tool for database operations and health checks."""

from __future__ import annotations

import asyncio
import sys
from enum import Enum

import click

from sakila.config import get_settings
from sakila.database.health import check_database_health, verify_sakila_data
from sakila.database.pool import close_pool, init_pool, get_connection
from sakila.exceptions import DatabaseError, QueryValidationError
from sakila.logging_config import configure_logging, get_logger
from sakila.utils.formatting import format_as_table

log = get_logger(__name__)


class OutputFormat(str, Enum):
    """Output format options."""

    TABLE = "table"
    JSON = "json"
    CSV = "csv"


@click.group()
@click.option("--log-level", default="INFO", help="Logging level")
@click.option("--json-logs", is_flag=True, help="Output logs as JSON")
def cli(log_level: str, json_logs: bool) -> None:
    """Sakila database CLI tool."""
    configure_logging(log_level=log_level, json_logs=json_logs)


@cli.command()
def health() -> None:
    """Check database health and connectivity."""
    asyncio.run(_health_check())


async def _health_check() -> None:
    """Async health check implementation."""
    try:
        await init_pool()

        click.echo("Checking database health...")
        result = await check_database_health()

        click.echo(f"\nStatus: {result['status'].upper()}")
        click.echo(f"Connection: {'✓' if result['connection_ok'] else '✗'}")
        click.echo(f"Latency: {result['latency_ms']:.2f}ms")
        click.echo(f"Schema Valid: {'✓' if result['schema_valid'] else '✗'}")

        if result["missing_tables"]:
            click.echo(f"\nMissing tables: {', '.join(result['missing_tables'])}")

        if result["table_counts"]:
            click.echo("\nTable Counts:")
            for table, count in sorted(result["table_counts"].items()):
                click.echo(f"  {table}: {count}")

        if result["status"] == "healthy":
            click.echo("\nVerifying Sakila sample data...")
            if await verify_sakila_data():
                click.echo("✓ Sample data verified")
            else:
                click.echo("✗ Sample data verification failed")
                sys.exit(1)
        else:
            sys.exit(1)

    except DatabaseError as e:
        click.echo(f"✗ Error: {e.message}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"✗ Unexpected error: {e}", err=True)
        log.exception("health_check_failed")
        sys.exit(1)
    finally:
        await close_pool()


@cli.command()
@click.argument("sql")
@click.option(
    "--format",
    "output_format",
    type=click.Choice([f.value for f in OutputFormat]),
    default=OutputFormat.TABLE.value,
    help="Output format",
)
def query(sql: str, output_format: str) -> None:
    """Execute a SQL query and display results."""
    asyncio.run(_execute_query(sql, OutputFormat(output_format)))


async def _execute_query(sql: str, output_format: OutputFormat) -> None:
    """Async query execution implementation."""
    try:
        await init_pool()

        # Basic validation - only SELECT queries allowed
        sql_upper = sql.strip().upper()
        if not sql_upper.startswith("SELECT"):
            raise QueryValidationError(
                "Only SELECT queries are allowed",
                details={"query_type": sql_upper.split()[0] if sql_upper else "unknown"},
            )

        async with get_connection() as conn:
            rows = await conn.fetch(sql)

        if not rows:
            click.echo("No results found.")
            return

        # Convert rows to list of dicts
        results = [dict(row) for row in rows]

        # Format output
        if output_format == OutputFormat.TABLE:
            click.echo(format_as_table(results))
        elif output_format == OutputFormat.JSON:
            import json

            click.echo(json.dumps(results, indent=2, default=str))
        elif output_format == OutputFormat.CSV:
            import csv
            import io

            output = io.StringIO()
            if results:
                writer = csv.DictWriter(output, fieldnames=results[0].keys())
                writer.writeheader()
                writer.writerows(results)
            click.echo(output.getvalue())

        click.echo(f"\n({len(results)} row{'s' if len(results) != 1 else ''})")

    except QueryValidationError as e:
        click.echo(f"✗ Validation Error: {e.message}", err=True)
        sys.exit(1)
    except DatabaseError as e:
        click.echo(f"✗ Database Error: {e.message}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        log.exception("query_execution_failed")
        sys.exit(1)
    finally:
        await close_pool()


@cli.command()
def interactive() -> None:
    """Start an interactive SQL query session."""
    asyncio.run(_interactive_mode())


async def _interactive_mode() -> None:
    """Async interactive mode implementation."""
    try:
        await init_pool()
        click.echo("Interactive SQL query mode. Type 'exit' or 'quit' to end.\n")

        while True:
            try:
                sql = click.prompt("SQL", type=str)
                sql = sql.strip()

                if sql.lower() in ("exit", "quit"):
                    break

                if not sql:
                    continue

                await _execute_query_simple(sql)

            except (KeyboardInterrupt, EOFError):
                click.echo("\nExiting...")
                break
            except Exception as e:
                click.echo(f"Error: {e}", err=True)
                continue

    finally:
        await close_pool()


async def _execute_query_simple(sql: str) -> None:
    """Execute query in interactive mode."""
    sql_upper = sql.strip().upper()
    if not sql_upper.startswith("SELECT"):
        click.echo("Only SELECT queries are allowed")
        return

    async with get_connection() as conn:
        rows = await conn.fetch(sql)

    if not rows:
        click.echo("No results found.\n")
        return

    results = [dict(row) for row in rows]
    click.echo(format_as_table(results))
    click.echo(f"\n({len(results)} row{'s' if len(results) != 1 else ''})\n")


def main() -> None:
    """Entry point for the CLI."""
    cli()


if __name__ == "__main__":
    main()
