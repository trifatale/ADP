# Sakila Database Chatbot - Implementation Plan

## Executive Summary

Build an intelligent chatbot using the **Microsoft Agent Framework** that enables business users to query the Sakila DVD rental database using natural language. The system will translate questions into SQL queries, execute them, and return human-readable insights.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACE                                 │
│                    (CLI / Web Chat / API Endpoint)                       │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         ORCHESTRATOR AGENT                               │
│  • Understands user intent                                               │
│  • Routes to specialized agents                                          │
│  • Aggregates responses                                                  │
│  • Handles clarification requests                                        │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
            ┌───────────────────────┼───────────────────────┐
            ▼                       ▼                       ▼
┌───────────────────┐   ┌───────────────────┐   ┌───────────────────┐
│   SALES AGENT     │   │  INVENTORY AGENT  │   │  ANALYTICS AGENT  │
│                   │   │                   │   │                   │
│ • Revenue queries │   │ • Stock levels    │   │ • Trends          │
│ • Payment data    │   │ • Availability    │   │ • Comparisons     │
│ • Transaction     │   │ • Film catalog    │   │ • Forecasting     │
│   history         │   │ • Store inventory │   │ • Recommendations │
└───────────────────┘   └───────────────────┘   └───────────────────┘
            │                       │                       │
            └───────────────────────┼───────────────────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          DATABASE TOOL LAYER                             │
│                                                                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐          │
│  │ SQL Generator   │  │ Query Executor  │  │ Result Formatter│          │
│  │ (Text-to-SQL)   │  │ (PostgreSQL)    │  │ (Human-readable)│          │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘          │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      SAKILA PostgreSQL DATABASE                          │
│                         (127.0.0.1:5433)                                 │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

| Component | Technology | Justification |
|-----------|------------|---------------|
| **Agent Framework** | Microsoft Agent Framework (Python) | Unified SDK for multi-agent workflows, tool integration, MCP support |
| **LLM Provider** | Azure OpenAI / OpenAI GPT-4 | Strong SQL generation, reasoning capabilities |
| **Database** | PostgreSQL 15.4 | Already deployed Sakila database |
| **Database Driver** | `asyncpg` / `psycopg2` | Async PostgreSQL access |
| **API Layer** | FastAPI | REST/WebSocket endpoints for chat interface |
| **Frontend** | Streamlit / React | Quick prototyping or production UI |

---

## Use Cases by Category

### 1. Revenue & Financial Analysis

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 1.1 | Daily revenue | "How much did we earn yesterday?" | Simple |
| 1.2 | Revenue by movie | "How much was earned per movie yesterday?" | Medium |
| 1.3 | Revenue by time period | "What were our total sales last month?" | Simple |
| 1.4 | Revenue by store | "Which store had the highest revenue this week?" | Medium |
| 1.5 | Revenue by category | "What's our income from Action movies?" | Medium |
| 1.6 | Revenue comparison | "Compare revenue between January and February" | Medium |
| 1.7 | Revenue trends | "Show me the revenue trend over the last 6 months" | Complex |
| 1.8 | Average transaction value | "What's the average rental payment amount?" | Simple |
| 1.9 | Revenue per customer | "Who are our top 10 spending customers?" | Medium |
| 1.10 | Revenue by staff | "Which employee processed the most payments?" | Medium |

### 2. Actor & Talent Analysis

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 2.1 | Top earning actors | "Which actor brings the highest income?" | Medium |
| 2.2 | Actor filmography | "What movies has Tom Hanks appeared in?" | Simple |
| 2.3 | Actor rental popularity | "Which actors' movies are rented most often?" | Medium |
| 2.4 | Actor by category | "Who are the top actors in Horror films?" | Medium |
| 2.5 | Actor collaboration | "Which actors have worked together most?" | Complex |
| 2.6 | Actor revenue by store | "Which actor's films perform best at Store 1?" | Complex |
| 2.7 | Rising actors | "Which actors had the biggest revenue increase this month?" | Complex |
| 2.8 | Actor availability | "How many of Samuel L. Jackson's films do we have in stock?" | Medium |

