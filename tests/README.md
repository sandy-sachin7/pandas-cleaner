# Tests Directory

This directory contains the test suite for PandasCleaner.

## Structure

```
tests/
├── conftest.py           # Shared fixtures and configuration
├── unit/                 # Unit tests (isolated module tests)
│   ├── test_types.py
│   ├── test_operations.py
│   ├── test_engine.py
│   ├── test_loaders.py
│   ├── test_session.py
│   └── test_exporters.py
├── integration/          # Integration tests (cross-module)
│   └── test_cleaning_workflow.py
└── e2e/                  # End-to-end tests
    └── test_streamlit_app.py
```

## Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov

# Run specific test file
uv run pytest tests/unit/test_operations.py

# Run tests by marker
uv run pytest -m unit
uv run pytest -m integration
```

## Test Markers

- `@pytest.mark.unit` - Unit tests
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.e2e` - End-to-end tests

## Coverage Goal

Target: **80%+ coverage** on core logic (core/, loaders/, session/, exporters/)
