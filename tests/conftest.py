"""Pytest configuration and shared fixtures for PandasCleaner tests."""

import pytest
import polars as pl
import pandas as pd
from pathlib import Path
from tempfile import NamedTemporaryFile

from pandas_cleaner.core import CleaningEngine
from pandas_cleaner.core.types import Backend
from pandas_cleaner.session import SessionManager


@pytest.fixture
def sample_df_polars():
    """Sample Polars DataFrame with various data types and nulls."""
    return pl.DataFrame({
        "name": ["Alice", "Bob", None, "David", "Eve"],
        "age": [25, None, 35, 40, 28],
        "salary": [50000.0, 60000.0, None, 80000.0, 55000.0],
        "department": ["HR", "Engineering", "Engineering", None, "HR"],
        "active": [True, True, False, True, None],
    })


@pytest.fixture
def sample_df_pandas(sample_df_polars):
    """Sample Pandas DataFrame (converted from Polars)."""
    return sample_df_polars.to_pandas()


@pytest.fixture
def clean_df_polars():
    """Clean Polars DataFrame with no nulls."""
    return pl.DataFrame({
        "name": ["Alice", "Bob", "Charlie"],
        "age": [25, 30, 35],
        "salary": [50000.0, 60000.0, 70000.0],
    })


@pytest.fixture
def cleaning_engine():
    """CleaningEngine instance with Polars backend."""
    return CleaningEngine(backend=Backend.POLARS)


@pytest.fixture
def session_manager(tmp_path):
    """SessionManager with temporary SQLite database."""
    from pandas_cleaner.session.storage import SQLiteStorage

    db_path = tmp_path / "test_sessions.db"
    storage = SQLiteStorage(db_path=db_path)
    return SessionManager(session_id="test_session", storage=storage)


@pytest.fixture
def temp_csv_file(sample_df_polars, tmp_path):
    """Temporary CSV file with sample data."""
    csv_path = tmp_path / "test_data.csv"
    sample_df_polars.write_csv(csv_path)
    return csv_path


@pytest.fixture
def temp_parquet_file(sample_df_polars, tmp_path):
    """Temporary Parquet file with sample data."""
    parquet_path = tmp_path / "test_data.parquet"
    sample_df_polars.write_parquet(parquet_path)
    return parquet_path


@pytest.fixture
def temp_excel_file(sample_df_pandas, tmp_path):
    """Temporary Excel file with sample data."""
    excel_path = tmp_path / "test_data.xlsx"
    sample_df_pandas.to_excel(excel_path, index=False)
    return excel_path


# Markers for test categories
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line("markers", "unit: mark test as a unit test")
    config.addinivalue_line("markers", "integration: mark test as an integration test")
    config.addinivalue_line("markers", "e2e: mark test as an end-to-end test")
