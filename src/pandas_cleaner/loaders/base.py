"""Base loader interface for PandasCleaner.

This module defines the abstract base for all data loaders.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO

import polars as pl


class BaseLoader(ABC):
    """Abstract base class for all data loaders.

    Subclasses must implement the `load` method to read data
    from a file-like object and return a Polars DataFrame.
    """

    @property
    @abstractmethod
    def file_extensions(self) -> list[str]:
        """List of supported file extensions (without dot)."""
        ...

    @property
    @abstractmethod
    def format_name(self) -> str:
        """Human-readable format name."""
        ...

    @abstractmethod
    def load(self, file: BinaryIO | Path | str) -> pl.DataFrame:
        """Load data from a file.

        Args:
            file: File-like object, Path, or string path.

        Returns:
            Polars DataFrame with the loaded data.

        Raises:
            ValueError: If the file cannot be loaded.
        """
        ...

    def can_load(self, filename: str) -> bool:
        """Check if this loader can handle the given filename.

        Args:
            filename: The filename to check.

        Returns:
            True if this loader supports the file extension.
        """
        ext = Path(filename).suffix[1:].lower()
        return ext in self.file_extensions
