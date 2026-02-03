"""Excel loader for PandasCleaner."""

from pathlib import Path
from typing import BinaryIO

import pandas as pd
import polars as pl

from pandas_cleaner.loaders.base import BaseLoader


class ExcelLoader(BaseLoader):
    """Load Excel files into Polars DataFrames.

    Uses pandas as an intermediary since Polars doesn't directly
    support Excel file reading.
    """

    @property
    def file_extensions(self) -> list[str]:
        return ["xlsx", "xls"]

    @property
    def format_name(self) -> str:
        return "Excel"

    def load(
        self,
        file: BinaryIO | Path | str,
        sheet_name: str | int = 0,
    ) -> pl.DataFrame:
        """Load Excel data.

        Args:
            file: File-like object, Path, or string path.
            sheet_name: Name or index of sheet to load.

        Returns:
            Polars DataFrame with the loaded data.
        """
        try:
            pandas_df = pd.read_excel(file, sheet_name=sheet_name)
            return pl.from_pandas(pandas_df)
        except Exception as e:
            raise ValueError(f"Error loading Excel file: {e}") from e
