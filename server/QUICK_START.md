# Quick Start with uv

## Installation

1. **Install uv** (if not already installed):
   ```bash
   # macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # Or with pip
   pip install uv
   ```

2. **Navigate to server directory**:
   ```bash
   cd server
   ```

3. **Install dependencies**:
   ```bash
   # This creates .venv and installs all dependencies
   uv pip install -e .
   
   # Or with development dependencies
   uv pip install -e ".[dev]"
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run the server**:
   ```bash
   # Using uv run (no need to activate venv)
   uv run uvicorn app.main:app --reload
   
   # Or activate venv manually
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   uvicorn app.main:app --reload
   ```

## Using uv Commands

### Install Package
```bash
uv pip install package-name
```

### Install in Editable Mode
```bash
uv pip install -e .
```

### Run Commands Without Activating Venv
```bash
# Run uvicorn
uv run uvicorn app.main:app --reload

# Run pytest
uv run pytest

# Run any Python command
uv run python script.py
```

### Sync Dependencies
```bash
# Lock dependencies
uv lock

# Install from lock file
uv pip sync
```

### Create Virtual Environment
```bash
# Create venv
uv venv

# Activate venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

## Make Commands

For convenience, you can use Make:

```bash
# Install dependencies
make install        # Production
make dev-install    # With dev dependencies

# Run server
make run

# Run tests
make test

# Format code
make format

# Lint code
make lint
```

## VS Code Integration

The `.vscode/settings.json` is configured to use the `.venv` virtual environment created by uv.

If you need to select the interpreter manually:
1. Press `Cmd+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows/Linux)
2. Type "Python: Select Interpreter"
3. Choose `./server/.venv/bin/python`

