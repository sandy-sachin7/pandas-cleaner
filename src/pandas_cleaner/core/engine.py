"""Cleaning Engine for PandasCleaner.

This module contains the CleaningEngine class that orchestrates
data cleaning operations and maintains history.
"""

from datetime import datetime
from typing import Any

import polars as pl
import pandas as pd

from pandas_cleaner.core.types import (
    Backend,
    CleaningOperation,
    CleaningStep,
    CleaningHistory,
)


class CleaningEngine:
    """Orchestrates cleaning operations with history tracking.

    The CleaningEngine is the main entry point for applying cleaning
    operations to DataFrames. It maintains a history of operations
    and can generate reproducible Python code.

    Attributes:
        backend: The computation backend (polars or pandas).
        history: The history of applied cleaning operations.

    Example:
        >>> engine = CleaningEngine()
        >>> df = pl.DataFrame({"a": [1, None, 3]})
        >>> op = HandleMissingValues(strategy=MissingValueStrategy.DROP)
        >>> df = engine.apply(op, df)
        >>> print(engine.generate_code())
    """

    def __init__(self, backend: Backend = Backend.POLARS) -> None:
        """Initialize the cleaning engine.

        Args:
            backend: The computation backend to use.
        """
        self.backend = backend
        self.history = CleaningHistory()
        self._current_df: pl.DataFrame | None = None
        self._original_df: pl.DataFrame | None = None

    @property
    def df(self) -> pl.DataFrame | None:
        """Get the current DataFrame."""
        return self._current_df

    @property
    def original_df(self) -> pl.DataFrame | None:
        """Get the original DataFrame."""
        return self._original_df

    def load(self, df: pl.DataFrame | pd.DataFrame) -> pl.DataFrame:
        """Load a DataFrame into the engine.

        Args:
            df: The DataFrame to load (Polars or Pandas).

        Returns:
            The loaded Polars DataFrame.
        """
        if isinstance(df, pd.DataFrame):
            df = pl.from_pandas(df)

        self._current_df = df.clone()
        self._original_df = df.clone()
        self.history.clear()

        return self._current_df

    def apply(self, operation: CleaningOperation, df: pl.DataFrame | None = None) -> pl.DataFrame:
        """Apply a cleaning operation to the DataFrame.

        Args:
            operation: The cleaning operation to apply.
            df: Optional DataFrame to use (defaults to current df).

        Returns:
            The transformed DataFrame.

        Raises:
            ValueError: If no DataFrame is loaded or provided.
        """
        if df is None:
            df = self._current_df

        if df is None:
            raise ValueError("No DataFrame loaded. Call load() first or provide a DataFrame.")

        timestamp = datetime.now().isoformat()

        try:
            result = operation.execute(df)
            self.history.add(CleaningStep(
                operation=operation,
                timestamp=timestamp,
                success=True,
            ))
            self._current_df = result
            return result
        except Exception as e:
            self.history.add(CleaningStep(
                operation=operation,
                timestamp=timestamp,
                success=False,
                error=str(e),
            ))
            raise

    def reset(self) -> pl.DataFrame | None:
        """Reset to the original DataFrame.

        Returns:
            The original DataFrame, or None if no data was loaded.
        """
        if self._original_df is not None:
            self._current_df = self._original_df.clone()
            self.history.clear()
        return self._current_df

    def generate_code(self, use_polars: bool | None = None) -> str:
        """Generate Python code for all applied operations.

        Args:
            use_polars: If True, generate Polars code; if False, Pandas.
                       Defaults to the engine's backend setting.

        Returns:
            Complete Python code string.
        """
        if use_polars is None:
            use_polars = self.backend == Backend.POLARS

        header = self._generate_code_header(use_polars)
        operations = self.history.to_code(use_polars)
        footer = self._generate_code_footer()

        return "\n\n".join([header, operations, footer])

    def _generate_code_header(self, use_polars: bool) -> str:
        """Generate the imports and setup code."""
        return """import pandas as pd
import polars as pl
import numpy as np

# Load your data file
df = pl.read_csv('your_file.csv')  # or read_parquet, read_excel, etc.
original_df = df.clone()
"""

    def _generate_code_footer(self) -> str:
        """Generate the footer code with helper notes."""
        return """# To reset to original data:
# df = original_df.clone()
"""

    def get_step_count(self) -> int:
        """Get the number of successful operations applied."""
        return sum(1 for step in self.history.steps if step.success)

    def get_history(self) -> list[dict[str, Any]]:
        """Get the history as a list of dictionaries."""
        return self.history.to_list()

    def to_pandas(self, df: pl.DataFrame | None = None) -> pd.DataFrame | None:
        """Convert the current DataFrame to Pandas.

        Args:
            df: Optional DataFrame to convert (defaults to current df).

        Returns:
            Pandas DataFrame or None.
        """
        if df is None:
            df = self._current_df
        return df.to_pandas() if df is not None else None

    def from_pandas(self, df: pd.DataFrame) -> pl.DataFrame:
        """Convert a Pandas DataFrame to Polars.

        Args:
            df: The Pandas DataFrame to convert.

        Returns:
            Polars DataFrame.
        """
        return pl.from_pandas(df)
