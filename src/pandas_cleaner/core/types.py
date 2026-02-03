"""Core type definitions and protocols for PandasCleaner.

This module defines the fundamental types and protocols used throughout
the PandasCleaner library for data cleaning operations.
"""

from dataclasses import dataclass, field
from typing import Protocol, Union, Any, runtime_checkable
from enum import Enum

import polars as pl
import pandas as pd


# Type alias for DataFrames (supports both Polars and Pandas)
DataFrame = Union[pl.DataFrame, pd.DataFrame]


class Backend(str, Enum):
    """Supported computation backends."""
    POLARS = "polars"
    PANDAS = "pandas"


class MissingValueStrategy(str, Enum):
    """Strategies for handling missing values."""
    DROP = "drop"
    FILL_VALUE = "fill_value"
    FILL_MEAN = "fill_mean"
    FILL_MEDIAN = "fill_median"
    FILL_MODE = "fill_mode"


class DataType(str, Enum):
    """Supported data types for conversion."""
    INT = "int"
    FLOAT = "float"
    STRING = "string"
    DATETIME = "datetime"
    BOOLEAN = "boolean"


class AggregationFunction(str, Enum):
    """Supported aggregation functions for groupby operations."""
    MEAN = "mean"
    SUM = "sum"
    COUNT = "count"
    MIN = "min"
    MAX = "max"


@runtime_checkable
class CleaningOperation(Protocol):
    """Protocol that all cleaning operations must implement.

    This protocol defines the interface for any data cleaning operation
    that can be applied to a DataFrame and tracked in the cleaning history.
    """

    @property
    def name(self) -> str:
        """Human-readable name of the operation."""
        ...

    @property
    def operation_type(self) -> str:
        """Type identifier for serialization/code generation."""
        ...

    def execute(self, df: pl.DataFrame) -> pl.DataFrame:
        """Execute the cleaning operation on the DataFrame.

        Args:
            df: The input Polars DataFrame.

        Returns:
            The transformed Polars DataFrame.
        """
        ...

    def to_code(self, use_polars: bool = True) -> str:
        """Generate Python code for this operation.

        Args:
            use_polars: If True, generate Polars code; else Pandas code.

        Returns:
            Python code string that reproduces this operation.
        """
        ...

    def to_dict(self) -> dict[str, Any]:
        """Serialize the operation to a dictionary.

        Returns:
            Dictionary representation for session persistence.
        """
        ...


@dataclass
class CleaningStep:
    """A recorded cleaning step with metadata.

    Attributes:
        operation: The cleaning operation that was applied.
        timestamp: When the operation was applied (ISO format).
        success: Whether the operation succeeded.
        error: Error message if operation failed.
    """
    operation: CleaningOperation
    timestamp: str
    success: bool = True
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize the step to a dictionary."""
        return {
            "operation": self.operation.to_dict(),
            "timestamp": self.timestamp,
            "success": self.success,
            "error": self.error,
        }


@dataclass
class CleaningHistory:
    """Maintains the history of cleaning operations.

    Attributes:
        steps: List of cleaning steps applied in order.
    """
    steps: list[CleaningStep] = field(default_factory=list)

    def add(self, step: CleaningStep) -> None:
        """Add a step to the history."""
        self.steps.append(step)

    def clear(self) -> None:
        """Clear all history."""
        self.steps.clear()

    def to_code(self, use_polars: bool = True) -> str:
        """Generate Python code for all successful operations."""
        return "\n".join(
            step.operation.to_code(use_polars)
            for step in self.steps
            if step.success
        )

    def to_list(self) -> list[dict[str, Any]]:
        """Serialize history to a list of dictionaries."""
        return [step.to_dict() for step in self.steps]


# Supported file types for data loading
SUPPORTED_FILE_TYPES: dict[str, str] = {
    "csv": "CSV",
    "xlsx": "Excel",
    "xls": "Excel",
    "parquet": "Parquet",
}
