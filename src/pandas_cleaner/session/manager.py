"""Session manager for PandasCleaner.

This module provides the SessionManager class for managing
application sessions including data state and cleaning history.
"""

from datetime import datetime
from typing import Any

import pandas as pd
import polars as pl

from pandas_cleaner.session.storage import SessionStorage, SQLiteStorage


class SessionManager:
    """Manages application sessions with persistence.

    The SessionManager handles session state including the current
    DataFrame and cleaning history. It automatically persists state
    to the configured storage backend.

    Attributes:
        session_id: Current session identifier.
        storage: The storage backend for persistence.

    Example:
        >>> manager = SessionManager()
        >>> manager.set_data(my_dataframe)
        >>> manager.add_step({"type": "missing_values", "strategy": "drop"})
        >>> manager.save()
    """

    def __init__(
        self,
        session_id: str | None = None,
        storage: SessionStorage | None = None,
    ) -> None:
        """Initialize session manager.

        Args:
            session_id: Session identifier (auto-generated if None).
            storage: Storage backend (SQLiteStorage by default).
        """
        self.session_id = session_id or self._generate_session_id()
        self.storage = storage or SQLiteStorage()

        self._df: pd.DataFrame | None = None
        self._original_df: pd.DataFrame | None = None
        self._cleaning_steps: list[dict[str, Any]] = []
        self._current_file: str | None = None
        self._initialized = False

    @staticmethod
    def _generate_session_id() -> str:
        """Generate a new session ID based on timestamp."""
        return datetime.now().strftime("%Y%m%d_%H%M%S")

    @property
    def df(self) -> pd.DataFrame | None:
        """Get the current DataFrame."""
        return self._df

    @property
    def original_df(self) -> pd.DataFrame | None:
        """Get the original DataFrame."""
        return self._original_df

    @property
    def cleaning_steps(self) -> list[dict[str, Any]]:
        """Get the cleaning steps history."""
        return self._cleaning_steps.copy()

    @property
    def current_file(self) -> str | None:
        """Get the current file name."""
        return self._current_file

    def set_data(
        self,
        df: pd.DataFrame | pl.DataFrame,
        filename: str | None = None,
        reset_history: bool = True,
    ) -> None:
        """Set the current DataFrame.

        Args:
            df: The DataFrame to set (Polars converted to Pandas).
            filename: Optional source filename.
            reset_history: If True, clear cleaning history.
        """
        if isinstance(df, pl.DataFrame):
            df = df.to_pandas()

        self._df = df
        self._original_df = df.copy()
        self._current_file = filename

        if reset_history:
            self._cleaning_steps = []

        self._initialized = True

    def update_data(self, df: pd.DataFrame | pl.DataFrame) -> None:
        """Update the current DataFrame without resetting history.

        Args:
            df: The new DataFrame state.
        """
        if isinstance(df, pl.DataFrame):
            df = df.to_pandas()
        self._df = df

    def add_step(self, step: dict[str, Any]) -> None:
        """Add a cleaning step to history.

        Args:
            step: The cleaning step dictionary.
        """
        self._cleaning_steps.append(step)

    def reset(self) -> pd.DataFrame | None:
        """Reset to original data and clear history.

        Returns:
            The original DataFrame.
        """
        if self._original_df is not None:
            self._df = self._original_df.copy()
        self._cleaning_steps = []
        return self._df

    def save(self) -> None:
        """Save current session to storage."""
        self.storage.save(
            self.session_id,
            self._df,
            self._cleaning_steps,
        )

    def load(self, session_id: str | None = None) -> bool:
        """Load a session from storage.

        Args:
            session_id: Session to load (current if None).

        Returns:
            True if session was loaded successfully.
        """
        target_id = session_id or self.session_id
        df, steps = self.storage.load(target_id)

        if df is not None:
            self._df = df
            self._original_df = df.copy()
            self._cleaning_steps = steps
            self.session_id = target_id
            self._initialized = True
            return True

        return False

    def load_latest(self) -> bool:
        """Load the most recent session.

        Returns:
            True if a session was loaded.
        """
        if hasattr(self.storage, 'get_latest'):
            session_id, df, steps = self.storage.get_latest()
            if session_id and df is not None:
                self.session_id = session_id
                self._df = df
                self._original_df = df.copy()
                self._cleaning_steps = steps
                self._initialized = True
                return True
        return False

    def list_sessions(self) -> list[dict[str, Any]]:
        """List all available sessions.

        Returns:
            List of session metadata.
        """
        return self.storage.list_sessions()

    def delete_session(self, session_id: str) -> bool:
        """Delete a session.

        Args:
            session_id: Session to delete.

        Returns:
            True if deleted.
        """
        return self.storage.delete(session_id)

    @property
    def is_initialized(self) -> bool:
        """Check if session has data loaded."""
        return self._initialized and self._df is not None
