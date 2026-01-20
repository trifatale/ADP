"""Database connection pool management using asyncpg."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

import asyncpg
from asyncpg import Pool

from sakila.config import get_settings
from sakila.exceptions import DatabaseError
from sakila.logging_config import get_logger

log = get_logger(__name__)

# Global pool instance
_pool: Pool[asyncpg.Record] | None = None


async def init_pool() -> Pool[asyncpg.Record]:
    """
    Initialize the database connection pool.

    Returns:
        The initialized connection pool.

    Raises:
        DatabaseError: If pool initialization fails.
    """
    global _pool

    if _pool is not None:
        log.warning("Database pool already initialized")
        return _pool

    settings = get_settings()

    try:
        log.info(
            "Initializing database pool",
            min_size=settings.db_pool_min_size,
            max_size=settings.db_pool_max_size,
        )

        _pool = await asyncpg.create_pool(
            dsn=settings.database_url,
            min_size=settings.db_pool_min_size,
            max_size=settings.db_pool_max_size,
            command_timeout=settings.query_timeout_seconds,
        )

        if _pool is None:
            raise DatabaseError("Failed to create database pool")

        log.info("Database pool initialized successfully")
        return _pool

    except asyncpg.PostgresError as e:
        error_msg = f"Failed to initialize database pool: {e}"
        log.error("database_pool_init_failed", error=str(e))
        raise DatabaseError(error_msg, details={"error": str(e)}) from e
    except Exception as e:
        error_msg = f"Unexpected error initializing database pool: {e}"
        log.exception("database_pool_init_unexpected_error")
        raise DatabaseError(error_msg, details={"error": str(e)}) from e


async def close_pool() -> None:
    """
    Close the database connection pool gracefully.

    This should be called during application shutdown.
    """
    global _pool

    if _pool is None:
        log.warning("Attempted to close pool, but pool is not initialized")
        return

    try:
        log.info("Closing database pool")
        await _pool.close()
        _pool = None
        log.info("Database pool closed successfully")
    except Exception as e:
        log.exception("Error closing database pool", error=str(e))
        _pool = None


def get_pool() -> Pool[asyncpg.Record]:
    """
    Get the current database connection pool.

    Returns:
        The database connection pool.

    Raises:
        DatabaseError: If pool is not initialized.
    """
    if _pool is None:
        raise DatabaseError(
            "Database pool not initialized. Call init_pool() first.",
            details={"action": "Call init_pool() during application startup"},
        )
    return _pool


@asynccontextmanager
async def get_connection() -> AsyncIterator[asyncpg.Connection[asyncpg.Record]]:
    """
    Get a database connection from the pool.

    This is a context manager that ensures the connection is properly
    returned to the pool after use.

    Yields:
        Database connection from the pool.

    Raises:
        DatabaseError: If unable to acquire connection.

    Example:
        async with get_connection() as conn:
            results = await conn.fetch("SELECT * FROM film LIMIT 10")
    """
    pool = get_pool()

    try:
        async with pool.acquire() as connection:
            yield connection
    except asyncpg.PostgresError as e:
        error_msg = f"Database connection error: {e}"
        log.error("database_connection_error", error=str(e))
        raise DatabaseError(error_msg, details={"error": str(e)}) from e
    except Exception as e:
        error_msg = f"Unexpected error with database connection: {e}"
        log.exception("database_connection_unexpected_error")
        raise DatabaseError(error_msg, details={"error": str(e)}) from e


async def get_pool_stats() -> dict[str, int]:
    """
    Get current statistics about the connection pool.

    Returns:
        Dictionary with pool statistics:
        - size: Current number of connections
        - free: Number of available connections
        - min_size: Minimum pool size
        - max_size: Maximum pool size

    Raises:
        DatabaseError: If pool is not initialized.
    """
    pool = get_pool()

    return {
        "size": pool.get_size(),
        "free": pool.get_idle_size(),
        "min_size": pool.get_min_size(),
        "max_size": pool.get_max_size(),
    }
