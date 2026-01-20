# Sakila Database Chatbot - Sprint & Task Plan

## Overview

This document breaks down the Sakila Database Chatbot project into atomic, testable tasks organized into demoable sprints. Each task represents a single committable unit of work with clear validation criteria.

**Project Summary:** Multi-agent chatbot using Microsoft Agent Framework to query Sakila DVD rental database via natural language.

**Sprint Philosophy:**
- Each sprint ends with a demoable, runnable piece of software
- Each task is atomic (single commit, single responsibility)
- Every task has explicit validation criteria (tests or manual verification)
- Sprints build incrementally on previous work

---

## Sprint Summary

| Sprint | Goal | Demo Outcome |
|--------|------|--------------|
| 1 | Foundation & Dev Environment | `docker-compose up` → query DB with logging |
| 2 | Database Tools Layer | Programmatically call all tools with formatted results |
| 3 | Single Agent MVP | CLI chatbot answering natural language queries |
| 4 | Multi-Agent Orchestration | Automatic routing to specialized agents |
| 5 | Conversation Memory & Context | Follow-up questions work without repeating context |
| 6 | Error Handling & Resilience | Graceful error handling with fallback modes |
| 7 | FastAPI Backend | REST API endpoints accessible via curl/Postman |
| 8 | WebSocket & Streaming | Real-time streaming responses |
| 9 | Streamlit Web UI | Full web interface for chat |
| 10 | Production Hardening | Production-ready with Docker, metrics, security |

---

## Sprint 1: Foundation & Dev Environment

**Goal:** Reproducible development environment with working database connection and observability

**Demo:** Run `docker-compose up` and execute queries via CLI with full logging

---

### Ticket 1.1: Initialize Python Project Structure

**Description:** Create the base Python project with proper package structure and dependency management.

**Acceptance Criteria:**
- [ ] `pyproject.toml` with project metadata, dependencies, and tool configs (ruff, mypy, pytest)
- [ ] Directory structure: `src/sakila/`, `tests/`, `scripts/`, `ui/`
- [ ] `__init__.py` files for all packages
- [ ] `.env.example` with all required environment variables documented
- [ ] `.gitignore` for Python projects, IDE files, and secrets
- [ ] `README.md` with quickstart instructions

**Validation:**
```bash
pip install -e ".[dev]"  # Succeeds
python -c "import sakila"  # Succeeds
```

**Tests:**
- Smoke test: Package imports without error

---

### Ticket 1.2: Pre-commit Hooks Configuration

**Description:** Set up pre-commit hooks for code quality enforcement.

**Acceptance Criteria:**
- [ ] `.pre-commit-config.yaml` with hooks for:
  - ruff (linting)
  - ruff format (formatting)
  - mypy (type checking)
  - trailing whitespace, EOF fixes
- [ ] Hooks run on commit

**Validation:**
```bash
pre-commit install
pre-commit run --all-files  # Passes
```

---

### Ticket 1.3: Docker Compose Development Environment

**Description:** Create containerized development environment with PostgreSQL and Sakila database.

**Acceptance Criteria:**
- [ ] `docker-compose.yml` with services:
  - `db`: PostgreSQL 15.4 with Sakila data pre-loaded
  - `app`: Python application with hot reload (mount source)
- [ ] `scripts/init-sakila.sql` or download script for Sakila schema
- [ ] Health checks configured for database
- [ ] Volume for database persistence
- [ ] Network isolation between services

**Validation:**
```bash
docker-compose up -d
docker-compose ps  # All services healthy
docker-compose exec db psql -U sakila -c "SELECT COUNT(*) FROM film"  # Returns 1000
```

---

### Ticket 1.4: Configuration Management Module

**Description:** Implement configuration loading from environment variables with validation.

**Acceptance Criteria:**
- [ ] `src/sakila/config.py` with Pydantic Settings v2
- [ ] Configuration fields:
  - `DATABASE_URL` (required)
  - `OPENAI_API_KEY` or `AZURE_OPENAI_*` (required)
  - `LOG_LEVEL` (default: INFO)
  - `MAX_QUERY_RESULTS` (default: 100)
  - `QUERY_TIMEOUT_SECONDS` (default: 30)
- [ ] `.env` file loading via `python-dotenv`
- [ ] Clear validation error messages for missing/invalid config
- [ ] Secrets are not logged or exposed

**Tests:**
- Unit: Config loads from environment variables
- Unit: Config validation fails with missing required fields
- Unit: Config validation fails with invalid values (e.g., negative timeout)
- Unit: Default values applied correctly
- Unit: Secrets masked in repr/str

---

### Ticket 1.5: Structured Logging Setup

**Description:** Implement structured JSON logging for observability from day one.

**Acceptance Criteria:**
- [ ] `src/sakila/logging.py` with structlog configuration
- [ ] JSON format for production, colored console for development
- [ ] Request ID injection pattern for tracing
- [ ] Context binding (session_id, user_id when available)
- [ ] Log levels configurable from settings
- [ ] Sensitive data (passwords, keys) never logged

**Tests:**
- Unit: Logs are valid JSON
- Unit: Context fields included in log entries
- Unit: Sensitive patterns are masked

---

### Ticket 1.6: Async Database Connection Pool

**Description:** Implement async PostgreSQL connection pool using `asyncpg`.

**Acceptance Criteria:**
- [ ] `src/sakila/database/pool.py` with `DatabasePool` class
- [ ] `async def init_pool()` for application startup
- [ ] `async def close_pool()` for graceful shutdown
- [ ] `async def get_connection()` context manager
- [ ] Connection pool configuration (min/max connections)
- [ ] Connection timeout handling
- [ ] Pool metrics exposed (active connections, waiting)

**Tests:**
- Integration: Successfully connects to Sakila database
- Integration: Connection pool reuses connections
- Integration: Handles connection failures gracefully (clear error)
- Integration: Pool handles 50 concurrent connection requests
- Unit: Invalid credentials raises clear error

---

### Ticket 1.7: Database Health Check Utility

**Description:** Create health check function that validates database connectivity and schema.

**Acceptance Criteria:**
- [ ] `async def check_database_health()` in database module
- [ ] Verify connection succeeds
- [ ] Verify Sakila core tables exist (film, actor, rental, payment, customer, inventory, store, staff)
- [ ] Return structured health status with:
  - Connection status
  - Latency (ms)
  - Schema validation result
  - Table counts

**Tests:**
- Integration: Health check passes on healthy database
- Integration: Health check fails with invalid connection (clear error message)
- Integration: Health check reports missing tables when schema incomplete

---

### Ticket 1.8: Result Formatting Utilities

**Description:** Create utilities to format database query results for human readability.

**Acceptance Criteria:**
- [ ] `src/sakila/utils/formatting.py`
- [ ] `format_as_table(rows, headers)` - aligned column output
- [ ] `format_as_summary(row)` - key-value pairs for single row
- [ ] `format_currency(amount)` - monetary values with $ and 2 decimals
- [ ] `format_date(date)` - human-readable dates
- [ ] `truncate_results(rows, limit)` - with "... and X more rows" message
- [ ] Handle None/null values gracefully
- [ ] Handle empty result sets

**Tests:**
- Unit: Table formatting produces aligned columns (varying widths)
- Unit: Currency formatting handles: 0, negative, large numbers
- Unit: Truncation adds correct count message
- Unit: Empty results return meaningful message
- Unit: None values displayed as "N/A" or similar

---

### Ticket 1.9: CLI Database Query Runner

**Description:** Create simple CLI tool to test database connectivity and run queries.

**Acceptance Criteria:**
- [ ] `src/sakila/cli/db_runner.py`
- [ ] Commands:
  - `health` - run health check
  - `query <SQL>` - execute single query
  - `interactive` - REPL mode for multiple queries
- [ ] Output format options: `--format table|json|csv`
- [ ] Handle errors gracefully with user-friendly messages
- [ ] Entry point: `python -m sakila.cli.db_runner`

