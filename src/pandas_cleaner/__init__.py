"""PandasCleaner - A high-performance interactive data cleaning tool.

This package provides:
- Core cleaning engine with operation protocols
- Data loaders for CSV, Excel, Parquet
- Session management with persistence
- Code generation for reproducible pipelines
- Interactive Streamlit UI
"""

__version__ = "0.5.0-alpha.1"

# Core types and engine
from pandas_cleaner.core import (
    CleaningEngine,
    CleaningOperation,
    CleaningStep,
    CleaningHistory,
    Backend,
    MissingValueStrategy,
    DataType,
    AggregationFunction,
    # Operations
    HandleMissingValues,
    FilterOperation,
    GroupByOperation,
    DataTypeConversion,
)

# Loaders
from pandas_cleaner.loaders import (
    load_dataframe,
    LoaderRegistry,
    default_registry,
)

# Session management
from pandas_cleaner.session import (
    SessionManager,
    SessionStorage,
    SQLiteStorage,
)

# Exporters
from pandas_cleaner.exporters import (
    CodeGenerator,
    generate_cleaning_code,
    DataExporter,
    export_to_csv,
    export_to_parquet,
    export_to_excel,
)

# Visualizations (backward compatibility)
from pandas_cleaner.visualizations import PLOT_TYPES, COLOR_SCHEMES, create_correlation_heatmap

# CLI entry point
from pandas_cleaner.app import main

__all__ = [
    # Version
    "__version__",
    # Core
    "CleaningEngine",
    "CleaningOperation",
    "CleaningStep",
    "CleaningHistory",
    "Backend",
    "MissingValueStrategy",
    "DataType",
    "AggregationFunction",
    "HandleMissingValues",
    "FilterOperation",
    "GroupByOperation",
    "DataTypeConversion",
    # Loaders
    "load_dataframe",
    "LoaderRegistry",
    "default_registry",
    # Session
    "SessionManager",
    "SessionStorage",
    "SQLiteStorage",
    # Exporters
    "CodeGenerator",
    "generate_cleaning_code",
    "DataExporter",
    "export_to_csv",
    "export_to_parquet",
    "export_to_excel",
    # Visualizations
    "PLOT_TYPES",
    "COLOR_SCHEMES",
    "create_correlation_heatmap",
    # CLI
    "main",
]
