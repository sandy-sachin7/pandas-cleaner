"""Unit tests for core.engine module."""

import pytest
import polars as pl

from pandas_cleaner.core import CleaningEngine, Backend, HandleMissingValues, MissingValueStrategy


@pytest.mark.unit
class TestCleaningEngine:
    """Tests for CleaningEngine."""

    def test_initialization(self):
        """Test engine initialization."""
        engine = CleaningEngine()
        assert engine.backend == Backend.POLARS
        assert len(engine.history.steps) == 0

    def test_initialization_with_backend(self):
        """Test engine initialization with specific backend."""
        engine = CleaningEngine(backend=Backend.PANDAS)
        assert engine.backend == Backend.PANDAS

    def test_load_polars_dataframe(self, sample_df_polars):
        """Test loading a Polars DataFrame."""
        engine = CleaningEngine()
        result = engine.load(sample_df_polars)

        assert result is not None
        assert result.shape == sample_df_polars.shape
        assert engine.original_df is not None

    def test_load_pandas_dataframe(self, sample_df_pandas):
        """Test loading a Pandas DataFrame (auto-converted)."""
        engine = CleaningEngine()
        result = engine.load(sample_df_pandas)

        assert isinstance(result, pl.DataFrame)
        assert result.shape[0] == sample_df_pandas.shape[0]

    def test_apply_operation(self, cleaning_engine, sample_df_polars):
        """Test applying an operation."""
        cleaning_engine.load(sample_df_polars)

        op = HandleMissingValues(strategy=MissingValueStrategy.DROP)
        result = cleaning_engine.apply(op)

        assert result.shape[0] < sample_df_polars.shape[0]
        assert cleaning_engine.get_step_count() == 1

    def test_apply_without_loading_raises_error(self, cleaning_engine):
        """Test that applying without loading raises error."""
        op = HandleMissingValues(strategy=MissingValueStrategy.DROP)

        with pytest.raises(ValueError, match="No DataFrame loaded"):
            cleaning_engine.apply(op)

    def test_history_tracking(self, cleaning_engine, sample_df_polars):
        """Test that operations are tracked in history."""
        cleaning_engine.load(sample_df_polars)

        op1 = HandleMissingValues(strategy=MissingValueStrategy.DROP)
        op2 = HandleMissingValues(strategy=MissingValueStrategy.FILL_MEAN)

        cleaning_engine.apply(op1)
        cleaning_engine.apply(op2)

        assert cleaning_engine.get_step_count() == 2
        history = cleaning_engine.get_history()
        assert len(history) == 2

    def test_reset(self, cleaning_engine, sample_df_polars):
        """Test resetting to original DataFrame."""
        cleaning_engine.load(sample_df_polars)
        original_shape = cleaning_engine.df.shape

        op = HandleMissingValues(strategy=MissingValueStrategy.DROP)
        cleaning_engine.apply(op)

        # Shape should change after operation
        assert cleaning_engine.df.shape != original_shape

        # Reset should restore original
        cleaning_engine.reset()
        assert cleaning_engine.df.shape == original_shape
        assert cleaning_engine.get_step_count() == 0

    def test_generate_code(self, cleaning_engine, sample_df_polars):
        """Test code generation."""
        cleaning_engine.load(sample_df_polars)

        op = HandleMissingValues(strategy=MissingValueStrategy.DROP)
        cleaning_engine.apply(op)

        code = cleaning_engine.generate_code(use_polars=True)

        assert "import polars as pl" in code
        assert "drop_nulls" in code
        assert "read_csv" in code

    def test_generate_code_pandas(self, cleaning_engine, sample_df_polars):
        """Test Pandas code generation."""
        cleaning_engine.load(sample_df_polars)

        op = HandleMissingValues(strategy=MissingValueStrategy.DROP)
        cleaning_engine.apply(op)

        code = cleaning_engine.generate_code(use_polars=False)

        assert "import pandas as pd" in code
        assert "dropna" in code

    def test_to_pandas_conversion(self, cleaning_engine, sample_df_polars):
        """Test converting current DF to Pandas."""
        cleaning_engine.load(sample_df_polars)

        result = cleaning_engine.to_pandas()

        assert result is not None
        import pandas as pd
        assert isinstance(result, pd.DataFrame)

    def test_from_pandas_conversion(self, cleaning_engine, sample_df_pandas):
        """Test converting from Pandas to Polars."""
        result = cleaning_engine.from_pandas(sample_df_pandas)

        assert isinstance(result, pl.DataFrame)
        assert result.shape[0] == sample_df_pandas.shape[0]