### 3. Film & Content Analysis

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 3.1 | Most rented films | "What are the top 10 most rented movies?" | Simple |
| 3.2 | Least rented films | "Which movies have never been rented?" | Simple |
| 3.3 | Film revenue | "How much revenue has 'Avatar' generated?" | Simple |
| 3.4 | Category performance | "Which genre is most profitable?" | Medium |
| 3.5 | Rating analysis | "How do R-rated films compare to PG in rentals?" | Medium |
| 3.6 | Film search | "Find all sci-fi movies under 2 hours" | Simple |
| 3.7 | New releases | "What films were released in 2006?" | Simple |
| 3.8 | Film duration analysis | "What's the average rental duration by category?" | Medium |
| 3.9 | Replacement cost analysis | "Which films have the highest replacement costs?" | Simple |
| 3.10 | Special features | "List films with deleted scenes" | Simple |
| 3.11 | Language analysis | "How many films do we have in each language?" | Simple |
| 3.12 | Full-text search | "Find movies about 'adventure' and 'journey'" | Medium |

### 4. Inventory & Stock Management

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 4.1 | Stock check | "Is 'Inception' available at Store 1?" | Simple |
| 4.2 | Low stock alerts | "Which films have fewer than 3 copies?" | Simple |
| 4.3 | Overstock analysis | "Which films have more than 10 copies and low rentals?" | Medium |
| 4.4 | Store inventory comparison | "Compare inventory between our two stores" | Medium |
| 4.5 | Currently rented | "How many items are currently rented out?" | Simple |
| 4.6 | Items out too long | "Which rentals are overdue?" | Medium |
| 4.7 | Inventory by category | "How many Action films does Store 2 have?" | Medium |
| 4.8 | Restock recommendations | "Which popular films need more copies?" | Complex |
| 4.9 | Inventory turnover | "What's the inventory turnover rate by film?" | Complex |
| 4.10 | Dead inventory | "Which films haven't been rented in 6 months?" | Medium |

### 5. Customer Analysis

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 5.1 | Customer lookup | "Find customer John Smith's information" | Simple |
| 5.2 | Top customers | "Who are our most active renters?" | Simple |
| 5.3 | Customer spending | "How much has customer #5 spent in total?" | Simple |
| 5.4 | Customer preferences | "What genres does Mary Jones prefer?" | Medium |
| 5.5 | Customer balance | "What is customer #10's current balance?" | Medium |
| 5.6 | Inactive customers | "Which customers haven't rented in 3 months?" | Medium |
| 5.7 | Customer geography | "How many customers do we have in each country?" | Medium |
| 5.8 | Customer lifetime value | "Calculate CLV for our top 20 customers" | Complex |
| 5.9 | Customer acquisition | "How many new customers joined last month?" | Simple |
| 5.10 | Customer churn | "Which customers stopped renting after their first rental?" | Complex |
| 5.11 | Rewards eligibility | "Which customers qualify for rewards?" | Medium |

### 6. Store & Location Performance

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 6.1 | Store revenue | "What is the total revenue for Store 1?" | Simple |
| 6.2 | Store comparison | "Compare performance of both stores" | Medium |
| 6.3 | Store efficiency | "Which store has better inventory turnover?" | Complex |
| 6.4 | Underperforming stores | "Which location might need to be closed?" | Complex |
| 6.5 | Store manager performance | "How do our store managers compare?" | Medium |
| 6.6 | Store customer base | "How many active customers does each store have?" | Medium |
| 6.7 | Store category mix | "What's the category distribution at each store?" | Medium |
| 6.8 | Peak hours analysis | "What are the busiest rental times at Store 1?" | Complex |

