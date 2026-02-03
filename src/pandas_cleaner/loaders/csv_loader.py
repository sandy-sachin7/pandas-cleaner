"""CSV loader for PandasCleaner."""

from pathlib import Path
from typing import BinaryIO

import polars as pl

from pandas_cleaner.loaders.base import BaseLoader


class CSVLoader(BaseLoader):
    """Load CSV files into Polars DataFrames."""

    @property
    def file_extensions(self) -> list[str]:
        return ["csv"]

    @property
    def format_name(self) -> str:
        return "CSV"

    def load(self, file: BinaryIO | Path | str) -> pl.DataFrame:
        """Load CSV data.

        Args:
            file: File-like object, Path, or string path.

        Returns:
            Polars DataFrame with the loaded data.
        """
        try:
            return pl.read_csv(file)
        except Exception as e:
            raise ValueError(f"Error loading CSV file: {e}") from e
