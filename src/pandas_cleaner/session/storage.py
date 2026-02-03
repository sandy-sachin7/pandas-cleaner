"""Session storage backends for PandasCleaner.

This module provides storage implementations for session persistence.
"""

import json
import sqlite3
from abc import ABC, abstractmethod
from datetime import datetime
from io import StringIO
from pathlib import Path
from typing import Any

import pandas as pd


class SessionStorage(ABC):
    """Abstract base class for session storage backends."""

    @abstractmethod
    def save(
        self,
        session_id: str,
        data: pd.DataFrame | None,
        cleaning_steps: list[dict[str, Any]],
    ) -> None:
        """Save session data.

        Args:
            session_id: Unique session identifier.
            data: The current DataFrame state.
            cleaning_steps: List of cleaning operations applied.
        """
        ...

    @abstractmethod
    def load(self, session_id: str) -> tuple[pd.DataFrame | None, list[dict[str, Any]]]:
        """Load session data.

        Args:
            session_id: Unique session identifier.

        Returns:
            Tuple of (DataFrame, cleaning_steps) or (None, []).
        """
        ...

    @abstractmethod
    def list_sessions(self) -> list[dict[str, Any]]:
        """List all available sessions.

        Returns:
            List of session metadata dictionaries.
        """
        ...

    @abstractmethod
    def delete(self, session_id: str) -> bool:
        """Delete a session.

        Args:
            session_id: Unique session identifier.

        Returns:
            True if deleted, False if not found.
        """
        ...


class SQLiteStorage(SessionStorage):
    """SQLite-based session storage.

    Persists session data to a local SQLite database.

    Attributes:
        db_path: Path to the SQLite database file.
    """

    def __init__(self, db_path: str | Path = "pandas_cleaner_sessions.db") -> None:
        """Initialize SQLite storage.

        Args:
            db_path: Path to the database file.
        """
        self.db_path = Path(db_path)
        self._init_database()

    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection."""
        return sqlite3.connect(str(self.db_path))

    def _init_database(self) -> None:
        """Initialize the database schema."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    data TEXT,
                    cleaning_steps TEXT,
                    last_modified DATETIME
                )
            """)
            conn.commit()

    def save(
        self,
        session_id: str,
        data: pd.DataFrame | None,
        cleaning_steps: list[dict[str, Any]],
    ) -> None:
        """Save session to SQLite database."""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            data_json = data.to_json() if data is not None else None
            steps_json = json.dumps(cleaning_steps)

            cursor.execute("""
                INSERT OR REPLACE INTO sessions (session_id, data, cleaning_steps, last_modified)
                VALUES (?, ?, ?, datetime('now'))
            """, (session_id, data_json, steps_json))

            conn.commit()

    def load(self, session_id: str) -> tuple[pd.DataFrame | None, list[dict[str, Any]]]:
        """Load session from SQLite database."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT data, cleaning_steps FROM sessions WHERE session_id = ?",
                (session_id,)
            )
            result = cursor.fetchone()

            if result:
                data_json, steps_json = result
                df = pd.read_json(StringIO(data_json)) if data_json else None
                steps = json.loads(steps_json) if steps_json else []
                return df, steps

            return None, []

    def list_sessions(self) -> list[dict[str, Any]]:
        """List all sessions in the database."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT session_id, last_modified FROM sessions ORDER BY last_modified DESC"
            )
            results = cursor.fetchall()

            return [
                {"session_id": row[0], "last_modified": row[1]}
                for row in results
            ]

    def delete(self, session_id: str) -> bool:
        """Delete a session from the database."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM sessions WHERE session_id = ?",
                (session_id,)
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_latest(self) -> tuple[str | None, pd.DataFrame | None, list[dict[str, Any]]]:
        """Get the most recently modified session.

        Returns:
            Tuple of (session_id, DataFrame, cleaning_steps) or (None, None, []).
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT session_id, data, cleaning_steps FROM sessions ORDER BY last_modified DESC LIMIT 1"
            )
            result = cursor.fetchone()

            if result:
                session_id, data_json, steps_json = result
                df = pd.read_json(StringIO(data_json)) if data_json else None
                steps = json.loads(steps_json) if steps_json else []
                return session_id, df, steps

            return None, None, []