### 7. Staff & Operations

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 7.1 | Staff performance | "Which staff member processed the most rentals?" | Simple |
| 7.2 | Staff revenue | "How much revenue did each employee generate?" | Medium |
| 7.3 | Staff availability | "List all active staff members" | Simple |
| 7.4 | Staff by store | "Who works at Store 2?" | Simple |
| 7.5 | Staff efficiency | "Average transactions per staff per day" | Medium |

### 8. Rental Operations

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 8.1 | Rental history | "Show recent rentals for customer #15" | Simple |
| 8.2 | Return tracking | "Which rentals are due today?" | Simple |
| 8.3 | Overdue rentals | "List all overdue rentals with customer contact" | Medium |
| 8.4 | Rental patterns | "What day of the week has the most rentals?" | Medium |
| 8.5 | Average rental duration | "What's the actual vs expected rental duration?" | Medium |
| 8.6 | Same-day returns | "How many films are returned on the same day?" | Medium |
| 8.7 | Late fee analysis | "How much in late fees are outstanding?" | Complex |
| 8.8 | Rental velocity | "What's the average time between rentals per customer?" | Complex |

### 9. Trends & Forecasting

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 9.1 | Seasonal trends | "Which months have the highest rentals?" | Medium |
| 9.2 | Category trends | "Is Horror genre growing or declining?" | Complex |
| 9.3 | Customer growth | "Show customer acquisition trend" | Medium |
| 9.4 | Revenue forecast | "Predict next month's revenue" | Complex |
| 9.5 | Demand prediction | "Which films might be popular next week?" | Complex |
| 9.6 | Year-over-year | "Compare this year's revenue to last year" | Medium |

### 10. Business Intelligence & Recommendations

| # | Use Case | Example Query | Complexity |
|---|----------|---------------|------------|
| 10.1 | Action recommendations | "What should we do to increase revenue?" | Complex |
| 10.2 | Inventory recommendations | "Which films should we buy more copies of?" | Complex |
| 10.3 | Customer recommendations | "Which films should we recommend to customer #5?" | Complex |
| 10.4 | Category gaps | "What categories are underrepresented in our catalog?" | Medium |
| 10.5 | Pricing analysis | "Are our rental rates competitive?" | Complex |
| 10.6 | Store optimization | "How should we redistribute inventory between stores?" | Complex |

---

## Agent Design

### Agent 1: Orchestrator Agent

**Purpose:** Central coordinator that understands user intent and routes to specialized agents.

```python
from agent_framework import ChatAgent, ai_function
from agent_framework.openai import OpenAIChatClient

orchestrator = OpenAIChatClient().create_agent(
    name="SakilaOrchestrator",
    instructions="""
    You are the main assistant for a DVD rental business database.
    Analyze user questions and delegate to the appropriate specialist:
    - SalesAgent: Revenue, payments, financial queries
    - InventoryAgent: Stock levels, availability, film catalog
    - AnalyticsAgent: Trends, comparisons, recommendations
    
    For simple queries, you may answer directly using the database tools.
    Always clarify ambiguous questions before executing queries.
    """,
    tools=[route_to_sales, route_to_inventory, route_to_analytics, execute_sql]
)
```

### Agent 2: Sales Agent

**Purpose:** Handles all revenue, payment, and financial transaction queries.

**Tools:**
- `get_daily_revenue(date)` - Revenue for a specific day
- `get_revenue_by_film(film_id, date_range)` - Film-specific revenue
- `get_revenue_by_store(store_id, date_range)` - Store revenue
- `get_top_customers(limit, metric)` - Top customers by spending/rentals
- `get_payment_transactions(filters)` - Payment history with filters

### Agent 3: Inventory Agent

**Purpose:** Handles stock, availability, and catalog queries.

**Tools:**
- `check_availability(film_id, store_id)` - Check if film is in stock
- `get_inventory_status(store_id)` - Full inventory report
- `get_low_stock_items(threshold)` - Films below stock threshold
- `get_overdue_rentals()` - Currently overdue items
- `search_films(title, category, rating, actor)` - Film search

