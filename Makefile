.PHONY: help install lint typecheck test clean all format-check format

VENV = .venv
DIRS = src/

# Default target
help:
	@echo "Available targets:"
	@echo "  install    - Install dependencies"
	@echo "  lint       - Run ruff linter"
	@echo "  typecheck  - Run mypy type checker"
# @echo "  test       - Run pytest unit tests"
	@echo "  format-check - Check formatting with ruff"
	@echo "  format     - Format code with ruff"
	@echo "  all        - Run lint, typecheck, and test"
	@echo "  clean      - Clean up cache files"
	@echo "  full-clean - Clean up cache files and remove venv"

$(VENV):
	uv sync

setup: $(VENV)

install:
	uv tool install --reinstall .

# Linting with ruff
lint:
	uv run ruff check $(DIRS)

# Type checking with mypy
typecheck:
	uv pip install .
	uv run --no-editable mypy $(DIRS) || true
	uv sync

# Unit testing with pytest
# test:
# 	uv run pytest tests/ -v

format-check:
	uv run ruff format --check $(DIRS)

format:
	uv run ruff format $(DIRS)

# Run all checks
all: lint typecheck format-check

# Clean up cache files
clean:
	@echo "Cleaning up cache files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name ".DS_Store" -exec rm -rf {} + 2>/dev/null || true
	@echo "Cleanup completed!"

full-clean: clean
	rm -rf $(VENV)
