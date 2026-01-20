"""Pytest configuration and shared fixtures."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Iterator
from typing import Any

import pytest
import pytest_asyncio
from asyncpg import Connection, Pool, Record

from sakila.config import Settings, get_settings, reset_settings
from sakila.database.pool import close_pool, init_pool
from sakila.logging_config import configure_logging


def pytest_configure(config: Any) -> None:
    """Configure pytest before test collection."""
    # Configure logging for tests
    configure_logging(log_level="WARNING", json_logs=False)


@pytest.fixture(scope="session")
def event_loop() -> Iterator[asyncio.AbstractEventLoop]:
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def settings() -> Settings:
    """
    Provide test settings.

    For integration tests, ensure DATABASE_URL and OPENAI_API_KEY are set.
    """
    # Reset any cached settings
    reset_settings()

    # Check if running integration tests
    if os.getenv("RUN_INTEGRATION_TESTS", "false").lower() == "true":
        return get_settings()

    # For unit tests, create mock settings
    return Settings(  # type: ignore[call-arg]
        database_url="postgresql://sakila:sakila@localhost:5432/sakila_test",
        openai_api_key="sk-test-key-for-unit-tests",  # type: ignore[arg-type]
        log_level="WARNING",
        max_query_results=100,
        query_timeout_seconds=30,
    )


@pytest.fixture(scope="session")
def mock_settings() -> Settings:
    """
    Provide mock settings for unit tests.

    This fixture always returns mock settings, regardless of environment.
    """
    return Settings(  # type: ignore[call-arg]
        database_url="postgresql://test:test@localhost:5432/test",
        openai_api_key="sk-test-mock-key",  # type: ignore[arg-type]
        log_level="ERROR",
        max_query_results=50,
        query_timeout_seconds=10,
    )


@pytest_asyncio.fixture(scope="session")
async def db_pool(settings: Settings) -> AsyncIterator[Pool[Record]]:
    """
    Provide a database connection pool for the test session.

    This is a session-scoped fixture, so the pool is created once
    and reused across all tests.

    Only available for integration tests.
    """
    # Skip if not running integration tests
    if not os.getenv("RUN_INTEGRATION_TESTS", "false").lower() == "true":
        pytest.skip("Integration tests not enabled")

    pool = await init_pool()
    yield pool
    await close_pool()


@pytest_asyncio.fixture
async def db_connection(db_pool: Pool[Record]) -> AsyncIterator[Connection[Record]]:
    """
    Provide a database connection with automatic rollback.

    Each test gets a fresh connection with a transaction that is
    rolled back after the test completes, ensuring test isolation.

    Only available for integration tests.
    """
    async with db_pool.acquire() as connection:
        # Start a transaction
        transaction = connection.transaction()
        await transaction.start()

        try:
            yield connection
        finally:
            # Rollback the transaction to undo any changes
            await transaction.rollback()


# Marker registration is done in pyproject.toml, but we can add
# convenience functions here

def requires_integration() -> pytest.MarkDecorator:
    """Mark test as requiring integration environment."""
    return pytest.mark.integration


def requires_unit() -> pytest.MarkDecorator:
    """Mark test as unit test."""
    return pytest.mark.unit