### Agent 4: Analytics Agent

**Purpose:** Handles complex analysis, trends, and recommendations.

**Tools:**
- `get_actor_revenue_ranking()` - Actors by generated revenue
- `get_category_performance()` - Category comparison
- `get_store_comparison()` - Store performance metrics
- `get_trend_analysis(metric, period)` - Trend over time
- `get_recommendations(type)` - Business recommendations

---

## Database Tool Layer

### Core Tools Implementation

```python
from agent_framework import ai_function
from typing import Annotated
import asyncpg

DATABASE_URL = "postgresql://sakila:p_ssW0rd@127.0.0.1:5433/sakila"

@ai_function
async def execute_sql(
    query: Annotated[str, "The SQL query to execute. Must be SELECT only."],
    params: Annotated[list | None, "Query parameters for prepared statements"] = None
) -> Annotated[str, "Query results as formatted text"]:
    """
    Execute a read-only SQL query against the Sakila database.
    Use this for complex queries that don't fit predefined functions.
    """
    # Validate query is SELECT only
    if not query.strip().upper().startswith("SELECT"):
        return "Error: Only SELECT queries are allowed"
    
    conn = await asyncpg.connect(DATABASE_URL)
    try:
        rows = await conn.fetch(query, *(params or []))
        return format_results(rows)
    finally:
        await conn.close()

@ai_function
async def get_daily_revenue(
    date: Annotated[str, "Date in YYYY-MM-DD format"]
) -> Annotated[str, "Total revenue for the specified date"]:
    """Get total revenue for a specific date."""
    query = """
        SELECT 
            COUNT(*) as transactions,
            SUM(amount) as total_revenue,
            AVG(amount) as avg_transaction
        FROM payment
        WHERE DATE(payment_date) = $1
    """
    return await execute_sql(query, [date])

@ai_function
async def get_revenue_by_film(
    start_date: Annotated[str, "Start date YYYY-MM-DD"],
    end_date: Annotated[str, "End date YYYY-MM-DD"],
    limit: Annotated[int, "Number of films to return"] = 10
) -> Annotated[str, "Revenue breakdown by film"]:
    """Get revenue breakdown by film for a date range."""
    query = """
        SELECT 
            f.title,
            f.rating,
            COUNT(p.payment_id) as rentals,
            SUM(p.amount) as revenue
        FROM payment p
        JOIN rental r ON p.rental_id = r.rental_id
        JOIN inventory i ON r.inventory_id = i.inventory_id
        JOIN film f ON i.film_id = f.film_id
        WHERE p.payment_date BETWEEN $1 AND $2
        GROUP BY f.film_id, f.title, f.rating
        ORDER BY revenue DESC
        LIMIT $3
    """
    return await execute_sql(query, [start_date, end_date, limit])

@ai_function
async def get_actor_income_ranking(
    limit: Annotated[int, "Number of actors to return"] = 10
) -> Annotated[str, "Actors ranked by total revenue their films generated"]:
    """Find which actors bring the highest income."""
    query = """
        SELECT 
            a.first_name || ' ' || a.last_name as actor_name,
            COUNT(DISTINCT f.film_id) as film_count,
            COUNT(DISTINCT r.rental_id) as total_rentals,
            SUM(p.amount) as total_revenue
        FROM actor a
        JOIN film_actor fa ON a.actor_id = fa.actor_id
        JOIN film f ON fa.film_id = f.film_id
        JOIN inventory i ON f.film_id = i.film_id
        JOIN rental r ON i.inventory_id = r.inventory_id
        JOIN payment p ON r.rental_id = p.rental_id
        GROUP BY a.actor_id, a.first_name, a.last_name
        ORDER BY total_revenue DESC
        LIMIT $1
    """
    return await execute_sql(query, [limit])

@ai_function
async def get_store_performance() -> Annotated[str, "Comparison of store performance metrics"]:
    """Analyze which location might need attention or closure."""
    query = """
        SELECT 
            s.store_id,
            c.city || ', ' || co.country as location,
            st.first_name || ' ' || st.last_name as manager,
            COUNT(DISTINCT cu.customer_id) as customers,
            COUNT(DISTINCT i.inventory_id) as inventory_items,
            COUNT(DISTINCT r.rental_id) as total_rentals,
            COALESCE(SUM(p.amount), 0) as total_revenue,
            ROUND(COALESCE(SUM(p.amount), 0) / NULLIF(COUNT(DISTINCT i.inventory_id), 0), 2) as revenue_per_item
        FROM store s
        JOIN address a ON s.address_id = a.address_id
        JOIN city c ON a.city_id = c.city_id
        JOIN country co ON c.country_id = co.country_id
        JOIN staff st ON s.manager_staff_id = st.staff_id
        LEFT JOIN inventory i ON s.store_id = i.store_id
        LEFT JOIN customer cu ON s.store_id = cu.store_id
        LEFT JOIN rental r ON i.inventory_id = r.inventory_id
        LEFT JOIN payment p ON r.rental_id = p.rental_id
        GROUP BY s.store_id, c.city, co.country, st.first_name, st.last_name
        ORDER BY total_revenue DESC
    """
    return await execute_sql(query)

@ai_function
async def check_film_availability(
    film_title: Annotated[str, "Film title or partial title"],
    store_id: Annotated[int | None, "Optional store ID"] = None
) -> Annotated[str, "Availability status of the film"]:
    """Check if a specific film is available for rental."""
    query = """
        SELECT 
            f.title,
            s.store_id,
            COUNT(i.inventory_id) as total_copies,
            COUNT(i.inventory_id) FILTER (WHERE inventory_in_stock(i.inventory_id)) as available
        FROM film f
        JOIN inventory i ON f.film_id = i.film_id
        JOIN store s ON i.store_id = s.store_id
        WHERE f.title ILIKE '%' || $1 || '%'
        """ + ("AND s.store_id = $2" if store_id else "") + """
        GROUP BY f.film_id, f.title, s.store_id
        ORDER BY f.title, s.store_id
    """
    params = [film_title, store_id] if store_id else [film_title]
    return await execute_sql(query, params)
```

