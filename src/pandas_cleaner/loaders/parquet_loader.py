"""Parquet loader for PandasCleaner."""

from pathlib import Path
from typing import BinaryIO

import polars as pl

from pandas_cleaner.loaders.base import BaseLoader


class ParquetLoader(BaseLoader):
    """Load Parquet files into Polars DataFrames."""

    @property
    def file_extensions(self) -> list[str]:
        return ["parquet"]

    @property
    def format_name(self) -> str:
        return "Parquet"

    def load(self, file: BinaryIO | Path | str) -> pl.DataFrame:
        """Load Parquet data.

        Args:
            file: File-like object, Path, or string path.

        Returns:
            Polars DataFrame with the loaded data.
        """
        try:
            return pl.read_parquet(file)
        except Exception as e:
            raise ValueError(f"Error loading Parquet file: {e}") from e
