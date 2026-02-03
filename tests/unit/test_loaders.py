"""Unit tests for loaders module."""

import pytest
import polars as pl

from pandas_cleaner.loaders import (
    CSVLoader,
    ExcelLoader,
    ParquetLoader,
    LoaderRegistry,
    load_dataframe,
)


@pytest.mark.unit
class TestCSVLoader:
    """Tests for CSVLoader."""

    def test_file_extensions(self):
        """Test supported file extensions."""
        loader = CSVLoader()
        assert "csv" in loader.file_extensions
        assert loader.format_name == "CSV"

    def test_can_load_csv(self):
        """Test can_load method."""
        loader = CSVLoader()
        assert loader.can_load("data.csv")
        assert not loader.can_load("data.xlsx")

    def test_load_csv(self, temp_csv_file):
        """Test loading CSV file."""
        loader = CSVLoader()
        df = loader.load(temp_csv_file)

        assert isinstance(df, pl.DataFrame)
        assert df.shape[0] == 5
        assert "name" in df.columns


@pytest.mark.unit
class TestExcelLoader:
    """Tests for ExcelLoader."""

    def test_file_extensions(self):
        """Test supported file extensions."""
        loader = ExcelLoader()
        assert "xlsx" in loader.file_extensions
        assert "xls" in loader.file_extensions
        assert loader.format_name == "Excel"

    def test_can_load_excel(self):
        """Test can_load method."""
        loader = ExcelLoader()
        assert loader.can_load("data.xlsx")
        assert loader.can_load("data.xls")
        assert not loader.can_load("data.csv")

    def test_load_excel(self, temp_excel_file):
        """Test loading Excel file."""
        loader = ExcelLoader()
        df = loader.load(temp_excel_file)

        assert isinstance(df, pl.DataFrame)
        assert df.shape[0] == 5


@pytest.mark.unit
class TestParquetLoader:
    """Tests for ParquetLoader."""

    def test_file_extensions(self):
        """Test supported file extensions."""
        loader = ParquetLoader()
        assert "parquet" in loader.file_extensions
        assert loader.format_name == "Parquet"

    def test_load_parquet(self, temp_parquet_file):
        """Test loading Parquet file."""
        loader = ParquetLoader()
        df = loader.load(temp_parquet_file)

        assert isinstance(df, pl.DataFrame)
        assert df.shape[0] == 5


@pytest.mark.unit
class TestLoaderRegistry:
    """Tests for LoaderRegistry."""

    def test_default_registry_has_loaders(self):
        """Test that default registry has all loaders."""
        registry = LoaderRegistry()

        extensions = registry.supported_extensions
        assert "csv" in extensions
        assert "xlsx" in extensions
        assert "parquet" in extensions

    def test_get_loader_csv(self):
        """Test getting loader for CSV."""
        registry = LoaderRegistry()
        loader = registry.get_loader("data.csv")

        assert loader is not None
        assert isinstance(loader, CSVLoader)

    def test_get_loader_unsupported(self):
        """Test getting loader for unsupported format."""
        registry = LoaderRegistry()
        loader = registry.get_loader("data.txt")

        assert loader is None

    def test_load_csv_file(self, temp_csv_file):
        """Test load method with CSV."""
        registry = LoaderRegistry()
        df = registry.load(temp_csv_file)

        assert isinstance(df, pl.DataFrame)
        assert df.shape[0] == 5

    def test_load_unsupported_raises_error(self):
        """Test that loading unsupported format raises error."""
        registry = LoaderRegistry()

        with pytest.raises(ValueError, match="Unsupported file format"):
            registry.load("data.txt", filename="data.txt")

    def test_supported_formats(self):
        """Test supported_formats property."""
        registry = LoaderRegistry()
        formats = registry.supported_formats

        assert formats["csv"] == "CSV"
        assert formats["xlsx"] == "Excel"
        assert formats["parquet"] == "Parquet"


@pytest.mark.unit
def test_load_dataframe_convenience_function(temp_csv_file):
    """Test the convenience load_dataframe function."""
    df = load_dataframe(temp_csv_file)

    assert isinstance(df, pl.DataFrame)
    assert df.shape[0] == 5
