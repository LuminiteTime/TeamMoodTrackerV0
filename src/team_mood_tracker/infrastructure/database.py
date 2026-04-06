"""Database initialization and session management."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from team_mood_tracker.infrastructure.orm import Base


class Database:
    """SQLite database wrapper with session lifecycle helpers."""

    def __init__(self, database_url: str) -> None:
        """Create SQLAlchemy engine and session factory."""
        connect_args = {"check_same_thread": False} if database_url.startswith("sqlite") else {}
        self._engine = create_engine(database_url, connect_args=connect_args)
        self._session_factory = sessionmaker(bind=self._engine, autoflush=False, autocommit=False)

    def create_tables(self) -> None:
        """Create database tables if missing."""
        Base.metadata.create_all(bind=self._engine)

    def close(self) -> None:
        """Dispose SQLAlchemy engine and release DB connections."""
        self._engine.dispose()

    @contextmanager
    def session_scope(self) -> Iterator[Session]:
        """Provide transaction scope with automatic commit/rollback."""
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