**Validation:**
```bash
python -m sakila.cli.db_runner health  # Shows healthy status
python -m sakila.cli.db_runner query "SELECT COUNT(*) FROM film"  # Shows 1000
python -m sakila.cli.db_runner query "SELECT title FROM film LIMIT 5" --format json  # JSON output
```

---

### Ticket 1.10: pytest Infrastructure Setup

**Description:** Set up testing infrastructure with fixtures for database access.

**Acceptance Criteria:**
- [ ] `tests/conftest.py` with shared fixtures:
  - `db_pool` - async database pool (session scoped)
  - `db_connection` - individual connection (function scoped with rollback)
  - `settings` - test configuration
  - `mock_settings` - in-memory settings for unit tests
- [ ] pytest-asyncio configured for async tests
- [ ] Test markers: `@pytest.mark.unit`, `@pytest.mark.integration`
- [ ] Coverage configured with 80% threshold
- [ ] `pytest.ini` or `pyproject.toml` pytest config

**Validation:**
```bash
pytest tests/ -m unit -v  # Unit tests pass
pytest tests/ -m integration -v  # Integration tests pass
pytest tests/ --cov=sakila --cov-fail-under=80  # Coverage meets threshold
```

---

### Ticket 1.11: CI Pipeline (GitHub Actions)

**Description:** Set up continuous integration pipeline for automated testing.

**Acceptance Criteria:**
- [ ] `.github/workflows/ci.yml` with jobs:
  - `lint` - ruff check
  - `typecheck` - mypy
  - `test` - pytest with coverage
- [ ] Runs on: push to main, pull requests
- [ ] Uses Docker Compose to spin up test database
- [ ] Coverage report uploaded as artifact
- [ ] Status checks required for PR merge

**Validation:**
- Push to branch triggers CI
- All jobs pass on clean code
- PR shows check status

---

### Ticket 1.12: Error Type Hierarchy

**Description:** Define custom exception classes for the application.

**Acceptance Criteria:**
- [ ] `src/sakila/exceptions.py` with hierarchy:
  - `SakilaError` (base)
  - `ConfigurationError` - invalid config
  - `DatabaseError` - DB connection/query issues
  - `QueryValidationError` - invalid SQL
  - `LLMError` - LLM API issues
  - `AgentError` - agent processing issues
  - `SessionError` - session management issues
  - `RateLimitError` - rate limit exceeded
- [ ] Each exception includes:
  - Error code (string constant)
  - User-friendly message
  - Technical details (optional)
- [ ] `__str__` returns user message, not technical details

**Tests:**
- Unit: Exceptions serialize correctly to dict/JSON
- Unit: Error codes are unique
- Unit: User message doesn't expose internals

---

## Sprint 2: Database Tools Layer

**Goal:** Complete suite of database tool functions for all query types

**Demo:** Programmatically call any tool function and receive validated, formatted results

---

### Ticket 2.1: SQL Query Validation Module

**Description:** Implement query validation to ensure only safe SELECT queries execute.

**Acceptance Criteria:**
- [ ] `src/sakila/utils/validation.py`
- [ ] `validate_query(sql) -> ValidationResult`:
  - Reject non-SELECT statements (INSERT, UPDATE, DELETE, DROP, etc.)
  - Reject queries with SQL comments containing dangerous keywords
  - Reject queries with multiple statements (semicolon-separated)
  - Reject queries exceeding max length (configurable)
  - Return structured result with is_valid, error_message

**Tests:**
- Unit: Valid SELECT queries pass
- Unit: INSERT/UPDATE/DELETE/TRUNCATE/DROP rejected
- Unit: `SELECT * FROM users; DROP TABLE users;` rejected
- Unit: Query with `--` comment containing DROP rejected
- Unit: Overly long queries rejected
- Unit: Case insensitivity handled (select, SELECT, Select)

---

### Ticket 2.2: Base execute_sql Tool Function

**Description:** Implement the core SQL execution tool with parameterized queries.

**Acceptance Criteria:**
- [ ] `src/sakila/tools/common.py`
- [ ] `async def execute_sql(query, params=None) -> ToolResult`:
  - Validate query using validation module
  - Execute with configurable timeout
  - Use prepared statements for params ($1, $2)
  - Format results using formatting utilities
  - Wrap database errors in user-friendly messages
  - Return `ToolResult` with data, row_count, execution_time_ms

**Tests:**
- Integration: Simple SELECT returns formatted results
- Integration: Parameterized query with $1, $2 works correctly
- Integration: Invalid SQL returns clear error message (not stack trace)
- Integration: Query timeout is enforced
- Unit: Non-SELECT query rejected before execution

---

### Ticket 2.3: Sales Tools Module

**Description:** Implement all sales/revenue-related tool functions.

**Acceptance Criteria:**
- [ ] `src/sakila/tools/sales.py` with functions:

**`get_daily_revenue(date: str) -> ToolResult`**
- Validate date format (YYYY-MM-DD)
- Query payment table for specified date
- Return: transaction_count, total_revenue, avg_transaction

**`get_revenue_by_film(start_date, end_date, limit=10) -> ToolResult`**
- Validate date formats and range (start <= end)
- Join payment → rental → inventory → film
- Return: list of (title, rating, rental_count, revenue) ordered by revenue DESC

**`get_revenue_by_store(store_id, start_date, end_date) -> ToolResult`**
- Validate store_id (1 or 2)
- Filter by store through inventory
- Return: revenue, rental_count, avg_transaction

**`get_top_customers(limit=10, metric='spending') -> ToolResult`**
- Support metrics: 'spending', 'rentals'
- Join customer → payment/rental
- Return: list of (name, email, store_id, metric_value)

**`get_payment_transactions(customer_id=None, start_date=None, end_date=None, limit=50) -> ToolResult`**
- Filter by any combination of parameters
- Return: list of (payment_id, customer_name, amount, payment_date)

**Tests:**
- Integration: Each function returns correct data for known scenarios
- Integration: Date filtering works correctly
- Integration: Empty results handled gracefully
- Unit: Invalid parameters raise ValidationError with clear message

---

### Ticket 2.4: Inventory Tools Module

**Description:** Implement all inventory/stock-related tool functions.

**Acceptance Criteria:**
- [ ] `src/sakila/tools/inventory.py` with functions:

**`check_film_availability(film_title, store_id=None) -> ToolResult`**
- Search by title (ILIKE for partial match)
- Use `inventory_in_stock()` PostgreSQL function
- Return: list of (title, store_id, total_copies, available_copies)

**`get_inventory_status(store_id=None) -> ToolResult`**
- Total inventory count per store
- Currently rented count
- Available count
- Breakdown by category

**`get_low_stock_items(threshold=3, store_id=None) -> ToolResult`**
- Find films with copies below threshold
- Include rental demand (rental count)
- Order by: high demand + low stock first

**`get_overdue_rentals() -> ToolResult`**
- Find rentals where return_date IS NULL and past due
- Calculate days overdue based on rental_duration
- Include: customer name, email, phone, film title
- Order by days overdue DESC

**`search_films(title=None, category=None, rating=None, actor=None, max_length=None) -> ToolResult`**
- Support any combination of filters
- ILIKE for text searches
- Return: film details with category and top 3 actors

**Tests:**
- Integration: Each function returns correct data
- Integration: Partial title match works
- Integration: Multiple filters combine with AND
- Integration: Empty results return helpful message
- Unit: Invalid parameters raise ValidationError

---

### Ticket 2.5: Analytics Tools Module

**Description:** Implement analytics and reporting tool functions.

**Acceptance Criteria:**
- [ ] `src/sakila/tools/analytics.py` with functions:

**`get_actor_income_ranking(limit=10) -> ToolResult`**
- Join: actor → film_actor → film → inventory → rental → payment
- Return: actor_name, film_count, total_rentals, total_revenue
- Order by revenue DESC

