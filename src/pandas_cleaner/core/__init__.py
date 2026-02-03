"""Core module for PandasCleaner.

This module contains the core abstractions and types for the data cleaning engine.
"""

from pandas_cleaner.core.types import (
    DataFrame,
    Backend,
    MissingValueStrategy,
    DataType,
    AggregationFunction,
    CleaningOperation,
    CleaningStep,
    CleaningHistory,
    SUPPORTED_FILE_TYPES,
)
from pandas_cleaner.core.engine import CleaningEngine
from pandas_cleaner.core.operations import (
    HandleMissingValues,
    FilterOperation,
    GroupByOperation,
    DataTypeConversion,
)

__all__ = [
    # Types
    "DataFrame",
    "Backend",
    "MissingValueStrategy",
    "DataType",
    "AggregationFunction",
    "CleaningOperation",
    "CleaningStep",
    "CleaningHistory",
    "SUPPORTED_FILE_TYPES",
    # Engine
    "CleaningEngine",
    # Operations
    "HandleMissingValues",
    "FilterOperation",
    "GroupByOperation",
    "DataTypeConversion",
]
