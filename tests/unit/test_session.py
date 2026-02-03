"""Unit tests for session module."""

import pytest
import polars as pl

from pandas_cleaner.session import SessionManager, SQLiteStorage


@pytest.mark.unit
class TestSessionManager:
    """Tests for SessionManager."""

    def test_initialization(self, session_manager):
        """Test session manager initialization."""
        assert session_manager.session_id == "test_session"
        assert not session_manager.is_initialized

    def test_set_data(self, session_manager, sample_df_polars):
        """Test setting DataFrame data."""
        session_manager.set_data(sample_df_polars, filename="test.csv")

        assert session_manager.is_initialized
        assert session_manager.df is not None
        assert session_manager.original_df is not None
        assert session_manager.current_file == "test.csv"

    def test_set_data_auto_converts_polars(self, session_manager, sample_df_polars):
        """Test that Polars DataFrames are converted to Pandas."""
        session_manager.set_data(sample_df_polars)

        import pandas as pd
        assert isinstance(session_manager.df, pd.DataFrame)

    def test_add_step(self, session_manager, sample_df_polars):
        """Test adding cleaning step to history."""
        session_manager.set_data(sample_df_polars)

        step = {"type": "missing_values", "strategy": "drop"}
        session_manager.add_step(step)

        assert len(session_manager.cleaning_steps) == 1
        assert session_manager.cleaning_steps[0]["type"] == "missing_values"

    def test_reset(self, session_manager, sample_df_polars):
        """Test resetting to original data."""
        session_manager.set_data(sample_df_polars)
        original_shape = session_manager.df.shape

        # Modify the data
        session_manager.update_data(sample_df_polars.head(2).to_pandas())
        assert session_manager.df.shape != original_shape

        # Add a step
        session_manager.add_step({"type": "test"})

        # Reset
        result = session_manager.reset()
        assert result.shape == original_shape
        assert len(session_manager.cleaning_steps) == 0

    def test_save_and_load(self, session_manager, sample_df_polars):
        """Test saving and loading session."""
        session_manager.set_data(sample_df_polars)
        session_manager.add_step({"type": "test", "strategy": "drop"})

        # Save
        session_manager.save()

        # Create new session manager and load
        new_manager = SessionManager(
            session_id="test_session",
            storage=session_manager.storage
        )
        success = new_manager.load()

        assert success
        assert new_manager.is_initialized
        assert new_manager.df is not None
        assert len(new_manager.cleaning_steps) == 1

    def test_delete_session(self, session_manager, sample_df_polars):
        """Test deleting a session."""
        session_manager.set_data(sample_df_polars)
        session_manager.save()

        # Delete
        success = session_manager.delete_session("test_session")
        assert success

        # Try to load - should fail
        new_manager = SessionManager(
            session_id="test_session",
            storage=session_manager.storage
        )
        assert not new_manager.load()


@pytest.mark.unit
class TestSQLiteStorage:
    """Tests for SQLiteStorage."""

    def test_initialization(self, tmp_path):
        """Test storage initialization creates database."""
        db_path = tmp_path / "test.db"
        storage = SQLiteStorage(db_path=db_path)

        assert db_path.exists()

    def test_save_and_load(self, tmp_path, sample_df_pandas):
        """Test saving and loading data."""
        storage = SQLiteStorage(db_path=tmp_path / "test.db")

        steps = [{"type": "test", "value": 42}]
        storage.save("session1", sample_df_pandas, steps)

        df, loaded_steps = storage.load("session1")

        assert df is not None
        assert df.shape == sample_df_pandas.shape
        assert len(loaded_steps) == 1
        assert loaded_steps[0]["value"] == 42

    def test_load_nonexistent_session(self, tmp_path):
        """Test loading non-existent session returns None."""
        storage = SQLiteStorage(db_path=tmp_path / "test.db")

        df, steps = storage.load("nonexistent")

        assert df is None
        assert steps == []

    def test_list_sessions(self, tmp_path, sample_df_pandas):
        """Test listing all sessions."""
        storage = SQLiteStorage(db_path=tmp_path / "test.db")

        storage.save("session1", sample_df_pandas, [])
        storage.save("session2", sample_df_pandas, [])

        sessions = storage.list_sessions()

        assert len(sessions) >= 2
        session_ids = [s["session_id"] for s in sessions]
        assert "session1" in session_ids
        assert "session2" in session_ids

    def test_delete(self, tmp_path, sample_df_pandas):
        """Test deleting a session."""
        storage = SQLiteStorage(db_path=tmp_path / "test.db")

        storage.save("session1", sample_df_pandas, [])

        # Delete
        success = storage.delete("session1")
        assert success

        # Verify it's gone
        df, _ = storage.load("session1")
        assert df is None

    def test_get_latest(self, tmp_path, sample_df_pandas):
        """Test getting most recent session."""
        storage = SQLiteStorage(db_path=tmp_path / "test.db")

        storage.save("session1", sample_df_pandas, [{"n": 1}])
        storage.save("session2", sample_df_pandas, [{"n": 2}])

        session_id, df, steps = storage.get_latest()

        assert session_id in ["session1", "session2"]  # One of the sessions
        assert df is not None
