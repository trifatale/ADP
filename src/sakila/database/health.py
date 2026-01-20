"""Database health check utilities."""

from __future__ import annotations

import time
from typing import TypedDict

import asyncpg

from sakila.database.pool import get_connection, get_pool
from sakila.exceptions import DatabaseError
from sakila.logging_config import get_logger

log = get_logger(__name__)


class HealthCheckResult(TypedDict):
    """Result of a database health check."""

    status: str
    connection_ok: bool
    latency_ms: float
    schema_valid: bool
    table_counts: dict[str, int]
    missing_tables: list[str]


# Core tables that must exist in Sakila database
REQUIRED_TABLES = [
    "film",
    "actor",
    "rental",
    "payment",
    "customer",
    "inventory",
    "store",
    "staff",
    "category",
    "address",
    "city",
    "country",
    "language",
]


async def check_database_health() -> HealthCheckResult:
    """
    Perform a comprehensive database health check.

    Returns:
        HealthCheckResult with status information.

    Raises:
        DatabaseError: If basic connectivity fails.
    """
    start_time = time.time()
    result: HealthCheckResult = {
        "status": "unknown",
        "connection_ok": False,
        "latency_ms": 0.0,
        "schema_valid": False,
        "table_counts": {},
        "missing_tables": [],
    }

    try:
        # Test basic connectivity
        pool = get_pool()
        log.debug("Testing database connectivity")

        async with get_connection() as conn:
            # Simple query to test connection
            await conn.fetchval("SELECT 1")
            result["connection_ok"] = True

            # Measure latency
            result["latency_ms"] = (time.time() - start_time) * 1000

            # Check for required tables
            log.debug("Checking database schema")
            existing_tables = await _get_existing_tables(conn)

            missing = []
            for table in REQUIRED_TABLES:
                if table not in existing_tables:
                    missing.append(table)
                    log.warning("Required table missing", table=table)

            result["missing_tables"] = missing
            result["schema_valid"] = len(missing) == 0

            # Get row counts for existing core tables
            if result["schema_valid"]:
                log.debug("Fetching table counts")
                result["table_counts"] = await _get_table_counts(conn)

            # Determine overall status
            if result["connection_ok"] and result["schema_valid"]:
                result["status"] = "healthy"
                log.info(
                    "Database health check passed",
                    latency_ms=result["latency_ms"],
                )
            elif result["connection_ok"]:
                result["status"] = "degraded"
                log.warning(
                    "Database connected but schema incomplete",
                    missing_tables=missing,
                )
            else:
                result["status"] = "unhealthy"
                log.error("Database health check failed")

    except DatabaseError:
        # Re-raise database errors
        raise
    except Exception as e:
        log.exception("Health check failed with unexpected error")
        result["status"] = "unhealthy"
        raise DatabaseError(
            f"Health check failed: {e}",
            details={"error": str(e)},
        ) from e

    return result


async def _get_existing_tables(conn: asyncpg.Connection[asyncpg.Record]) -> set[str]:
    """
    Get list of tables in the public schema.

    Args:
        conn: Database connection.

    Returns:
        Set of table names.
    """
    query = """
        SELECT tablename
        FROM pg_catalog.pg_tables
        WHERE schemaname = 'public'
    """

    rows = await conn.fetch(query)
    return {row["tablename"] for row in rows}


async def _get_table_counts(conn: asyncpg.Connection[asyncpg.Record]) -> dict[str, int]:
    """
    Get row counts for core tables.

    Args:
        conn: Database connection.

    Returns:
        Dictionary mapping table names to row counts.
    """
    counts: dict[str, int] = {}

    for table in REQUIRED_TABLES:
        try:
            count = await conn.fetchval(f"SELECT COUNT(*) FROM {table}")
            counts[table] = count or 0
        except asyncpg.PostgresError as e:
            log.warning("Failed to get count for table", table=table, error=str(e))
            counts[table] = -1

    return counts


async def verify_sakila_data() -> bool:
    """
    Verify that Sakila database has expected sample data.

    Returns:
        True if data looks valid, False otherwise.
    """
    try:
        async with get_connection() as conn:
            # Sakila should have exactly 1000 films
            film_count = await conn.fetchval("SELECT COUNT(*) FROM film")
            if film_count != 1000:
                log.warning(
                    "Unexpected film count",
                    expected=1000,
                    actual=film_count,
                )
                return False

            # Should have 200 actors
            actor_count = await conn.fetchval("SELECT COUNT(*) FROM actor")
            if actor_count != 200:
                log.warning(
                    "Unexpected actor count",
                    expected=200,
                    actual=actor_count,
                )
                return False

            # Should have rental data
            rental_count = await conn.fetchval("SELECT COUNT(*) FROM rental")
            if not rental_count or rental_count == 0:
                log.warning("No rental data found")
                return False

            log.info(
                "Sakila data verification passed",
                films=film_count,
                actors=actor_count,
                rentals=rental_count,
            )
            return True

    except Exception as e:
        log.error("Data verification failed", error=str(e))
        return False
