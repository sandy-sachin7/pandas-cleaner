"""Unit tests for core.operations module."""

import pytest
import polars as pl

from pandas_cleaner.core.operations import (
    HandleMissingValues,
    FilterOperation,
    GroupByOperation,
    DataTypeConversion,
)
from pandas_cleaner.core.types import (
    MissingValueStrategy,
    AggregationFunction,
    DataType,
)


@pytest.mark.unit
class TestHandleMissingValues:
    """Tests for HandleMissingValues operation."""

    def test_drop_strategy(self, sample_df_polars):
        """Test drop null values strategy."""
        op = HandleMissingValues(strategy=MissingValueStrategy.DROP)
        result = op.execute(sample_df_polars)

        # Should only keep rows with no nulls
        assert result.shape[0] == 1  # Only Alice
        assert result.null_count().to_numpy().sum() == 0

    def test_fill_value_strategy(self, sample_df_polars):
        """Test fill with specific value strategy."""
        op = HandleMissingValues(
            strategy=MissingValueStrategy.FILL_VALUE,
            fill_value=0,
        )
        result = op.execute(sample_df_polars)

        # All nulls should be filled with 0
        assert result["age"].null_count() == 0
        assert result["age"][1] == 0  # Bob's age was None

    def test_fill_mean_strategy(self, sample_df_polars):
        """Test fill with mean strategy."""
        op = HandleMissingValues(strategy=MissingValueStrategy.FILL_MEAN)
        result = op.execute(sample_df_polars)

        # Numeric columns should have no nulls
        assert result["age"].null_count() == 0
        assert result["salary"].null_count() == 0

        # Mean should be calculated correctly (age: (25+35+40+28)/4 = 32)
        assert result["age"][1] == 32

    def test_fill_median_strategy(self, sample_df_polars):
        """Test fill with median strategy."""
        op = HandleMissingValues(strategy=MissingValueStrategy.FILL_MEDIAN)
        result = op.execute(sample_df_polars)

        # Numeric columns should have no nulls
        assert result["age"].null_count() == 0
        # Median of [25, 35, 40, 28] = 31.5
        assert result["age"][1] == 31.5

    def test_fill_mode_strategy(self, sample_df_polars):
        """Test fill with mode strategy."""
        op = HandleMissingValues(strategy=MissingValueStrategy.FILL_MODE)
        result = op.execute(sample_df_polars)

        # All columns should be filled
        assert result.null_count().to_numpy().sum() == 0

    def test_to_code_polars(self):
        """Test code generation for Polars."""
        op = HandleMissingValues(strategy=MissingValueStrategy.DROP)
        code = op.to_code(use_polars=True)

        assert "df.drop_nulls()" in code
        assert "# Handle missing values" in code

    def test_to_code_pandas(self):
        """Test code generation for Pandas."""
        op = HandleMissingValues(strategy=MissingValueStrategy.DROP)
        code = op.to_code(use_polars=False)

        assert "df.dropna()" in code

    def test_to_dict(self, ):
        """Test serialization to dictionary."""
        op = HandleMissingValues(
            strategy=MissingValueStrategy.FILL_VALUE,
            fill_value=42,
        )
        result = op.to_dict()

        assert result["type"] == "missing_values"
        assert result["strategy"] == "fill_value"
        assert result["value"] == 42


@pytest.mark.unit
class TestGroupByOperation:
    """Tests for GroupByOperation."""

    def test_group_by_mean(self, sample_df_polars):
        """Test group by with mean aggregation."""
        op = GroupByOperation(
            group_columns=["department"],
            agg_func=AggregationFunction.MEAN,
        )
        result = op.execute(sample_df_polars)

        # Should group by department and compute mean
        assert result.shape[0] <= sample_df_polars.shape[0]
        assert "department" in result.columns

    def test_group_by_sum(self, clean_df_polars):
        """Test group by with sum aggregation."""
        df = clean_df_polars.with_columns(
            pl.lit("A").alias("category")
        )

        op = GroupByOperation(
            group_columns=["category"],
            agg_func=AggregationFunction.SUM,
        )
        result = op.execute(df)

        # Should sum numeric columns
        assert result.shape[0] == 1  # One category
        assert result["salary"][0] == 180000.0  # Sum of salaries

    def test_to_code(self):
        """Test code generation for group by."""
        op = GroupByOperation(
            group_columns=["category"],
            agg_func=AggregationFunction.MEAN,
        )
        code = op.to_code(use_polars=True)

        assert "group_by" in code
        assert "mean" in code


@pytest.mark.unit
class TestDataTypeConversion:
    """Tests for DataTypeConversion."""

    def test_convert_to_int(self):
        """Test converting to int type."""
        df = pl.DataFrame({"a": ["1", "2", "3"]})
        op = DataTypeConversion(column="a", target_type=DataType.INT)
        result = op.execute(df)

        assert result["a"].dtype == pl.Int64

    def test_convert_to_float(self):
        """Test converting to float type."""
        df = pl.DataFrame({"a": ["1.5", "2.5", "3.5"]})
        op = DataTypeConversion(column="a", target_type=DataType.FLOAT)
        result = op.execute(df)

        assert result["a"].dtype == pl.Float64

    def test_convert_to_string(self):
        """Test converting to string type."""
        df = pl.DataFrame({"a": [1, 2, 3]})
        op = DataTypeConversion(column="a", target_type=DataType.STRING)
        result = op.execute(df)

        assert result["a"].dtype == pl.Utf8

    def test_to_dict(self):
        """Test serialization."""
        op = DataTypeConversion(column="age", target_type=DataType.INT)
        result = op.to_dict()

        assert result["type"] == "data_type_conversion"
        assert result["column"] == "age"
        assert result["target_type"] == "int"