**`get_category_performance() -> ToolResult`**
- All categories with metrics
- Return: category_name, film_count, total_rentals, total_revenue, avg_revenue_per_film

**`get_store_performance() -> ToolResult`**
- Both stores with comprehensive metrics
- Return: store_id, location, manager, customer_count, inventory_count, rental_count, revenue, revenue_per_item

**`get_trend_analysis(metric, period, intervals=6) -> ToolResult`**
- Metrics: 'revenue', 'rentals', 'customers'
- Periods: 'day', 'week', 'month'
- Return: time series with period_start, metric_value, change_from_previous

**`get_staff_performance() -> ToolResult`**
- All staff with metrics
- Return: staff_name, store_id, transaction_count, total_revenue, avg_transaction

**`get_customer_insights(customer_id) -> ToolResult`**
- Single customer deep dive
- Return: total_rentals, total_spending, preferred_categories (top 3), rental_frequency, last_rental_date

**Tests:**
- Integration: Each function returns accurate data
- Integration: Trend analysis produces correct time series
- Integration: Edge cases (new customer with no rentals) handled
- Unit: Invalid metric/period raises ValidationError

---

### Ticket 2.6: Tools Integration Test Suite

**Description:** Comprehensive integration tests for all tool functions.

**Acceptance Criteria:**
- [ ] `tests/test_tools_integration.py`
- [ ] Every tool function has at least one integration test
- [ ] Tests verify:
  - Correct data types returned
  - Results are JSON-serializable
  - Error handling works (invalid params)
  - Empty results handled gracefully
  - Edge cases covered (boundary dates, special characters in search)
- [ ] Test with realistic Sakila data scenarios

**Tests:**
- All tools return `ToolResult` with expected structure
- All tools handle invalid input gracefully
- Performance: Each tool completes in < 2 seconds

---

## Sprint 3: Single Agent MVP

**Goal:** Create a working chatbot with one agent that answers natural language queries

**Demo:** CLI chatbot where users type questions and receive accurate, database-backed answers

---

### Ticket 3.1: LLM Client Configuration

**Description:** Set up OpenAI/Azure OpenAI client with proper configuration.

**Acceptance Criteria:**
- [ ] `src/sakila/llm/client.py`
- [ ] `get_llm_client()` factory function supporting:
  - OpenAI API (OPENAI_API_KEY)
  - Azure OpenAI (AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_DEPLOYMENT)
- [ ] Client configuration from settings
- [ ] Connection testing utility: `async def test_llm_connection()`
- [ ] Timeout configuration
- [ ] Token usage tracking per request

**Tests:**
- Integration: Client connects to LLM API (with real key)
- Unit: Correct client type instantiated based on config
- Unit: Missing API key raises ConfigurationError with helpful message
- Unit: Token usage is returned with response

---

### Ticket 3.2: LLM Response Caching Layer

**Description:** Implement caching for LLM responses to reduce costs and latency.

**Acceptance Criteria:**
- [ ] `src/sakila/llm/cache.py`
- [ ] Cache key based on: prompt hash, model, temperature
- [ ] In-memory cache with TTL (configurable, default 1 hour)
- [ ] Cache hit/miss metrics
- [ ] Option to bypass cache per request
- [ ] Cache size limit with LRU eviction

**Tests:**
- Unit: Identical prompts return cached response
- Unit: Different prompts get fresh response
- Unit: TTL expiration works
- Unit: LRU eviction when cache full

---

### Ticket 3.3: Token Usage Tracking & Budgets

**Description:** Track token usage and enforce budgets to prevent cost overruns.

**Acceptance Criteria:**
- [ ] `src/sakila/llm/tokens.py`
- [ ] Track: prompt_tokens, completion_tokens, total_tokens per request
- [ ] Track: daily/hourly token usage
- [ ] Configurable budget limits (per request, per hour, per day)
- [ ] Reject requests that would exceed budget with helpful message
- [ ] Log token usage with structured logging

**Tests:**
- Unit: Token counting accurate
- Unit: Budget enforcement works (request rejected when exceeded)
- Unit: Token usage logged correctly

---

### Ticket 3.4: Tool Registration Framework

**Description:** Create infrastructure to register tools with the agent framework.

**Acceptance Criteria:**
- [ ] `src/sakila/tools/__init__.py` with registry
- [ ] `ToolRegistry` class:
  - `register(tool_func)` decorator
  - `get_all_tools() -> list[ToolDefinition]`
  - `get_tools_by_category(category) -> list[ToolDefinition]`
  - `get_tool(name) -> ToolDefinition`
- [ ] Each tool has: name, description, parameters schema, category
- [ ] Tool definitions compatible with OpenAI function calling format

**Tests:**
- Unit: All tools registered successfully
- Unit: Tools have required metadata (name, description, params)
- Unit: Category filtering works
- Unit: Tool schema matches OpenAI function calling format

---

### Ticket 3.5: Agent System Prompt Engineering

**Description:** Create optimized system prompt for accurate SQL generation.

**Acceptance Criteria:**
- [ ] `src/sakila/agents/prompts.py`
- [ ] `SAKILA_SYSTEM_PROMPT` with:
  - Sakila database schema summary (tables, key columns, relationships)
  - Common query patterns with examples
  - Response formatting guidelines (how to present data)
  - Clarification request guidelines (when to ask for more info)
  - Out-of-scope handling (how to decline non-database questions)
- [ ] Prompt fits within token limits (~2000 tokens)
- [ ] Few-shot examples for complex queries

**Tests:**
- Unit: Prompt under token limit
- Manual: Review prompt for clarity and completeness
- Integration: Agent uses schema knowledge correctly in responses

---

### Ticket 3.6: Base Agent Implementation - Core

**Description:** Create the foundational chatbot agent class.

**Acceptance Criteria:**
- [ ] `src/sakila/agents/chatbot.py`
- [ ] `SakilaChatbot` class:
  - Initialize with LLM client, tools, system prompt
  - `async def chat(message: str) -> AgentResponse`
  - Tool execution loop (call tools until answer ready)
  - Response formatting
- [ ] `AgentResponse` dataclass: response_text, tools_used, token_usage, latency_ms

**Tests:**
- Integration: Agent responds to greeting appropriately
- Integration: Agent uses tool for data query
- Integration: Agent handles multi-turn tool usage

---

### Ticket 3.7: Base Agent Implementation - Response Parsing

**Description:** Implement robust parsing and validation of LLM responses.

**Acceptance Criteria:**
- [ ] Parse tool calls from LLM response
- [ ] Handle malformed responses gracefully (retry with reformatted prompt)
- [ ] Validate tool parameters before execution
- [ ] Format tool results for LLM context
- [ ] Detect and handle infinite loops (max iterations)

**Tests:**
- Unit: Valid tool call parsed correctly
- Unit: Malformed response triggers retry
- Unit: Invalid tool parameters caught before execution
- Unit: Max iterations prevents infinite loop

---

### Ticket 3.8: Prompt Injection Prevention

**Description:** Implement safeguards against prompt injection attacks.

**Acceptance Criteria:**
- [ ] `src/sakila/utils/security.py`
- [ ] `sanitize_user_input(message) -> str`:
  - Detect common injection patterns
  - Escape or reject malicious content
  - Log suspicious inputs
- [ ] Test suite of known prompt injection attacks
- [ ] Integration with agent to sanitize all user input

**Tests:**
- Unit: Known injection patterns detected
- Unit: Legitimate queries not affected
- Integration: Agent rejects injection attempts gracefully

---

### Ticket 3.9: Interactive CLI Chat Interface

**Description:** Create user-friendly CLI for chatting with the agent.

**Acceptance Criteria:**
- [ ] `src/sakila/cli/chat.py`
- [ ] Interactive loop with:
  - Input prompt with readline support
  - Loading indicator during processing
  - Formatted response output (markdown rendering)
  - Token usage display (optional, via flag)
