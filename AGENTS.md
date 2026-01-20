# AGENTS.md

Guidelines for AI agents working in this repository (Sakila Database Chatbot).

## Project Overview

Multi-agent chatbot using OpenAI to query the Sakila DVD rental PostgreSQL database via natural language. Built with Python 3.10+, FastAPI, asyncpg, and structlog.

## Build, Lint, and Test Commands

```bash
# Install dependencies (use editable install for development)
pip install -e ".[dev]"

# Start database (required for integration tests)
docker-compose up -d db

# Run linting
ruff check .
ruff check --fix .          # Auto-fix issues

# Run formatting
ruff format .
ruff format --check .       # Check only, don't modify

# Run type checking
mypy src/

# Run all tests
pytest

# Run a single test file
pytest tests/test_tools.py

# Run a single test function
pytest tests/test_tools.py::test_get_daily_revenue

# Run tests by marker
pytest -m unit              # Unit tests only
pytest -m integration       # Integration tests only

# Run tests with coverage
pytest --cov=sakila --cov-report=term-missing

# Pre-commit hooks (run all checks)
pre-commit run --all-files

# CLI entry points
sakila-db health            # Database health check
sakila-db query "SELECT 1"  # Run SQL query
sakila-chat                 # Start chat CLI
```

## Project Structure

```
src/sakila/
├── agents/          # LLM agents (orchestrator, sales, inventory, analytics)
├── cli/             # CLI commands (db_runner, chat)
├── database/        # Database pool and connection management
├── tools/           # SQL tool functions called by agents
└── utils/           # Formatting, validation, logging utilities
tests/               # pytest tests (mirrors src/ structure)
```

## Code Style Guidelines

### Python Version & Formatting
- Python 3.10+ required (use modern syntax: `match`, `|` for unions)
- Line length: 100 characters max
- Formatter: ruff format (runs automatically via pre-commit)
- Linter: ruff with rules: E, F, I, N, UP, B, A, C4, SIM, ARG, PT

### Imports
```python
# Order: stdlib, third-party, local (ruff auto-sorts)
from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

import asyncpg
from pydantic import BaseModel

from sakila.config import settings
from sakila.utils.formatting import format_currency

if TYPE_CHECKING:
    from sakila.agents.base import AgentResponse
```

### Type Annotations
- **Strict mode enabled** (mypy strict=true)
- All public functions must have return type annotations
- Use `from __future__ import annotations` for forward references
- Prefer `list[str]` over `List[str]`, `str | None` over `Optional[str]`
- Use `TypeAlias` for complex types, `TypedDict` for dict shapes

```python
from typing import TypeAlias

ToolResult: TypeAlias = dict[str, str | int | list[dict[str, str]]]

async def get_revenue(date: str) -> ToolResult:
    ...
```

### Naming Conventions
- **Functions/variables**: `snake_case` (get_daily_revenue, customer_id)
- **Classes**: `PascalCase` (SalesAgent, DatabasePool)
- **Constants**: `SCREAMING_SNAKE_CASE` (MAX_RETRIES, DEFAULT_TIMEOUT)
- **Private**: prefix with underscore (_internal_method)
- **Booleans**: prefix with is_, has_, can_ (is_valid, has_results)

### Async Patterns
```python
# Always use async/await for database and LLM calls
async def fetch_data() -> list[dict]:
    async with pool.acquire() as conn:
        return await conn.fetch(query)

# Use asyncio.gather for parallel operations
results = await asyncio.gather(
    get_revenue(date),
    get_rentals(date),
    return_exceptions=True,
)
```

### Error Handling
```python
from sakila.exceptions import DatabaseError, QueryValidationError

# Use custom exceptions from sakila.exceptions
async def execute_query(sql: str) -> list[dict]:
    if not sql.strip().upper().startswith("SELECT"):
        raise QueryValidationError("Only SELECT queries allowed")
    
    try:
        return await pool.fetch(sql)
    except asyncpg.PostgresError as e:
        raise DatabaseError(f"Query failed: {e}") from e
```

### Logging (structlog)
```python
import structlog

log = structlog.get_logger()

async def process_query(query: str, session_id: str) -> str:
    log.info("processing_query", query=query, session_id=session_id)
    try:
        result = await execute(query)
        log.info("query_success", row_count=len(result))
        return result
    except Exception:
        log.exception("query_failed")
        raise
```

### Testing
```python
import pytest

# Mark tests appropriately
@pytest.mark.unit
def test_format_currency():
    assert format_currency(10.5) == "$10.50"

@pytest.mark.integration
async def test_database_query(db_connection):
    result = await db_connection.fetch("SELECT 1")
    assert result[0][0] == 1

# Use fixtures from conftest.py: db_pool, db_connection, mock_llm_client
```

### Pydantic Models
```python
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str | None = None

class Settings(BaseSettings):
    database_url: str
    openai_api_key: str
    log_level: str = "INFO"
    
    model_config = {"env_file": ".env"}
```

## Database

- PostgreSQL 15 with Sakila sample database
- Connection: asyncpg with connection pooling
- All queries must be SELECT only (validated before execution)
- Use parameterized queries ($1, $2) to prevent SQL injection

## Environment Variables

Copy `.env.example` to `.env` and configure:
- `DATABASE_URL` - PostgreSQL connection string
- `OPENAI_API_KEY` - OpenAI API key (or AZURE_OPENAI_* for Azure)
- `LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)

## Git Workflow

- Commit messages: imperative mood ("Add feature" not "Added feature")
- Run `pre-commit run --all-files` before committing
- Never commit `.env` or any secrets

## Documentation

Use Context7 MCP for library/API documentation and code generation when available.

## Code Analysis (llm-tldr)

This project uses [llm-tldr](https://github.com/parcadei/llm-tldr) for semantic code search and analysis. It provides 95% token savings when preparing context for LLMs.

### Installation & Indexing

```bash
# Install llm-tldr (already included as project dependency)
pip install llm-tldr

# Index the project (required before first use)
tldr warm .

# Re-index after adding/changing files
tldr warm .
```

### Essential Commands

```bash
# Explore code structure
tldr tree src/                      # File tree
tldr structure src/ --lang python   # Functions, classes, methods

# Natural language search (searches by behavior, not just text)
tldr semantic "database connection pooling" .

# Get LLM-ready summary for a function
tldr context function_name --project .

# Find all callers of a function (reverse call graph)
tldr impact function_name .

# Program slicing for debugging
tldr slice src/file.py function_name 42
```

### Daemon Mode

The daemon keeps indexes in memory for 100ms queries:

```bash
# Start daemon (automatic when using commands)
tldr daemon start

# Check status
tldr daemon status

# Stop daemon
tldr daemon stop

# Notify daemon of file changes (for git hooks/editors)
tldr daemon notify src/file.py --project .
```

### Keeping Index Fresh

Auto-rebuilds trigger after 20 file changes. For immediate updates:

```bash
# Full re-index
tldr warm .

# Notify of specific changes
tldr daemon notify src/auth.py --project .
```

### MCP Integration (Claude Desktop/Code)

Add to `~/.config/claude/claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "tldr": {
      "command": "tldr-mcp",
      "args": ["--project", "/path/to/project"]
    }
  }
}
```
