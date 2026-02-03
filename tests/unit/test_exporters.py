"""Unit tests for exporters module."""

import pytest
import polars as pl

from pandas_cleaner.exporters import CodeGenerator, generate_cleaning_code, DataExporter


@pytest.mark.unit
class TestCodeGenerator:
    """Tests for CodeGenerator."""

    def test_initialization(self):
        """Test code generator initialization."""
        gen = CodeGenerator(use_polars=True)
        assert gen.use_polars is True

    def test_generate_missing_values(self):
        """Test generating code for missing values operation."""
        steps = [{"type": "missing_values", "strategy": "drop"}]

        gen = CodeGenerator(use_polars=True)
        code = gen.generate(steps)

        assert "import polars as pl" in code
        assert "drop_nulls()" in code
        assert "df.clone()" in code

    def test_generate_pandas_code(self):
        """Test generating Pandas code."""
        steps = [{"type": "missing_values", "strategy": "drop"}]

        gen = CodeGenerator(use_polars=False)
        code = gen.generate(steps)

        assert "import pandas as pd" in code
        assert "dropna()" in code

    def test_generate_multiple_operations(self):
        """Test generating code for multiple operations."""
        steps = [
            {"type": "missing_values", "strategy": "drop"},
            {"type": "group_by", "columns": ["category"], "agg_func": "mean"},
        ]

        gen = CodeGenerator()
        code = gen.generate(steps)

        assert "drop_nulls" in code
        assert "group_by" in code

    def test_generate_empty_steps(self):
        """Test generating code with no operations."""
        gen = CodeGenerator()
        code = gen.generate([])

        # Should still have imports and setup
        assert "import polars as pl" in code
        assert "import pandas as pd" in code


@pytest.mark.unit
class TestDataExporter:
    """Tests for DataExporter."""

    def test_export_to_csv(self, clean_df_polars, tmp_path):
        """Test exporting to CSV."""
        exporter = DataExporter()
        csv_path = tmp_path / "output.csv"

        exporter.to_csv(clean_df_polars, csv_path)

        assert csv_path.exists()

        # Verify it can be read back
        df = pl.read_csv(csv_path)
        assert df.shape == clean_df_polars.shape

    def test_export_to_parquet(self, clean_df_polars, tmp_path):
        """Test exporting to Parquet."""
        exporter = DataExporter()
        parquet_path = tmp_path / "output.parquet"

        exporter.to_parquet(clean_df_polars, parquet_path)

        assert parquet_path.exists()

        # Verify it can be read back
        df = pl.read_parquet(parquet_path)
        assert df.shape == clean_df_polars.shape

    def test_export_to_excel(self, clean_df_polars, tmp_path):
        """Test exporting to Excel."""
        exporter = DataExporter()
        excel_path = tmp_path / "output.xlsx"

        exporter.to_excel(clean_df_polars, excel_path)

        assert excel_path.exists()

    def test_export_pandas_dataframe(self, sample_df_pandas, tmp_path):
        """Test exporting Pandas DataFrame."""
        exporter = DataExporter()
        csv_path = tmp_path / "output.csv"

        exporter.to_csv(sample_df_pandas, csv_path)

        assert csv_path.exists()


@pytest.mark.unit
def test_generate_cleaning_code_convenience():
    """Test the convenience function for code generation."""
    steps = [{"type": "missing_values", "strategy": "fill_mean"}]

    code = generate_cleaning_code(steps, use_polars=True)

    assert "fill_mean" in code
    assert "import polars as pl" in code