- [ ] Commands: `/quit`, `/help`, `/clear`, `/debug`
- [ ] Handle Ctrl+C gracefully (ask to quit or cancel current)
- [ ] Entry point: `python -m sakila.cli.chat`

**Validation:**
```bash
python -m sakila.cli.chat
> How much did we earn yesterday?
# Shows formatted revenue response
> /quit
# Clean exit
```

---

### Ticket 3.10: LLM Mock for Deterministic Tests

**Description:** Create LLM mock for testing agent behavior deterministically.

**Acceptance Criteria:**
- [ ] `tests/mocks/llm.py`
- [ ] `MockLLMClient` that:
  - Returns predefined responses for specific prompts
  - Supports regex matching for prompt patterns
  - Tracks calls for assertions
  - Simulates token usage
- [ ] Fixtures: `mock_llm_client`, `mock_llm_responses`

**Tests:**
- Unit: Mock returns expected responses
- Unit: Call tracking works
- Integration: Agent tests use mock for deterministic behavior

---

### Ticket 3.11: End-to-End MVP Tests

**Description:** Comprehensive tests validating the single-agent chatbot.

**Acceptance Criteria:**
- [ ] `tests/test_chatbot_e2e.py`
- [ ] Test queries from each use case category:
  - Revenue: "How much did we earn yesterday?" → valid revenue response
  - Films: "What are the top 5 rented movies?" → ordered film list
  - Availability: "Is 'Academy Dinosaur' available?" → stock info
  - Actors: "Which actor brings the highest income?" → actor ranking
  - Unknown: "What's the weather like?" → polite decline
- [ ] Validate:
  - Response contains expected data elements
  - Response is well-formatted
  - Token usage is reasonable
  - Latency within SLA (p95 < 5s)

**Tests:**
- E2E: Revenue query returns valid amount
- E2E: Top films query returns ordered list with correct count
- E2E: Availability query returns stock info
- E2E: Out-of-scope question gets polite decline
- E2E: Ambiguous question triggers clarification

---

## Sprint 4: Multi-Agent Orchestration

**Goal:** Implement orchestrator that routes queries to specialized agents

**Demo:** Different questions automatically route to appropriate specialist agents

---

### Ticket 4.1: Agent Interface Definition

**Description:** Define common interface for all specialized agents.

**Acceptance Criteria:**
- [ ] `src/sakila/agents/base.py`
- [ ] `BaseAgent` abstract class:
  - `name: str`
  - `description: str`
  - `async def process(message, context) -> AgentResponse`
  - `get_capabilities() -> list[str]`
  - `get_tools() -> list[ToolDefinition]`
- [ ] `AgentResponse` includes: response_text, agent_name, tools_used, confidence

**Tests:**
- Unit: Cannot instantiate abstract class
- Unit: Concrete implementation required methods

---

### Ticket 4.2: Sales Agent Implementation

**Description:** Create specialized agent for revenue and financial queries.

**Acceptance Criteria:**
- [ ] `src/sakila/agents/sales.py`
- [ ] `SalesAgent(BaseAgent)`:
  - Tools: sales_tools only
  - System prompt focused on financial analysis terminology
  - Capabilities: revenue, payments, transactions, financial trends

**Tests:**
- Integration: Handles "How much revenue this month?" correctly
- Integration: Uses appropriate sales tools (not inventory tools)
- Unit: Capabilities list accurate

---

### Ticket 4.3: Inventory Agent Implementation

**Description:** Create specialized agent for stock and availability queries.

**Acceptance Criteria:**
- [ ] `src/sakila/agents/inventory.py`
- [ ] `InventoryAgent(BaseAgent)`:
  - Tools: inventory_tools only
  - System prompt focused on stock management
  - Capabilities: stock, availability, catalog, rentals

**Tests:**
- Integration: Handles "Is Inception available?" correctly
- Integration: Uses appropriate inventory tools
- Unit: Capabilities list accurate

---

### Ticket 4.4: Analytics Agent Implementation

**Description:** Create specialized agent for trends and analysis queries.

**Acceptance Criteria:**
- [ ] `src/sakila/agents/analytics.py`
- [ ] `AnalyticsAgent(BaseAgent)`:
  - Tools: analytics_tools only
  - System prompt focused on insights and recommendations
  - Capabilities: trends, comparisons, recommendations, performance

**Tests:**
- Integration: Handles "What are the revenue trends?" correctly
- Integration: Uses appropriate analytics tools
- Unit: Capabilities list accurate

---

### Ticket 4.5: Intent Classification System

**Description:** Implement query intent classification for routing.

**Acceptance Criteria:**
- [ ] `src/sakila/agents/intent.py`
- [ ] `QueryIntent` enum: SALES, INVENTORY, ANALYTICS, GENERAL, CLARIFICATION_NEEDED
- [ ] `async def classify_intent(query) -> IntentResult`:
  - Use LLM for classification (with caching)
  - Return: intent, confidence_score (0-1), reasoning
- [ ] Fallback to GENERAL for low confidence (< 0.7)
- [ ] Use cheaper/faster model for classification if available

**Tests:**
- Unit: Revenue question → SALES with high confidence
- Unit: Availability question → INVENTORY with high confidence
- Unit: Trend question → ANALYTICS with high confidence
- Unit: Ambiguous question → low confidence, CLARIFICATION_NEEDED
- Unit: Classification cached for identical queries

---

### Ticket 4.6: Orchestrator Agent - Basic Routing

**Description:** Create orchestrator that routes to single specialist agent.

**Acceptance Criteria:**
- [ ] `src/sakila/agents/orchestrator.py`
- [ ] `OrchestratorAgent`:
  - Register all specialized agents
  - Classify intent for incoming query
  - Route to appropriate agent based on intent
  - Handle CLARIFICATION_NEEDED by asking user
- [ ] Log routing decisions with reasoning

**Tests:**
- Integration: Revenue query routes to SalesAgent
- Integration: Stock query routes to InventoryAgent
- Integration: Trend query routes to AnalyticsAgent
- Integration: Ambiguous query triggers clarification

---

### Ticket 4.7: Orchestrator Agent - Confidence Fallback

**Description:** Implement fallback logic for uncertain routing.

**Acceptance Criteria:**
- [ ] When confidence < threshold (0.7):
  - Option A: Ask user for clarification
  - Option B: Use general agent (has all tools)
- [ ] Configurable fallback behavior
- [ ] Track routing accuracy for monitoring

**Tests:**
- Integration: Low confidence triggers clarification
- Integration: Fallback to general agent works
- Unit: Fallback behavior configurable

---

### Ticket 4.8: Multi-Agent Collaboration Protocol

**Description:** Enable queries that need multiple agents.

**Acceptance Criteria:**
- [ ] `async def collaborate(agents, query) -> AgentResponse`:
  - Query multiple agents in parallel
  - Aggregate responses
  - Synthesize final answer
- [ ] Detect queries needing collaboration (e.g., "Compare revenue by store and show stock levels")
- [ ] Handle conflicting information gracefully

**Tests:**
- Integration: Complex query uses multiple agents
- Integration: Responses aggregated coherently
- Integration: Conflicting data flagged in response

---

### Ticket 4.9: Agent Routing Evaluation Framework

**Description:** Create evaluation framework to measure routing accuracy.

**Acceptance Criteria:**
- [ ] `tests/evaluation/routing.py`
- [ ] Test dataset with labeled queries (query → expected_agent)
- [ ] Metrics: accuracy, precision per agent, confusion matrix
- [ ] Threshold: > 90% accuracy required
- [ ] Generate evaluation report

**Tests:**
- Evaluation: Routing accuracy > 90% on test set
- Report generated with per-agent breakdown

---

### Ticket 4.10: Update CLI for Multi-Agent System

