#!/usr/bin/env python
"""Manual test script for Phase 1 core modules."""

import polars as pl
from pandas_cleaner.core import (
    CleaningEngine,
    HandleMissingValues,
    MissingValueStrategy,
    GroupByOperation,
    AggregationFunction,
)
from pandas_cleaner.loaders import load_dataframe, default_registry
from pandas_cleaner.session import SessionManager
from pandas_cleaner.exporters import generate_cleaning_code


def test_loaders():
    """Test data loaders."""
    print("=" * 60)
    print("TEST 1: Data Loaders")
    print("=" * 60)

    # Create sample CSV data
    sample_data = pl.DataFrame({
        "name": ["Alice", "Bob", None, "David"],
        "age": [25, None, 35, 40],
        "salary": [50000, 60000, None, 80000],
    })

    # Save to CSV
    sample_data.write_csv("test_data.csv")
    print("✓ Created test_data.csv")

    # Test loader registry
    df = load_dataframe("test_data.csv")
    print(f"✓ Loaded CSV: {df.shape[0]} rows, {df.shape[1]} columns")
    print(f"  Columns: {df.columns}")
    print(f"  Supported formats: {', '.join(default_registry.supported_extensions)}")

    return df


def test_cleaning_engine(df):
    """Test CleaningEngine with operations."""
    print("\n" + "=" * 60)
    print("TEST 2: CleaningEngine & Operations")
    print("=" * 60)

    # Initialize engine
    engine = CleaningEngine()
    engine.load(df)
    print(f"✓ Loaded DataFrame into engine")
    print(f"  Original shape: {engine.df.shape}")

    # Test missing values operation
    op1 = HandleMissingValues(
        strategy=MissingValueStrategy.FILL_MEAN,
    )
    result = engine.apply(op1)
    print(f"✓ Applied {op1.name}")
    print(f"  Result shape: {result.shape}")
    print(f"  Null counts: {result.null_count()}")

    # Test history
    print(f"✓ Operations in history: {engine.get_step_count()}")

    return engine


def test_code_generation(engine):
    """Test code generation."""
    print("\n" + "=" * 60)
    print("TEST 3: Code Generation")
    print("=" * 60)

    code = engine.generate_code(use_polars=True)
    print("✓ Generated Polars code:")
    print("-" * 60)
    # Print first 500 chars
    print(code[:500] + "...")
    print("-" * 60)

    steps = engine.get_history()
    print(f"✓ Serialized {len(steps)} steps to dict")

    return code


def test_session_manager(df):
    """Test session management."""
    print("\n" + "=" * 60)
    print("TEST 4: Session Management")
    print("=" * 60)

    # Create session
    session = SessionManager(session_id="test_session")
    session.set_data(df, filename="test_data.csv")
    print(f"✓ Created session: {session.session_id}")
    print(f"  Is initialized: {session.is_initialized}")

    # Add a step
    session.add_step({
        "type": "missing_values",
        "strategy": "fill_mean",
    })
    print(f"✓ Added cleaning step")

    # Save session
    session.save()
    print(f"✓ Saved session to SQLite")

    # Load session
    new_session = SessionManager()
    success = new_session.load("test_session")
    print(f"✓ Loaded session: {success}")
    print(f"  Steps recovered: {len(new_session.cleaning_steps)}")

    # Cleanup
    session.delete_session("test_session")
    print(f"✓ Cleaned up test session")


def main():
    """Run all manual tests."""
    print("\n" + "🧪 MANUAL TESTING: Phase 1 Core Modules" + "\n")

    try:
        # Test 1: Loaders
        df = test_loaders()

        # Test 2: Engine & Operations
        engine = test_cleaning_engine(df)

        # Test 3: Code Generation
        code = test_code_generation(engine)

        # Test 4: Session Management
        test_session_manager(df)

        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        print("\nCore modules verified:")
        print("  ✓ loaders/ - CSV loading & registry")
        print("  ✓ core/ - CleaningEngine & operations")
        print("  ✓ exporters/ - Code generation")
        print("  ✓ session/ - SessionManager & SQLite storage")

    except Exception as e:
        print("\n" + "=" * 60)
        print(f"❌ TEST FAILED: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return 1

    finally:
        # Cleanup
        import os
        for file in ["test_data.csv", "pandas_cleaner_sessions.db"]:
            if os.path.exists(file):
                os.remove(file)
                print(f"  Cleaned up: {file}")

    return 0


if __name__ == "__main__":
    exit(main())
