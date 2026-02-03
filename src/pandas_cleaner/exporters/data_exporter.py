"""Data exporter for PandasCleaner.

This module provides functionality to export DataFrames to various formats.
"""

from pathlib import Path
from typing import BinaryIO

import polars as pl
import pandas as pd


class DataExporter:
    """Export DataFrames to various formats.

    Supports exporting to CSV, Parquet, and Excel formats.

    Example:
        >>> exporter = DataExporter()
        >>> exporter.to_csv(df, "output.csv")
    """

    def to_csv(
        self,
        df: pl.DataFrame | pd.DataFrame,
        path: str | Path | BinaryIO,
        **kwargs,
    ) -> None:
        """Export DataFrame to CSV.

        Args:
            df: The DataFrame to export.
            path: Output path or file-like object.
            **kwargs: Additional arguments passed to write_csv/to_csv.
        """
        if isinstance(df, pd.DataFrame):
            df = pl.from_pandas(df)
        df.write_csv(path, **kwargs)

    def to_parquet(
        self,
        df: pl.DataFrame | pd.DataFrame,
        path: str | Path | BinaryIO,
        **kwargs,
    ) -> None:
        """Export DataFrame to Parquet.

        Args:
            df: The DataFrame to export.
            path: Output path or file-like object.
            **kwargs: Additional arguments passed to write_parquet.
        """
        if isinstance(df, pd.DataFrame):
            df = pl.from_pandas(df)
        df.write_parquet(path, **kwargs)

    def to_excel(
        self,
        df: pl.DataFrame | pd.DataFrame,
        path: str | Path,
        sheet_name: str = "Sheet1",
        **kwargs,
    ) -> None:
        """Export DataFrame to Excel.

        Args:
            df: The DataFrame to export.
            path: Output path.
            sheet_name: Name of the worksheet.
            **kwargs: Additional arguments passed to to_excel.
        """
        if isinstance(df, pl.DataFrame):
            df = df.to_pandas()
        df.to_excel(path, sheet_name=sheet_name, index=False, **kwargs)


# Default exporter instance
default_exporter = DataExporter()


def export_to_csv(df: pl.DataFrame | pd.DataFrame, path: str | Path) -> None:
    """Export DataFrame to CSV using default exporter."""
    default_exporter.to_csv(df, path)


def export_to_parquet(df: pl.DataFrame | pd.DataFrame, path: str | Path) -> None:
    """Export DataFrame to Parquet using default exporter."""
    default_exporter.to_parquet(df, path)


def export_to_excel(df: pl.DataFrame | pd.DataFrame, path: str | Path) -> None:
    """Export DataFrame to Excel using default exporter."""
    default_exporter.to_excel(df, path)