**Description:** Update CLI to use orchestrator with debug info.

**Acceptance Criteria:**
- [ ] Modify CLI to use `OrchestratorAgent`
- [ ] Add `/agents` command to list available agents
- [ ] Add `/debug` mode showing:
  - Intent classification result
  - Routing decision
  - Agent used
- [ ] Display which agent answered in response

**Validation:**
```bash
python -m sakila.cli.chat
> /agents
# Lists: SalesAgent, InventoryAgent, AnalyticsAgent
> /debug on
> How much revenue last week?
# Shows: Intent=SALES (0.95), Routed to: SalesAgent
# Shows: Response...
```

---

## Sprint 5: Conversation Memory & Context

**Goal:** Enable multi-turn conversations with context awareness

**Demo:** Follow-up questions work without repeating context

---

### Ticket 5.1: Conversation State Schema

**Description:** Design data structures for conversation state.

**Acceptance Criteria:**
- [ ] `src/sakila/memory/schemas.py`
- [ ] `Message` dataclass: role (user/assistant), content, timestamp, metadata
- [ ] `ConversationContext` dataclass:
  - session_id: str
  - messages: list[Message]
  - entities: dict[str, EntityValue] (extracted entities)
  - last_intent: QueryIntent
  - created_at, updated_at

**Tests:**
- Unit: Schema serialization/deserialization to JSON
- Unit: Message creation with defaults

---

### Ticket 5.2: In-Memory Conversation Store

**Description:** Implement thread-safe conversation storage.

**Acceptance Criteria:**
- [ ] `src/sakila/memory/store.py`
- [ ] `ConversationStore` class:
  - `create_session() -> session_id`
  - `get_context(session_id) -> ConversationContext | None`
  - `add_message(session_id, message)`
  - `update_entities(session_id, entities)`
  - `clear_session(session_id)`
  - `delete_session(session_id)`
- [ ] Session expiration with configurable TTL (default 30 min)
- [ ] Thread-safe implementation (asyncio locks)
- [ ] Max messages per session (sliding window)

**Tests:**
- Unit: Session creation returns unique IDs
- Unit: Messages persisted and retrieved correctly
- Unit: Session expiration works (use time mocking)
- Unit: Thread safety verified (concurrent access test)
- Unit: Max messages window works (oldest removed)

---

### Ticket 5.3: Entity Extraction

**Description:** Extract and track entities from conversation.

**Acceptance Criteria:**
- [ ] `src/sakila/memory/entities.py`
- [ ] Entity types: DATE, FILM, CUSTOMER, STORE, ACTOR, CATEGORY, AMOUNT, COUNT
- [ ] `async def extract_entities(message) -> dict[str, EntityValue]`:
  - Use regex for simple patterns (dates, numbers, amounts)
  - Use LLM for complex extraction (film names, actor names)
- [ ] Entity normalization (e.g., "yesterday" → actual date)

**Tests:**
- Unit: Date extraction from "yesterday", "last week", "2024-01-15"
- Unit: Film name extraction from "Academy Dinosaur"
- Unit: Amount extraction from "$50", "50 dollars"
- Integration: LLM extraction for complex entities

---

### Ticket 5.4: Context Injection into Agents

**Description:** Modify agents to use conversation context.

**Acceptance Criteria:**
- [ ] Update `BaseAgent.process()` signature to accept `ConversationContext`
- [ ] Inject relevant context into prompts:
  - Previous N messages (configurable window)
  - Active entities with types
- [ ] Context-aware system prompt additions

**Tests:**
- Integration: Agent references previous query context
- Integration: Entity references available to agent
- Unit: Context window limiting works

---

### Ticket 5.5: Follow-up Query Resolution

**Description:** Implement pronoun and reference resolution.

**Acceptance Criteria:**
- [ ] `src/sakila/memory/resolution.py`
- [ ] `async def resolve_references(query, context) -> str`:
  - Replace "it" with last mentioned entity
  - Handle "that film", "the same customer", "they"
  - Handle temporal: "same date", "last week" relative to context
- [ ] Return resolved query or original if no resolution needed

**Tests:**
- Unit: "How much did it earn?" → "How much did [last_film] earn?"
- Unit: "Same customer" → "customer [last_customer_id]"
- Unit: No entities → query unchanged
- Unit: Ambiguous references → ask for clarification

---

### Ticket 5.6: Update Orchestrator for Context

**Description:** Integrate conversation memory into orchestrator.

**Acceptance Criteria:**
- [ ] `OrchestratorAgent` manages sessions:
  - Create session on first message (or reuse provided session_id)
  - Retrieve/update context on each message
  - Pass context to specialized agents
  - Update entities after response
- [ ] Session ID returned in every response

**Tests:**
- Integration: Multi-turn conversation maintains context
- Integration: Context persists across messages
- Integration: New session_id starts fresh

---

### Ticket 5.7: Update CLI for Sessions

**Description:** Add session management to CLI.

**Acceptance Criteria:**
- [ ] Track session_id in CLI state
- [ ] Add commands:
  - `/new` - start new session (clear context)
  - `/history` - show conversation messages
  - `/entities` - show current entities
- [ ] Show session info in prompt (optional)

**Validation:**
```bash
python -m sakila.cli.chat
> What are the top films?
# Lists top films
> How much did the first one earn?
# Uses context to understand "first one"
> /history
# Shows conversation
> /new
# New session, context cleared
```

---

### Ticket 5.8: Conversation Memory Tests

**Description:** Comprehensive testing of memory features.

**Acceptance Criteria:**
- [ ] `tests/test_memory.py`
- [ ] Multi-turn scenarios:
  - "What films star Tom Hanks?" → "How much did they earn?"
  - "Show revenue for yesterday" → "What about last week?"
  - "Is Matrix available?" → "Which store has it?"
- [ ] Verify entity resolution
- [ ] Verify context doesn't leak between sessions

**Tests:**
- E2E: Follow-up query resolves correctly
- E2E: Entity tracking across turns works
- E2E: Session isolation verified

---

## Sprint 6: Error Handling & Resilience

**Goal:** Make the system resilient with graceful error handling and fallback modes

**Demo:** System handles errors gracefully with helpful messages, continues operating in degraded mode

---

### Ticket 6.1: Graceful Error Messages

**Description:** Implement user-friendly error message generation.

**Acceptance Criteria:**
- [ ] `src/sakila/utils/errors.py`
- [ ] `format_error_for_user(error: SakilaError) -> str`:
  - Hide technical details (stack traces, SQL)
  - Provide actionable suggestions
  - Offer to rephrase query
- [ ] Error message templates for each error type
- [ ] Log full error details internally while showing simple message to user

**Tests:**
- Unit: DatabaseError → friendly database message
- Unit: QueryValidationError → explains what's wrong
- Unit: LLMError → suggests retry
- Unit: Technical details not exposed

---

### Ticket 6.2: Retry Logic for Transient Failures

**Description:** Implement retry with exponential backoff for transient errors.

**Acceptance Criteria:**
- [ ] `src/sakila/utils/retry.py`
- [ ] `@retry` decorator:
  - Configurable max_attempts (default 3)
  - Exponential backoff with jitter
  - Retry only on transient errors (connection, timeout, rate limit)
  - Do not retry on permanent errors (auth, validation)
- [ ] Apply to database and LLM calls
- [ ] Log retry attempts

**Tests:**
- Unit: Retries on transient error
- Unit: Succeeds on Nth attempt
- Unit: Gives up after max attempts with clear error
- Unit: Does not retry on permanent error
- Unit: Backoff timing correct (with mocked sleep)

---

### Ticket 6.3: Query Timeout Handling

**Description:** Implement comprehensive timeout handling.

**Acceptance Criteria:**
- [ ] Configurable timeout per operation type:
  - Database query: 30s default
  - LLM call: 60s default
  - Total request: 120s default
