"""Code generator for PandasCleaner.

This module generates reproducible Python code from cleaning steps.
"""

from typing import Any


class CodeGenerator:
    """Generates Python code from cleaning steps.

    The CodeGenerator takes a list of cleaning step dictionaries
    and produces executable Python code that reproduces the cleaning
    pipeline.

    Example:
        >>> generator = CodeGenerator()
        >>> steps = [{"type": "missing_values", "strategy": "drop"}]
        >>> code = generator.generate(steps)
        >>> print(code)
    """

    def __init__(self, use_polars: bool = True) -> None:
        """Initialize the code generator.

        Args:
            use_polars: If True, generate Polars code; else Pandas.
        """
        self.use_polars = use_polars

    def generate(self, cleaning_steps: list[dict[str, Any]]) -> str:
        """Generate complete Python code for cleaning steps.

        Args:
            cleaning_steps: List of cleaning step dictionaries.

        Returns:
            Complete Python code string.
        """
        sections = [
            self._generate_imports(),
            self._generate_data_loading(),
            self._generate_helpers(),
            self._generate_operations(cleaning_steps),
            self._generate_visualization_helpers(),
            self._generate_footer(),
        ]
        return "\n".join(sections)

    def _generate_imports(self) -> str:
        """Generate import statements."""
        return """import pandas as pd
import polars as pl
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
"""

    def _generate_data_loading(self) -> str:
        """Generate data loading code."""
        return """# Choose your preferred library
use_polars = True  # Set to False to use pandas

if use_polars:
    # Load your data file with Polars
    df = pl.read_csv('your_file.csv')  # or read_parquet, etc.
    original_df = df.clone()
else:
    # Load your data file with Pandas
    df = pd.read_csv('your_file.csv')
    original_df = df.copy()
"""

    def _generate_helpers(self) -> str:
        """Generate helper functions."""
        return """# Helper functions for Polars/Pandas compatibility
def to_polars(df_pandas):
    return pl.from_pandas(df_pandas)

def to_pandas(df_polars):
    return df_polars.to_pandas()
"""

    def _generate_operations(self, steps: list[dict[str, Any]]) -> str:
        """Generate code for each cleaning step."""
        lines = ["# Cleaning operations"]

        for step in steps:
            step_type = step.get("type", "")

            if step_type == "missing_values":
                lines.extend(self._gen_missing_values(step))
            elif step_type == "filter":
                lines.extend(self._gen_filter(step))
            elif step_type == "group_by":
                lines.extend(self._gen_group_by(step))
            elif step_type == "data_type_conversion":
                lines.extend(self._gen_type_conversion(step))
            elif step_type == "visualization":
                lines.extend(self._gen_visualization(step))

        return "\n".join(lines)

    def _gen_missing_values(self, step: dict[str, Any]) -> list[str]:
        """Generate missing values handling code."""
        strategy = step.get("strategy", "drop")
        value = step.get("value")
        lines = [f"\n# Handle missing values using {strategy}"]

        if strategy == "drop":
            lines.append("if use_polars:")
            lines.append("    df = df.drop_nulls()")
            lines.append("else:")
            lines.append("    df = df.dropna()")
        elif strategy == "fill_value":
            lines.append("if use_polars:")
            lines.append(f"    df = df.fill_null({value!r})")
            lines.append("else:")
            lines.append(f"    df = df.fillna({value!r})")
        elif strategy in ("fill_mean", "fill_median"):
            method = strategy.split("_")[1]
            lines.append("if use_polars:")
            lines.append("    numeric_cols = [col for col in df.columns if df[col].dtype in [pl.Float32, pl.Float64, pl.Int32, pl.Int64]]")
            lines.append("    for col in numeric_cols:")
            lines.append(f"        df = df.with_columns(pl.col(col).fill_null(pl.col(col).{method}()))")
            lines.append("else:")
            lines.append("    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns")
            lines.append(f"    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].{method}())")
        elif strategy == "fill_mode":
            lines.append("if use_polars:")
            lines.append("    numeric_dtypes = [pl.Float32, pl.Float64, pl.Int32, pl.Int64]")
            lines.append("    numeric_cols = [col for col in df.columns if df[col].dtype in numeric_dtypes]")
            lines.append("    for col in numeric_cols:")
            lines.append("        mode_val = df.select(pl.col(col).mode().first()).item()")
            lines.append("        df = df.with_columns(pl.col(col).fill_null(mode_val if mode_val is not None else 0))")
            lines.append("else:")
            lines.append("    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns")
            lines.append("    for col in numeric_cols:")
            lines.append("        df[col] = df[col].fillna(df[col].mode().iloc[0] if not df[col].mode().empty else 0)")

        return lines

    def _gen_filter(self, step: dict[str, Any]) -> list[str]:
        """Generate filter code."""
        query = step.get("query", "").replace("'", "\\'").replace('"', '\\"')
        return [
            "\n# Apply filter",
            "if use_polars:",
            f"    query = '{query}'.replace('==', '=')",
            "    df = df.filter(pl.expr(query))",
            "else:",
            f"    df = df.query('{query}')",
        ]

    def _gen_group_by(self, step: dict[str, Any]) -> list[str]:
        """Generate group by code."""
        columns = step.get("columns", [])
        agg_func = step.get("agg_func", "mean")
        cols_str = ", ".join(f"'{col}'" for col in columns)

        lines = ["\n# Group by operation"]
        lines.append("if use_polars:")
        lines.append("    numeric_dtypes = [pl.Float32, pl.Float64, pl.Int32, pl.Int64]")
        lines.append(f"    numeric_cols = [col for col in df.columns if df[col].dtype in numeric_dtypes and col not in [{cols_str}]]")
        lines.append(f"    agg_exprs = [pl.col(col).{agg_func}().alias(col) for col in numeric_cols]")
        lines.append(f"    df = df.group_by([{cols_str}]).agg(agg_exprs)")
        lines.append("else:")
        lines.append("    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns")
        lines.append(f"    agg_cols = [col for col in numeric_cols if col not in [{cols_str}]]")
        lines.append(f"    agg_dict = {{col: '{agg_func}' for col in agg_cols}}")
        lines.append(f"    df = df.groupby([{cols_str}]).agg(agg_dict).reset_index()")

        return lines

    def _gen_type_conversion(self, step: dict[str, Any]) -> list[str]:
        """Generate type conversion code."""
        column = step.get("column", "")
        target_type = step.get("target_type", "string")

        lines = [f"\n# Convert '{column}' to {target_type}"]
        lines.append("if use_polars:")

        polars_casts = {
            "int": f"    df = df.with_columns(pl.col('{column}').cast(pl.Int64, strict=False))",
            "float": f"    df = df.with_columns(pl.col('{column}').cast(pl.Float64, strict=False))",
            "string": f"    df = df.with_columns(pl.col('{column}').cast(pl.Utf8))",
            "datetime": f"    df = df.with_columns(pl.col('{column}').str.strptime(pl.Datetime, strict=False))",
            "boolean": f"    df = df.with_columns(pl.col('{column}').cast(pl.Boolean))",
        }
        lines.append(polars_casts.get(target_type, f"    pass  # Unknown type: {target_type}"))

        lines.append("else:")
        pandas_casts = {
            "int": f"    df['{column}'] = pd.to_numeric(df['{column}'], errors='coerce').astype('Int64')",
            "float": f"    df['{column}'] = pd.to_numeric(df['{column}'], errors='coerce')",
            "string": f"    df['{column}'] = df['{column}'].astype(str)",
            "datetime": f"    df['{column}'] = pd.to_datetime(df['{column}'], errors='coerce')",
            "boolean": f"    df['{column}'] = df['{column}'].astype(bool)",
        }
        lines.append(pandas_casts.get(target_type, f"    pass  # Unknown type: {target_type}"))

        return lines

    def _gen_visualization(self, step: dict[str, Any]) -> list[str]:
        """Generate visualization code."""
        plot_type = step.get("plot_type", "")
        lines = [f"\n# Create {plot_type}"]

        if plot_type == "Correlation Heatmap":
            columns = step.get("columns", [])
            lines.append(f"heatmap_fig = create_correlation_heatmap(df, {columns})")
            lines.append("# heatmap_fig.show()")
        elif plot_type in ("Histogram", "Box Plot"):
            column = step.get("column", "")
            color_scheme = step.get("color_scheme", "YlOrRd")
            func_name = plot_type.lower().replace(" ", "_")
            lines.append(f"fig = create_{func_name}(df, '{column}', color_scheme='{color_scheme}')")
            lines.append("# fig.show()")

        return lines

    def _generate_visualization_helpers(self) -> str:
        """Generate visualization helper functions."""
        return """
# Visualization helper functions
def create_histogram(df, column, color_scheme='YlOrRd', nbins=30):
    colors = getattr(px.colors.sequential, color_scheme)
    fig = px.histogram(df, x=column, nbins=nbins, color_discrete_sequence=colors)
    fig.update_layout(title=f'Histogram of {column}', template='plotly_white')
    return fig

def create_scatter_plot(df, x_column, y_column, color_column=None, size_column=None, color_scheme='YlOrRd'):
    fig = px.scatter(df, x=x_column, y=y_column, color=color_column, size=size_column,
                     color_discrete_sequence=getattr(px.colors.sequential, color_scheme))
    fig.update_layout(title=f'{y_column} vs {x_column}', template='plotly_white')
    return fig

def create_correlation_heatmap(df, numeric_columns):
    corr_matrix = df[numeric_columns].corr() if hasattr(df, 'corr') else df.select(numeric_columns).to_pandas().corr()
    fig = px.imshow(corr_matrix, color_continuous_scale='RdBu', aspect='auto')
    fig.update_layout(title='Correlation Heatmap', template='plotly_white')
    return fig

def create_box_plot(df, column, group_by=None, color_scheme='YlOrRd'):
    colors = getattr(px.colors.sequential, color_scheme)
    fig = px.box(df, y=column, x=group_by, color_discrete_sequence=colors)
    fig.update_layout(title=f'Box Plot of {column}', template='plotly_white')
    return fig
"""

    def _generate_footer(self) -> str:
        """Generate footer with usage notes."""
        return """
# To reset to original data:
# df = original_df.clone() if use_polars else original_df.copy()

# Note: Uncomment .show() calls to display visualizations
"""


def generate_cleaning_code(
    cleaning_steps: list[dict[str, Any]],
    use_polars: bool = True,
) -> str:
    """Convenience function to generate cleaning code.

    Args:
        cleaning_steps: List of cleaning step dictionaries.
        use_polars: If True, generate Polars code; else Pandas.

    Returns:
        Complete Python code string.
    """
    generator = CodeGenerator(use_polars=use_polars)
    return generator.generate(cleaning_steps)
