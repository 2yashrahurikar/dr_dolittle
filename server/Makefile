.PHONY: help install dev-install run test lint format clean

help:
	@echo "Available commands:"
	@echo "  make install      - Install production dependencies"
	@echo "  make dev-install  - Install development dependencies"
	@echo "  make run          - Run the development server"
	@echo "  make test         - Run tests"
	@echo "  make lint         - Run linters"
	@echo "  make format       - Format code"
	@echo "  make clean        - Clean cache and temporary files"

install:
	uv pip install -e .

dev-install:
	uv pip install -e ".[dev]"

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload

test:
	pytest

lint:
	flake8 app tests
	mypy app

format:
	black app tests

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} +
	find . -type d -name ".pytest_cache" -exec rm -r {} +
	find . -type d -name ".mypy_cache" -exec rm -r {} +

