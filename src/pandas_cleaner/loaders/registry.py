"""Loader registry for PandasCleaner.

This module provides a registry for discovering and selecting
the appropriate loader for a given file type.
"""

from pathlib import Path
from typing import BinaryIO

import polars as pl

from pandas_cleaner.loaders.base import BaseLoader
from pandas_cleaner.loaders.csv_loader import CSVLoader
from pandas_cleaner.loaders.excel_loader import ExcelLoader
from pandas_cleaner.loaders.parquet_loader import ParquetLoader


class LoaderRegistry:
    """Registry for data file loaders.

    Manages registered loaders and selects the appropriate one
    based on file extension.

    Example:
        >>> registry = LoaderRegistry()
        >>> df = registry.load("data.csv")
    """

    def __init__(self) -> None:
        """Initialize with default loaders."""
        self._loaders: list[BaseLoader] = []
        self._register_defaults()

    def _register_defaults(self) -> None:
        """Register the built-in loaders."""
        self.register(CSVLoader())
        self.register(ExcelLoader())
        self.register(ParquetLoader())

    def register(self, loader: BaseLoader) -> None:
        """Register a new loader.

        Args:
            loader: The loader instance to register.
        """
        self._loaders.append(loader)

    def get_loader(self, filename: str) -> BaseLoader | None:
        """Get the appropriate loader for a file.

        Args:
            filename: The filename to find a loader for.

        Returns:
            The matching loader, or None if no loader supports the format.
        """
        for loader in self._loaders:
            if loader.can_load(filename):
                return loader
        return None

    def load(self, file: BinaryIO | Path | str, filename: str | None = None) -> pl.DataFrame:
        """Load a file using the appropriate loader.

        Args:
            file: File-like object, Path, or string path.
            filename: Optional filename for type detection (required for BinaryIO).

        Returns:
            Polars DataFrame with the loaded data.

        Raises:
            ValueError: If no loader supports the file format.
        """
        if filename is None:
            if isinstance(file, (Path, str)):
                filename = str(file)
            else:
                raise ValueError("filename is required for file-like objects")

        loader = self.get_loader(filename)
        if loader is None:
            ext = Path(filename).suffix[1:].lower()
            supported = ", ".join(self.supported_extensions)
            raise ValueError(f"Unsupported file format: {ext}. Supported: {supported}")

        return loader.load(file)

    @property
    def supported_extensions(self) -> list[str]:
        """Get all supported file extensions."""
        extensions = []
        for loader in self._loaders:
            extensions.extend(loader.file_extensions)
        return extensions

    @property
    def supported_formats(self) -> dict[str, str]:
        """Get mapping of extensions to format names."""
        formats = {}
        for loader in self._loaders:
            for ext in loader.file_extensions:
                formats[ext] = loader.format_name
        return formats


# Global registry instance
default_registry = LoaderRegistry()


def load_dataframe(file: BinaryIO | Path | str, filename: str | None = None) -> pl.DataFrame:
    """Load a DataFrame from a file using the default registry.

    Args:
        file: File-like object, Path, or string path.
        filename: Optional filename for type detection.

    Returns:
        Polars DataFrame with the loaded data.
    """
    return default_registry.load(file, filename)