- [ ] `async_timeout` wrapper for all async operations
- [ ] Timeout error message suggests simpler query
- [ ] Partial results returned if available

**Tests:**
- Integration: Slow query times out (with artificial delay)
- Integration: Timeout message is user-friendly
- Unit: Timeout configurable per operation

---

### Ticket 6.4: LLM Fallback and Degraded Mode

**Description:** Handle LLM failures gracefully with fallback options.

**Acceptance Criteria:**
- [ ] Detect LLM failures: rate limit, auth error, timeout, server error
- [ ] Degraded mode behaviors:
  - Return cached response for similar query (semantic cache)
  - Return pre-computed response for common queries
  - Honest message: "AI unavailable, please try again"
- [ ] Automatic recovery when LLM available
- [ ] Log failures for monitoring with alerting

**Tests:**
- Integration: Rate limit → graceful message with retry-after
- Integration: Auth error → clear configuration message
- Integration: Timeout → retry then degrade
- Integration: Recovery after LLM available

---

### Ticket 6.5: Input Validation Layer

**Description:** Validate all user inputs before processing.

**Acceptance Criteria:**
- [ ] `src/sakila/utils/input_validation.py`
- [ ] Validations:
  - Message length limits (min 1, max 2000 chars)
  - No obvious code/script injection
  - Rate limit per session (10 msg/min default)
- [ ] Helpful validation messages
- [ ] Log validation failures

**Tests:**
- Unit: Long messages rejected with limit info
- Unit: Empty messages rejected
- Unit: Normal queries pass
- Integration: Rate limit enforced

---

### Ticket 6.6: Circuit Breaker Pattern

**Description:** Implement circuit breaker for external services.

**Acceptance Criteria:**
- [ ] `src/sakila/utils/circuit_breaker.py`
- [ ] Circuit breaker for:
  - Database pool
  - LLM client
- [ ] States: closed (normal), open (failing), half-open (testing)
- [ ] Configurable failure threshold and recovery time
- [ ] Metrics exposed for monitoring

**Tests:**
- Unit: Circuit opens after N failures
- Unit: Circuit rejects calls when open
- Unit: Circuit tests recovery in half-open
- Unit: Circuit closes after successful recovery

---

### Ticket 6.7: Error Handling Integration Tests

**Description:** Test error scenarios end-to-end.

**Acceptance Criteria:**
- [ ] `tests/test_error_handling.py`
- [ ] Scenarios:
  - Database connection failure
  - LLM API failure (mock)
  - Timeout scenarios
  - Invalid user input
  - Rate limit exceeded
- [ ] Verify user sees helpful messages, not stack traces

**Tests:**
- E2E: DB down → clear error message about database
- E2E: LLM down → fallback or retry message
- E2E: Invalid input → helpful correction
- E2E: Rate limit → wait message with time

---

## Sprint 7: FastAPI Backend

**Goal:** Expose chatbot functionality via REST API

**Demo:** Chat with the bot via HTTP endpoints using curl/Postman

---

### Ticket 7.1: FastAPI Application Setup

**Description:** Create the FastAPI application scaffold.

**Acceptance Criteria:**
- [ ] `src/sakila/api/app.py` with FastAPI instance
- [ ] Lifespan events:
  - Startup: init DB pool, init LLM client
  - Shutdown: close DB pool, cleanup
- [ ] Middleware:
  - CORS (configurable origins)
  - Request ID injection
  - Request logging
- [ ] API versioning: `/api/v1/`

**Tests:**
- Integration: App starts without errors
- Integration: Health endpoint responds
- Integration: CORS headers present

---

### Ticket 7.2: Request/Response Models

**Description:** Define Pydantic models for API contracts.

**Acceptance Criteria:**
- [ ] `src/sakila/api/models.py`
- [ ] Request models:
  - `ChatRequest`: message (str, required), session_id (str, optional)
- [ ] Response models:
  - `ChatResponse`: response (str), session_id (str), agent_used (str), query_time_ms (int), token_usage (dict)
  - `ErrorResponse`: error_code (str), message (str), details (dict, optional)
  - `HealthResponse`: status (str), version (str), checks (dict)
- [ ] OpenAPI examples for all models

**Tests:**
- Unit: Models validate correctly
- Unit: Invalid data rejected with helpful message
- Unit: Serialization works

---

### Ticket 7.3: Chat Endpoint Implementation

**Description:** Implement the main chat endpoint.

**Acceptance Criteria:**
- [ ] `POST /api/v1/chat`
- [ ] Request: `ChatRequest`
- [ ] Response: `ChatResponse`
- [ ] Behavior:
  - Create session if not provided
  - Call orchestrator with message
  - Return formatted response with metadata
- [ ] Error responses with appropriate status codes

**Tests:**
- Integration: Valid request returns response
- Integration: Session ID persists across calls
- Integration: Invalid request → 400 with details
- Integration: Server error → 500 with error_code

---

### Ticket 7.4: Session Management Endpoints

**Description:** Implement endpoints for session management.

**Acceptance Criteria:**
- [ ] `POST /api/v1/sessions` - create new session
  - Response: session_id, created_at
- [ ] `GET /api/v1/sessions/{id}` - get session info
  - Response: session_id, message_count, created_at, last_activity
- [ ] `DELETE /api/v1/sessions/{id}` - end session
  - Response: 204 No Content
- [ ] `GET /api/v1/sessions/{id}/history` - get messages
  - Response: list of messages with pagination

**Tests:**
- Integration: Session CRUD operations work
- Integration: Invalid session ID → 404
- Integration: History pagination works

---

### Ticket 7.5: Health and Readiness Endpoints

**Description:** Implement operational health endpoints.

**Acceptance Criteria:**
- [ ] `GET /health` - liveness check (process alive)
  - Always returns 200 if app is running
- [ ] `GET /health/ready` - readiness check
  - Checks: database connection, LLM connection
  - Returns 200 if all healthy, 503 if any failing
  - Response includes individual check status
- [ ] `GET /api/v1/info` - API info
  - Response: version, environment, uptime

**Tests:**
- Integration: /health always 200
- Integration: /health/ready reflects actual status
- Integration: /health/ready 503 when DB down

---

### Ticket 7.6: API Error Handling Middleware

**Description:** Implement consistent API error handling.

**Acceptance Criteria:**
- [ ] `src/sakila/api/middleware.py`
- [ ] Exception handler mapping:
  - ValidationError → 400
  - QueryValidationError → 400
  - SessionError → 404
  - RateLimitError → 429
  - DatabaseError → 503
  - LLMError → 503
  - Unknown → 500
- [ ] Consistent error response format
- [ ] Log errors with request context
- [ ] Never expose internal details in response

**Tests:**
- Integration: Each error type → correct status code
- Integration: Error response format consistent
- Integration: Internal details not exposed

---

### Ticket 7.7: API Rate Limiting

**Description:** Implement rate limiting for API protection.

**Acceptance Criteria:**
- [ ] `src/sakila/api/rate_limit.py`
- [ ] Token bucket rate limiter
- [ ] Limits configurable:
  - Per IP: 60 requests/minute
  - Per session: 30 requests/minute
  - Global: 1000 requests/minute
- [ ] Rate limit headers: X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset
- [ ] 429 response when exceeded with Retry-After header

**Tests:**
- Integration: Requests under limit succeed
- Integration: Requests over limit → 429
- Integration: Limit resets after window
- Integration: Headers present in response

---

### Ticket 7.8: API Authentication (Optional/Basic)

**Description:** Implement basic API key authentication.

**Acceptance Criteria:**
- [ ] API key authentication via header: `X-API-Key`
- [ ] API key validation against configured keys
- [ ] Endpoints protected:
  - All `/api/v1/*` endpoints require key
  - `/health` endpoints are public
- [ ] Invalid/missing key → 401

**Tests:**
- Integration: Valid API key → success
- Integration: Invalid API key → 401
- Integration: Missing API key → 401
- Integration: Health endpoints work without key