---

## Implementation Phases

### Phase 1: Foundation (Week 1-2)

| Task | Description | Deliverable |
|------|-------------|-------------|
| 1.1 | Set up project structure | Python project with dependencies |
| 1.2 | Database connection layer | Async PostgreSQL connector |
| 1.3 | Basic tool functions | 10 core SQL tools implemented |
| 1.4 | Single agent prototype | Basic chatbot answering simple queries |
| 1.5 | CLI interface | Command-line chat interface |

**Success Criteria:**
- [ ] Can answer: "How much revenue did we make yesterday?"
- [ ] Can answer: "What are the top 5 rented movies?"
- [ ] Can answer: "Is 'Academy Dinosaur' available?"

### Phase 2: Multi-Agent System (Week 3-4)

| Task | Description | Deliverable |
|------|-------------|-------------|
| 2.1 | Implement Orchestrator Agent | Intent classification & routing |
| 2.2 | Implement Sales Agent | Revenue & payment queries |
| 2.3 | Implement Inventory Agent | Stock & availability queries |
| 2.4 | Implement Analytics Agent | Complex analysis queries |
| 2.5 | Agent workflow integration | Multi-agent collaboration |

**Success Criteria:**
- [ ] Questions automatically route to correct agent
- [ ] Complex queries use multiple agents
- [ ] Agents can request clarification

### Phase 3: Advanced Features (Week 5-6)

