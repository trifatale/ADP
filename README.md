# Sakila Database Chatbot

A multi-agent chatbot using natural language to query the Sakila DVD rental database.

## Quickstart

### Prerequisites
- Python 3.10+
- Docker & Docker Compose

### Installation
1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -e ".[dev]"
   ```
4. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

### Development Environment
Start the database and application:
```bash
docker-compose up -d
```

### Running Tests
```bash
pytest
```

## Project Structure
- `src/sakila/`: Main application code
- `tests/`: Test suite
- `scripts/`: Initialization and utility scripts
- `ui/`: User interface components
