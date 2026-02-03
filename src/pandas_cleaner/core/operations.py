"""Cleaning operations for PandasCleaner.

This module contains concrete implementations of cleaning operations
that implement the CleaningOperation protocol.
"""

from dataclasses import dataclass
from typing import Any

import polars as pl

from pandas_cleaner.core.types import (
    MissingValueStrategy,
    DataType,
    AggregationFunction,
)


@dataclass
class HandleMissingValues:
    """Handle missing values in a DataFrame.

    Attributes:
        strategy: The strategy to use for handling missing values.
        fill_value: Value to fill nulls with (for FILL_VALUE strategy).
        columns: Specific columns to apply to (None = all columns).
    """
    strategy: MissingValueStrategy
    fill_value: int | float | str | None = None
    columns: list[str] | None = None

    @property
    def name(self) -> str:
        return f"Handle Missing Values ({self.strategy.value})"

    @property
    def operation_type(self) -> str:
        return "missing_values"

    def execute(self, df: pl.DataFrame) -> pl.DataFrame:
        """Execute the missing values handling operation."""
        if self.strategy == MissingValueStrategy.DROP:
            return df.drop_nulls(subset=self.columns)

        if self.strategy == MissingValueStrategy.FILL_VALUE and self.fill_value is not None:
            if self.columns:
                return df.with_columns([
                    pl.col(col).fill_null(self.fill_value)
                    for col in self.columns
                ])
            return df.fill_null(self.fill_value)

        # Get numeric and non-numeric columns
        numeric_dtypes = [pl.Float32, pl.Float64, pl.Int32, pl.Int64]
        target_cols = self.columns or df.columns
        numeric_cols = [col for col in target_cols if df[col].dtype in numeric_dtypes]
        non_numeric_cols = [col for col in target_cols if col not in numeric_cols]

        if self.strategy == MissingValueStrategy.FILL_MEAN:
            for col in numeric_cols:
                df = df.with_columns(pl.col(col).fill_null(pl.col(col).mean()))
        elif self.strategy == MissingValueStrategy.FILL_MEDIAN:
            for col in numeric_cols:
                df = df.with_columns(pl.col(col).fill_null(pl.col(col).median()))
        elif self.strategy == MissingValueStrategy.FILL_MODE:
            for col in numeric_cols:
                mode_val = df.select(pl.col(col).mode().first()).item()
                df = df.with_columns(pl.col(col).fill_null(mode_val if mode_val is not None else 0))
            for col in non_numeric_cols:
                mode_val = df.select(pl.col(col).mode().first()).item()
                df = df.with_columns(pl.col(col).fill_null(mode_val if mode_val is not None else ""))

        return df

    def to_code(self, use_polars: bool = True) -> str:
        """Generate Python code for this operation."""
        lines = [f"# Handle missing values using {self.strategy.value}"]

        if self.strategy == MissingValueStrategy.DROP:
            if use_polars:
                cols = f"subset={self.columns}" if self.columns else ""
                lines.append(f"df = df.drop_nulls({cols})")
            else:
                cols = f"subset={self.columns}" if self.columns else ""
                lines.append(f"df = df.dropna({cols})")
        elif self.strategy == MissingValueStrategy.FILL_VALUE:
            if use_polars:
                lines.append(f"df = df.fill_null({self.fill_value!r})")
            else:
                lines.append(f"df = df.fillna({self.fill_value!r})")
        elif self.strategy in (MissingValueStrategy.FILL_MEAN, MissingValueStrategy.FILL_MEDIAN):
            method = self.strategy.value.split("_")[1]
            if use_polars:
                lines.append("numeric_cols = [col for col in df.columns if df[col].dtype in [pl.Float32, pl.Float64, pl.Int32, pl.Int64]]")
                lines.append("for col in numeric_cols:")
                lines.append(f"    df = df.with_columns(pl.col(col).fill_null(pl.col(col).{method}()))")
            else:
                lines.append("numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns")
                lines.append(f"df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].{method}())")

        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "type": self.operation_type,
            "strategy": self.strategy.value,
            "value": self.fill_value,
            "columns": self.columns,
        }


@dataclass
class FilterOperation:
    """Filter rows based on a query expression.

    Attributes:
        query: The filter query string.
    """
    query: str

    @property
    def name(self) -> str:
        return f"Filter: {self.query[:50]}..."

    @property
    def operation_type(self) -> str:
        return "filter"

    def execute(self, df: pl.DataFrame) -> pl.DataFrame:
        """Execute the filter operation."""
        # Convert pandas-style query to Polars expression
        query = self.query.replace("==", "=")
        return df.filter(pl.Expr.deserialize(query, format="json"))

    def to_code(self, use_polars: bool = True) -> str:
        """Generate Python code for this operation."""
        escaped = self.query.replace("'", "\\'").replace('"', '\\"')
        lines = ["# Apply filter"]
        if use_polars:
            lines.append(f"query = '{escaped}'.replace('==', '=')")
            lines.append("df = df.filter(pl.expr(query))")
        else:
            lines.append(f"df = df.query('{escaped}')")
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "type": self.operation_type,
            "query": self.query,
        }


