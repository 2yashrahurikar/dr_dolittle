# Medical Prep Platform - Backend API

FastAPI backend for the Medical Test Preparation Platform.

## Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) - Fast Python package installer

## Installation

### Using uv (Recommended)

1. **Install uv** (if not already installed):
   ```bash
   # macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # Or with pip
   pip install uv
   ```

2. **Install dependencies**:
   ```bash
   # Install in editable mode
   uv pip install -e .
   
   # Or with development dependencies
   uv pip install -e ".[dev]"
   ```

   uv will automatically create a virtual environment in `.venv/`.

3. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

## Running the Server

### Development

```bash
# Using uvicorn directly
uvicorn app.main:app --reload

# Or using uv run (no venv activation needed)
uv run uvicorn app.main:app --reload

# Or using make
make run
```

### Production

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Development

### Activating Virtual Environment

```bash
# With uv, you can use uv run instead of activating venv
# But if you need to activate:
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Running Tests

```bash
# Using pytest
pytest

# With coverage
pytest --cov=app --cov-report=html

# Or using make
make test
```

### Code Quality

```bash
# Format code
black app tests
# Or
make format

# Lint code
flake8 app tests
mypy app
# Or
make lint
```

## Project Structure

```
server/
├── app/
│   ├── api/          # API routes
│   ├── core/         # Core configuration
│   ├── models/       # Database models
│   ├── services/     # Business logic
│   ├── schemas/      # Pydantic schemas
│   ├── utils/        # Utilities
│   └── main.py       # FastAPI app
├── tests/            # Tests
├── pyproject.toml    # Project configuration (uv/pip)
└── requirements.txt  # Legacy requirements (for reference)
```

## Environment Variables

See `.env.example` for required environment variables.

## API Documentation

Once the server is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Using uv vs pip

**uv** is significantly faster than pip for installing dependencies. Key commands:

```bash
# Install package
uv pip install package-name

# Install in editable mode
uv pip install -e .

# Sync from pyproject.toml
uv pip sync

# Create venv
uv venv

# Run commands in venv (without activating)
uv run <command>
```