---

### Ticket 7.9: API Documentation and Examples

**Description:** Ensure OpenAPI documentation is complete and useful.

**Acceptance Criteria:**
- [ ] All endpoints have descriptions
- [ ] All parameters documented with types and examples
- [ ] Response examples for success and error cases
- [ ] Authentication scheme documented
- [ ] `/docs` (Swagger UI) works correctly
- [ ] `/redoc` works correctly

**Validation:**
- `/docs` shows complete, accurate documentation
- Examples are valid and runnable
- All parameters clearly explained

---

## Sprint 8: WebSocket & Streaming

**Goal:** Enable real-time chat with streaming responses

**Demo:** Chat interface with live streaming responses as they're generated

---

### Ticket 8.1: WebSocket Connection Handler

**Description:** Implement WebSocket connection management.

**Acceptance Criteria:**
- [ ] `src/sakila/api/websocket.py`
- [ ] WebSocket endpoint: `/api/v1/ws/chat`
- [ ] Connection handler:
  - Accept connection with optional session_id param
  - Track active connections
  - Handle disconnect gracefully (cleanup)
- [ ] Heartbeat/ping-pong for connection health
- [ ] Max connections limit with graceful rejection

**Tests:**
- Integration: Client connects successfully
- Integration: Session tracked on connect
- Integration: Disconnect triggers cleanup
- Integration: Ping-pong keeps connection alive

---

### Ticket 8.2: WebSocket Message Protocol

**Description:** Define message protocol for WebSocket communication.

**Acceptance Criteria:**
- [ ] Message types (JSON with `type` field):
  - `query`: user sends a question
  - `response_start`: bot starting response
  - `response_chunk`: streaming text chunk
  - `response_end`: response complete with metadata
  - `error`: error occurred
  - `status`: status update (thinking, tool_call, etc.)
