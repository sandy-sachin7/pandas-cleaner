"""Loaders module for PandasCleaner.

This module contains data loaders for various file formats.
"""

from pandas_cleaner.loaders.base import BaseLoader
from pandas_cleaner.loaders.csv_loader import CSVLoader
from pandas_cleaner.loaders.excel_loader import ExcelLoader
from pandas_cleaner.loaders.parquet_loader import ParquetLoader
from pandas_cleaner.loaders.registry import (
    LoaderRegistry,
    default_registry,
    load_dataframe,
)

__all__ = [
    "BaseLoader",
    "CSVLoader",
    "ExcelLoader",
    "ParquetLoader",
    "LoaderRegistry",
    "default_registry",
    "load_dataframe",
]