| Task | Description | Deliverable |
|------|-------------|-------------|
| 3.1 | Conversation memory | Multi-turn conversations |
| 3.2 | Context awareness | Remember previous queries |
| 3.3 | Query validation | Prevent dangerous queries |
| 3.4 | Result caching | Performance optimization |
| 3.5 | Error handling | Graceful error messages |

### Phase 4: User Interface (Week 7-8)

| Task | Description | Deliverable |
|------|-------------|-------------|
| 4.1 | FastAPI backend | REST API endpoints |
| 4.2 | WebSocket support | Real-time chat |
| 4.3 | Streamlit prototype | Quick demo UI |
| 4.4 | Response formatting | Tables, charts, summaries |
| 4.5 | Export capabilities | CSV, PDF reports |

### Phase 5: Production Hardening (Week 9-10)

| Task | Description | Deliverable |
|------|-------------|-------------|
| 5.1 | Authentication | User authentication |
| 5.2 | Rate limiting | API protection |
| 5.3 | Logging & monitoring | Observability |
| 5.4 | Testing suite | Unit & integration tests |
| 5.5 | Documentation | User & developer docs |

---

## Project Structure

```
sakila-chatbot/
├── README.md
├── pyproject.toml
├── .env.example
├── database.md                    # Database schema documentation
├── plan.md                        # This file
│
├── src/
│   ├── __init__.py
│   ├── main.py                    # Application entry point
│   ├── config.py                  # Configuration management
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── orchestrator.py        # Main orchestrator agent
│   │   ├── sales_agent.py         # Revenue & financial queries
│   │   ├── inventory_agent.py     # Stock & availability
│   │   └── analytics_agent.py     # Trends & recommendations
│   │
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── database.py            # Database connection pool
│   │   ├── sales_tools.py         # Sales-related functions
│   │   ├── inventory_tools.py     # Inventory functions
│   │   ├── analytics_tools.py     # Analytics functions
│   │   └── common_tools.py        # Shared utilities
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py              # API endpoints
│   │   └── websocket.py           # WebSocket handler
│   │
│   └── utils/
│       ├── __init__.py
│       ├── formatting.py          # Result formatting
│       └── validation.py          # Query validation
│
├── tests/
│   ├── __init__.py
│   ├── test_tools.py
│   ├── test_agents.py
│   └── test_api.py
│
└── ui/
    └── streamlit_app.py           # Streamlit demo UI
```

---

## Configuration

### Environment Variables

```bash
# .env file
DATABASE_URL=postgresql://sakila:p_ssW0rd@127.0.0.1:5433/sakila

# LLM Configuration (choose one)
OPENAI_API_KEY=sk-...
# or
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_DEPLOYMENT=gpt-4

# Application Settings
LOG_LEVEL=INFO
MAX_QUERY_RESULTS=100
QUERY_TIMEOUT_SECONDS=30
```

### Dependencies

```toml
# pyproject.toml
[project]
name = "sakila-chatbot"
version = "0.1.0"
requires-python = ">=3.11"

dependencies = [
    "agent-framework>=0.1.0",
    "asyncpg>=0.29.0",
    "fastapi>=0.109.0",
    "uvicorn>=0.27.0",
    "pydantic>=2.5.0",
    "python-dotenv>=1.0.0",
    "httpx>=0.26.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
    "ruff>=0.1.0",
]
ui = [
    "streamlit>=1.30.0",
]
```

---

## Security Considerations

### Query Safety

1. **Read-Only Access**: All tools execute SELECT queries only
2. **Prepared Statements**: Prevent SQL injection via parameterized queries
3. **Query Validation**: Validate queries before execution
4. **Result Limits**: Cap result sets to prevent memory issues
5. **Timeout Protection**: Query timeout to prevent long-running queries

### Data Protection

1. **No PII in Logs**: Avoid logging customer personal data
2. **Credential Management**: Use environment variables for secrets
3. **Access Control**: Implement role-based access if needed

---

## Sample Interactions