- [ ] `parse_ws_message(data) -> WSMessage`
- [ ] `format_ws_message(msg) -> str`
- [ ] Handle malformed messages gracefully (error message, don't disconnect)

**Tests:**
- Unit: Message serialization roundtrip works
- Unit: Unknown types handled gracefully
- Unit: Malformed JSON → error message, not crash

---

### Ticket 8.3: Streaming Response Implementation

**Description:** Implement token-by-token streaming for responses.

**Acceptance Criteria:**
- [ ] Modify LLM client to support streaming mode
- [ ] Modify agent to yield tokens as generated
- [ ] Orchestrator passes through streaming
- [ ] WebSocket handler sends chunks as they arrive
- [ ] Send `response_end` with full metadata when complete

**Tests:**
- Integration: Tokens stream incrementally (not all at once)
- Integration: Complete response equals concatenated chunks
- Integration: Metadata correct in response_end

---

### Ticket 8.4: WebSocket Session Integration

**Description:** Integrate conversation sessions with WebSocket connections.

**Acceptance Criteria:**
- [ ] Create/retrieve session on connection
- [ ] Maintain context across messages on same connection
- [ ] Handle reconnection with existing session (via query param)
- [ ] Session cleanup configurable (immediate vs delayed)

**Tests:**
- Integration: Session persists during connection
- Integration: Reconnection with session_id works
- Integration: New connection without session_id creates new session

---

### Ticket 8.5: WebSocket Status Events

**Description:** Emit status events for UI feedback.

**Acceptance Criteria:**
- [ ] Status events:
  - `thinking`: processing started
  - `classifying`: determining intent
  - `routing`: selecting agent
  - `querying`: executing database query
  - `generating`: LLM generating response
- [ ] Include relevant details in status (e.g., agent_name for routing)

**Tests:**
- Integration: Status events emitted in correct order
- Integration: Events include expected details

---

### Ticket 8.6: WebSocket Error Handling

**Description:** Implement robust error handling for WebSocket.

**Acceptance Criteria:**
- [ ] Handle connection drops (client disappears)
- [ ] Handle invalid messages (send error, don't disconnect)
- [ ] Handle processing errors (send error event, ready for next)
- [ ] Rate limiting per connection
- [ ] Connection-level error recovery

**Tests:**
- Integration: Invalid message → error event, still connected
- Integration: Processing error → error event, ready for next query
- Integration: Rate limit → throttle message

---

### Ticket 8.7: WebSocket Load Testing

**Description:** Verify WebSocket performance under load.

**Acceptance Criteria:**
- [ ] Test with 100 concurrent connections
- [ ] Measure: connection time, message latency, resource usage
- [ ] Document: max connections supported, degradation behavior
- [ ] Implement graceful degradation (reject new when at capacity)

**Tests:**
- Load: 100 concurrent connections maintained
- Load: Message latency < 100ms (excluding LLM time)
- Load: Graceful rejection when at capacity

---

## Sprint 9: Streamlit Web UI

**Goal:** Create a web-based chat interface

**Demo:** Full web UI for chatting with the Sakila bot

---

### Ticket 9.1: Streamlit App Scaffold

**Description:** Create the basic Streamlit application structure.

**Acceptance Criteria:**
- [ ] `ui/app.py` - main Streamlit app
- [ ] Page configuration: title, icon, layout (wide)
- [ ] Session state initialization
- [ ] Sidebar structure (settings, info)
- [ ] Main area structure (chat container)
- [ ] Entry point: `streamlit run ui/app.py`

**Validation:**
```bash
streamlit run ui/app.py
# Opens browser with app skeleton
```

---

### Ticket 9.2: Chat Interface Components

**Description:** Implement chat message display and input.

**Acceptance Criteria:**
- [ ] Message container with scrolling
- [ ] User messages: right-aligned, distinct style
- [ ] Bot messages: left-aligned, distinct style
- [ ] Timestamp display
- [ ] Auto-scroll to latest message
- [ ] Text input with send button
- [ ] Enter key submits
- [ ] Input clears after send
- [ ] Loading state during processing
- [ ] Input disabled during processing

**Validation:**
- Messages display correctly styled
- Conversation flows naturally
- Loading feedback visible

---

### Ticket 9.3: Backend API Client

**Description:** Connect Streamlit to FastAPI backend.

**Acceptance Criteria:**
- [ ] `ui/api_client.py`
- [ ] `send_message(session_id, message) -> ChatResponse`:
  - Call REST API endpoint
  - Handle errors gracefully
  - Return parsed response
- [ ] `create_session() -> str`
- [ ] Session ID managed in Streamlit state
- [ ] Backend URL configurable

**Tests:**
- Integration: Messages sent to backend
- Integration: Responses received and parsed
- Integration: Session persists across app interactions

---

### Ticket 9.4: Response Rendering

**Description:** Implement rich rendering of bot responses.

**Acceptance Criteria:**
- [ ] Markdown rendering (headers, bold, italic, lists)
- [ ] Table rendering for tabular data
- [ ] Code block rendering with syntax highlighting (SQL)
- [ ] Long response handling (scrollable area)
- [ ] Error message styling (red/warning)

**Validation:**
- Tables render as tables, not raw text
- SQL in responses is highlighted
- Long responses are scrollable

---

### Ticket 9.5: Session Management UI

**Description:** Add UI controls for session management.

**Acceptance Criteria:**
- [ ] Sidebar: "New Conversation" button
- [ ] Sidebar: Current session info (message count)
- [ ] Sidebar: Clear conversation option
- [ ] Conversation history persistence (optional, in session state)

**Validation:**
- New conversation clears chat and starts fresh
- Clear removes messages but keeps session

---

### Ticket 9.6: Sample Queries and Help

**Description:** Add helpful UI elements for new users.

**Acceptance Criteria:**
- [ ] Sample query buttons/chips that populate input:
  - "How much revenue yesterday?"
  - "What are the top 10 rented movies?"
  - "Is 'Academy Dinosaur' available?"
- [ ] Help section in sidebar explaining capabilities
- [ ] First-run welcome message

**Validation:**
- Clicking sample query populates input
- Help explains what can be asked

---

### Ticket 9.7: Error Handling and Feedback

**Description:** Handle errors gracefully in UI.

**Acceptance Criteria:**
- [ ] API errors displayed as warning messages
- [ ] Network errors suggest retry
- [ ] Loading timeout shows message
- [ ] Invalid session recovery (create new)

**Validation:**
- Errors visible but not alarming
- User can recover and continue

---

### Ticket 9.8: UI Polish

**Description:** Final polish for user experience.

**Acceptance Criteria:**
- [ ] Consistent styling
- [ ] Mobile-responsive layout check
- [ ] Loading animations/spinners
- [ ] Keyboard shortcuts (Enter to send)
- [ ] Token usage display (optional, in response)

**Validation:**
- UI feels polished and professional
- Works on mobile viewport

---

## Sprint 10: Production Hardening

**Goal:** Make the system production-ready with observability, security, and deployment

**Demo:** Production-grade deployment with monitoring, running in Docker

---

### Ticket 10.1: Structured Logging Enhancements

**Description:** Enhance logging for production observability.

**Acceptance Criteria:**
- [ ] Request/response logging (without PII)
- [ ] Query logging with execution time
- [ ] Error logging with full context
- [ ] Log levels per module configurable
- [ ] Log output format: JSON for prod, colored for dev

**Tests:**
- Unit: Logs are valid JSON
- Unit: PII patterns not logged
- Unit: Request ID in all logs

---

### Ticket 10.2: Performance Metrics

**Description:** Collect and expose performance metrics.

**Acceptance Criteria:**
- [ ] Metrics collected:
  - Request count (by endpoint, status)
  - Request latency histogram
  - Token usage (total, by model)
  - Cache hit/miss rates
  - Database query count and latency
  - Active sessions count
- [ ] Prometheus format `/metrics` endpoint
- [ ] Grafana dashboard template (optional)

**Tests:**
- Integration: Metrics increment correctly
- Integration: Histogram buckets sensible
- Integration: Prometheus format valid

---

### Ticket 10.3: Security Hardening

**Description:** Implement security best practices.

**Acceptance Criteria:**
- [ ] Security headers middleware:
  - Content-Security-Policy
  - X-Content-Type-Options
  - X-Frame-Options
  - Strict-Transport-Security (for HTTPS)
- [ ] Request size limits (body, query params)
- [ ] Input validation on all endpoints
- [ ] Secrets never logged or exposed
- [ ] Dependency vulnerability scan (safety/pip-audit)

**Tests:**
- Integration: Security headers present
- Integration: Oversized request → 413
- Unit: Secrets masked everywhere

---

### Ticket 10.4: Docker Production Configuration

**Description:** Create production-ready Docker setup.

**Acceptance Criteria:**
- [ ] `Dockerfile` for API:
  - Multi-stage build
  - Non-root user
  - Minimal image size
  - Health check
- [ ] `Dockerfile` for Streamlit (optional)
- [ ] `docker-compose.prod.yml`:
  - Resource limits
  - Restart policies
  - Health checks
  - Logging configuration
- [ ] Environment variable documentation

**Validation:**
```bash
docker-compose -f docker-compose.prod.yml up
# All services start and pass health checks
```

---

### Ticket 10.5: Configuration for Environments

**Description:** Support multiple deployment environments.

**Acceptance Criteria:**
- [ ] Environment detection: development, staging, production
- [ ] Environment-specific defaults:
  - Dev: debug logging, no rate limits
  - Staging: production-like with test keys
  - Prod: strict security, production keys
- [ ] Configuration validation per environment
- [ ] Documentation for each environment

**Tests:**
- Unit: Correct defaults per environment
- Unit: Prod config requires all secrets set

---

### Ticket 10.6: Graceful Shutdown

**Description:** Implement graceful shutdown handling.

**Acceptance Criteria:**
- [ ] Handle SIGTERM/SIGINT
- [ ] Stop accepting new requests
- [ ] Wait for in-flight requests (with timeout)
- [ ] Close database connections cleanly
- [ ] Close WebSocket connections with message
- [ ] Log shutdown progress

**Tests:**
- Integration: Shutdown completes in-flight request
- Integration: New requests rejected during shutdown
- Integration: Connections closed cleanly

---

### Ticket 10.7: Final Integration Test Suite

**Description:** Comprehensive end-to-end tests for production readiness.

**Acceptance Criteria:**
- [ ] `tests/test_e2e_production.py`
- [ ] Test all use case categories from plan.md
- [ ] Test error scenarios
- [ ] Test session management
- [ ] Test API authentication
- [ ] Performance baseline: p95 latency < 5s
- [ ] Generate test report

**Tests:**
- E2E: All 10 use case categories pass
- E2E: Error handling verified
- E2E: Session lifecycle works
- Performance: Baseline established

---

### Ticket 10.8: Documentation

**Description:** Complete documentation for operators and developers.

**Acceptance Criteria:**
- [ ] `README.md`: Quick start, architecture overview
- [ ] `docs/deployment.md`: How to deploy
- [ ] `docs/configuration.md`: All config options
- [ ] `docs/api.md`: API reference (or link to /docs)
- [ ] `docs/development.md`: How to contribute
- [ ] Inline code documentation (docstrings)

**Validation:**
- New developer can set up environment using docs
- Operator can deploy using docs
- All config options documented

---

## Appendix: Dependency Graph

```
Sprint 1 (Foundation)
    │
    ▼
Sprint 2 (Database Tools) ───────────────────────┐
    │                                             │
    ▼                                             │
Sprint 3 (Single Agent MVP) ◄─────────────────────┤
    │                                             │
    ▼                                             │
Sprint 4 (Multi-Agent) ◄──────────────────────────┤
    │                                             │
    ▼                                             │
Sprint 5 (Memory & Context)                       │
    │                                             │
    ▼                                             │
Sprint 6 (Error Handling) ────────────────────────┘
    │
    ├──────────────────────────┬─────────────────────────┐
    ▼                          ▼                         ▼
Sprint 7 (FastAPI)       Sprint 9 (Streamlit)     Sprint 10 (Production)
    │                          │                         ▲
    ▼                          │                         │
Sprint 8 (WebSocket) ──────────┴─────────────────────────┘
```

---

## Risk Register

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| LLM API downtime | System unusable | Medium | Ticket 6.4: Fallback mode, caching |
| SQL injection via LLM | Data breach | Low | Ticket 2.1: Validation, Ticket 3.8: Injection prevention |
| Token cost explosion | Budget overrun | Medium | Ticket 3.3: Budget enforcement |
| Agent routing errors | Wrong answers | Medium | Ticket 4.9: Evaluation framework |
| Prompt injection | Data leakage | Low | Ticket 3.8: Prevention tests |
| Connection pool exhaustion | System hangs | Low | Ticket 1.6: Pool monitoring, Ticket 6.6: Circuit breaker |

---

## Glossary

- **Agent**: LLM-powered component that processes user queries using tools
- **Tool**: Function the agent can call to retrieve data (e.g., `get_daily_revenue`)
- **Orchestrator**: Central agent that routes queries to specialized agents
- **Intent**: Classified purpose of a user query (SALES, INVENTORY, ANALYTICS)
- **Session**: Stateful conversation context for multi-turn interactions
- **Entity**: Extracted information from conversation (dates, names, amounts)

---

## Notes

- **Microsoft Agent Framework**: Verify specific framework version (Semantic Kernel vs AutoGen). Ticket 3.4 should be adjusted based on chosen framework's tool registration pattern.
- **LLM Model Selection**: Consider using cheaper/faster model (e.g., GPT-3.5) for intent classification to reduce costs.
- **Database**: Plan assumes PostgreSQL with Sakila already deployed. Sprint 1 includes initialization for reproducibility.