@dataclass
class GroupByOperation:
    """Group by and aggregate operation.

    Attributes:
        group_columns: Columns to group by.
        agg_func: Aggregation function to apply.
        value_columns: Columns to aggregate (None = all numeric).
    """
    group_columns: list[str]
    agg_func: AggregationFunction
    value_columns: list[str] | None = None

    @property
    def name(self) -> str:
        cols = ", ".join(self.group_columns)
        return f"Group by [{cols}] with {self.agg_func.value}"

    @property
    def operation_type(self) -> str:
        return "group_by"

    def execute(self, df: pl.DataFrame) -> pl.DataFrame:
        """Execute the group by operation."""
        if not self.group_columns:
            return df

        # Get numeric columns for aggregation
        numeric_dtypes = [pl.Float32, pl.Float64, pl.Int32, pl.Int64]
        if self.value_columns:
            numeric_cols = [col for col in self.value_columns if df[col].dtype in numeric_dtypes]
        else:
            numeric_cols = [
                col for col in df.columns
                if df[col].dtype in numeric_dtypes and col not in self.group_columns
            ]

        if not numeric_cols:
            return df

        # Map aggregation function
        agg_map = {
            AggregationFunction.MEAN: "mean",
            AggregationFunction.SUM: "sum",
            AggregationFunction.COUNT: "count",
            AggregationFunction.MIN: "min",
            AggregationFunction.MAX: "max",
        }

        # Create aggregation expressions
        agg_method = agg_map[self.agg_func]
        agg_exprs = [
            getattr(pl.col(col), agg_method)().alias(col)
            for col in numeric_cols
        ]

        return df.group_by(self.group_columns).agg(agg_exprs)

    def to_code(self, use_polars: bool = True) -> str:
        """Generate Python code for this operation."""
        cols = ", ".join(f"'{col}'" for col in self.group_columns)
        lines = ["# Group by operation"]

        if use_polars:
            lines.append("numeric_dtypes = [pl.Float32, pl.Float64, pl.Int32, pl.Int64]")
            lines.append(f"numeric_cols = [col for col in df.columns if df[col].dtype in numeric_dtypes and col not in [{cols}]]")
            lines.append(f"agg_exprs = [pl.col(col).{self.agg_func.value}().alias(col) for col in numeric_cols]")
            lines.append(f"df = df.group_by([{cols}]).agg(agg_exprs)")
        else:
            lines.append("numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns")
            lines.append(f"agg_cols = [col for col in numeric_cols if col not in [{cols}]]")
            lines.append(f"agg_dict = {{col: '{self.agg_func.value}' for col in agg_cols}}")
            lines.append(f"df = df.groupby([{cols}]).agg(agg_dict).reset_index()")

        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "type": self.operation_type,
            "columns": self.group_columns,
            "agg_func": self.agg_func.value,
            "value_columns": self.value_columns,
        }


@dataclass
class DataTypeConversion:
    """Convert column data types.

    Attributes:
        column: Column to convert.
        target_type: Target data type.
    """
    column: str
    target_type: DataType

    @property
    def name(self) -> str:
        return f"Convert {self.column} to {self.target_type.value}"

    @property
    def operation_type(self) -> str:
        return "data_type_conversion"

    def execute(self, df: pl.DataFrame) -> pl.DataFrame:
        """Execute the type conversion."""
        type_map = {
            DataType.INT: pl.Int64,
            DataType.FLOAT: pl.Float64,
            DataType.STRING: pl.Utf8,
            DataType.BOOLEAN: pl.Boolean,
        }

        if self.target_type == DataType.DATETIME:
            return df.with_columns(pl.col(self.column).str.strptime(pl.Datetime, strict=False))

        target = type_map.get(self.target_type)
        if target:
            return df.with_columns(pl.col(self.column).cast(target, strict=False))

        return df

    def to_code(self, use_polars: bool = True) -> str:
        """Generate Python code for this operation."""
        lines = [f"# Convert '{self.column}' to {self.target_type.value}"]

        polars_types = {
            DataType.INT: "pl.Int64",
            DataType.FLOAT: "pl.Float64",
            DataType.STRING: "pl.Utf8",
            DataType.BOOLEAN: "pl.Boolean",
        }

        if use_polars:
            if self.target_type == DataType.DATETIME:
                lines.append(f"df = df.with_columns(pl.col('{self.column}').str.strptime(pl.Datetime, strict=False))")
            else:
                lines.append(f"df = df.with_columns(pl.col('{self.column}').cast({polars_types[self.target_type]}, strict=False))")
        else:
            pandas_methods = {
                DataType.INT: f"pd.to_numeric(df['{self.column}'], errors='coerce').astype('Int64')",
                DataType.FLOAT: f"pd.to_numeric(df['{self.column}'], errors='coerce')",
                DataType.STRING: f"df['{self.column}'].astype(str)",
                DataType.DATETIME: f"pd.to_datetime(df['{self.column}'], errors='coerce')",
                DataType.BOOLEAN: f"df['{self.column}'].astype(bool)",
            }
            lines.append(f"df['{self.column}'] = {pandas_methods[self.target_type]}")

        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "type": self.operation_type,
            "column": self.column,
            "target_type": self.target_type.value,
        }