### Example 1: Revenue Query
```
User: How much did we earn yesterday?

Orchestrator → SalesAgent → get_daily_revenue("2024-01-19")

Bot: Yesterday (January 19, 2024), the business generated:
     • Total Revenue: $2,847.50
     • Number of Transactions: 142
     • Average Transaction: $20.05
```

### Example 2: Actor Analysis
```
User: Which actor brings the highest income?

Orchestrator → AnalyticsAgent → get_actor_income_ranking(10)

Bot: Top 5 Actors by Revenue Generated:
     1. GINA DEGENERES - $753.42 (42 films, 187 rentals)
     2. MATTHEW CARREY - $698.25 (35 films, 156 rentals)
     3. MARY KEITEL - $674.80 (40 films, 149 rentals)
     4. SANDRA KILMER - $665.12 (37 films, 143 rentals)
     5. JUDY DEAN - $652.90 (38 films, 141 rentals)
```

### Example 3: Location Analysis
```
User: Which location might need to be closed?

Orchestrator → AnalyticsAgent → get_store_performance()

Bot: Store Performance Comparison:

     Store 1 (Lethbridge, Canada)
     • Revenue: $33,726.77
     • Customers: 326
     • Revenue/Item: $7.36

     Store 2 (Woodridge, Australia)  
     • Revenue: $33,689.74
     • Customers: 273
     • Revenue/Item: $7.35

     Analysis: Both stores perform similarly. Neither shows
     clear underperformance requiring closure. Store 2 has
     fewer customers but similar revenue per inventory item.
```

---

## Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Query Accuracy | >95% | Correct SQL generated |
| Response Time | <3s | End-to-end latency |
| User Satisfaction | >4/5 | User ratings |
| Query Success Rate | >90% | Queries returning valid results |
| Coverage | >80% | Use cases implemented |

---

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| LLM generates invalid SQL | High | Medium | Query validation, safe defaults |
| Slow query performance | Medium | Medium | Query optimization, caching |
| LLM hallucination | High | Low | Ground responses in actual data |
| API rate limiting | Medium | Medium | Request queuing, caching |
| Complex queries fail | Medium | High | Fallback to simpler queries |

---

## Next Steps

1. **Set up development environment**
   - Install Python 3.11+
   - Install Microsoft Agent Framework
   - Configure database connection

2. **Implement Phase 1 prototype**
   - Create basic tool functions
   - Build single-agent chatbot
   - Test with sample queries

3. **Iterate based on feedback**
   - Test with real user queries
   - Refine SQL generation
   - Add missing use cases

---

## Appendix: Key SQL Queries Reference

### Revenue by Film (Yesterday)
```sql
SELECT f.title, SUM(p.amount) as revenue
FROM payment p
JOIN rental r ON p.rental_id = r.rental_id
JOIN inventory i ON r.inventory_id = i.inventory_id
JOIN film f ON i.film_id = f.film_id
WHERE DATE(p.payment_date) = CURRENT_DATE - 1
GROUP BY f.film_id, f.title
ORDER BY revenue DESC;
```

### Top Earning Actors
```sql
SELECT a.first_name || ' ' || a.last_name as actor, SUM(p.amount) as revenue
FROM actor a
JOIN film_actor fa ON a.actor_id = fa.actor_id
JOIN inventory i ON fa.film_id = i.film_id
JOIN rental r ON i.inventory_id = r.inventory_id
JOIN payment p ON r.rental_id = p.rental_id
GROUP BY a.actor_id, a.first_name, a.last_name
ORDER BY revenue DESC
LIMIT 10;
```

### Store Performance Comparison
```sql
SELECT s.store_id, 
       COUNT(DISTINCT r.rental_id) as rentals,
       SUM(p.amount) as revenue
FROM store s
JOIN inventory i ON s.store_id = i.store_id
JOIN rental r ON i.inventory_id = r.inventory_id
JOIN payment p ON r.rental_id = p.rental_id
GROUP BY s.store_id;
```
