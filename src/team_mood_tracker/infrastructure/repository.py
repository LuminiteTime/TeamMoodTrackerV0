"""Repository interface and SQLAlchemy implementation."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, datetime, time

from sqlalchemy import Select, asc, desc, select

from team_mood_tracker.application.dto import (
    CreateMoodInput,
    MoodEntry,
    MoodFilters,
    UpdateMoodInput,
)
from team_mood_tracker.domain.models import Mood
from team_mood_tracker.infrastructure.database import Database
from team_mood_tracker.infrastructure.orm import MoodEntryORM


class MoodRepository(ABC):
    """Repository contract for mood entries."""

    @abstractmethod
    def create(self, payload: CreateMoodInput) -> MoodEntry:
        """Persist and return new mood entry."""

    @abstractmethod
    def list(self, filters: MoodFilters) -> list[MoodEntry]:
        """Return mood entries that match filters."""

    @abstractmethod
    def get(self, entry_id: int) -> MoodEntry | None:
        """Return one entry by id if it exists."""

    @abstractmethod
    def update(self, entry_id: int, payload: UpdateMoodInput) -> MoodEntry | None:
        """Update one entry and return it if found."""

    @abstractmethod
    def delete(self, entry_id: int) -> bool:
        """Delete one entry and return success state."""


class SqlAlchemyMoodRepository(MoodRepository):
    """SQLite repository implementation backed by SQLAlchemy."""

    def __init__(self, database: Database) -> None:
        """Initialize repository with database dependency."""
        self._database = database

    def create(self, payload: CreateMoodInput) -> MoodEntry:
        """Insert and return a mood entry."""
        created_at = payload.created_at or datetime.utcnow()
        row = MoodEntryORM(
            user=payload.user,
            mood=payload.mood.value,
            comment=payload.comment,
            created_at=created_at,
        )
        with self._database.session_scope() as session:
            session.add(row)
            session.flush()
            session.refresh(row)
            return _to_entity(row)

    def list(self, filters: MoodFilters) -> list[MoodEntry]:
        """Load mood entries by optional filters and sorting."""
        statement = self._apply_filters(select(MoodEntryORM), filters)
        order_by = (
            asc(MoodEntryORM.created_at) if filters.sort == "asc" else desc(MoodEntryORM.created_at)
        )
        statement = statement.order_by(order_by)
        with self._database.session_scope() as session:
            rows = session.execute(statement).scalars().all()
            return [_to_entity(row) for row in rows]

    def get(self, entry_id: int) -> MoodEntry | None:
        """Load one entry by identifier."""
        statement = select(MoodEntryORM).where(MoodEntryORM.id == entry_id)
        with self._database.session_scope() as session:
            row = session.execute(statement).scalar_one_or_none()
            return _to_entity(row) if row else None

    def update(self, entry_id: int, payload: UpdateMoodInput) -> MoodEntry | None:
        """Update entry values if entry exists."""
        statement = select(MoodEntryORM).where(MoodEntryORM.id == entry_id)
        with self._database.session_scope() as session:
            row = session.execute(statement).scalar_one_or_none()
            if row is None:
                return None
            if payload.mood is not None:
                row.mood = payload.mood.value
            if payload.comment is not None:
                row.comment = payload.comment
            session.add(row)
            session.flush()
            session.refresh(row)
            return _to_entity(row)

    def delete(self, entry_id: int) -> bool:
        """Delete entry by id and return whether it existed."""
        statement = select(MoodEntryORM).where(MoodEntryORM.id == entry_id)
        with self._database.session_scope() as session:
            row = session.execute(statement).scalar_one_or_none()
            if row is None:
                return False
            session.delete(row)
            return True

    @staticmethod
    def _apply_filters(
        statement: Select[tuple[MoodEntryORM]],
        filters: MoodFilters,
    ) -> Select[tuple[MoodEntryORM]]:
        """Apply query filters to a SQLAlchemy select statement."""
        statement = _apply_user_filter(statement, filters.user)
        statement = _apply_mood_filter(statement, filters.mood)
        statement = _apply_start_date_filter(statement, filters.start_date)
        statement = _apply_end_date_filter(statement, filters.end_date)
        return statement


def _to_entity(row: MoodEntryORM) -> MoodEntry:
    """Convert ORM row into immutable application entity."""
    return MoodEntry(
        id=row.id,
        user=row.user,
        mood=Mood(row.mood),
        comment=row.comment,
        created_at=row.created_at,
    )


def _day_start(value: date) -> datetime:
    """Convert date to day start datetime."""
    return datetime.combine(value, time.min)


def _day_end(value: date) -> datetime:
    """Convert date to day end datetime."""
    return datetime.combine(value, time.max)


def _apply_user_filter(
    statement: Select[tuple[MoodEntryORM]],
    user: str | None,
) -> Select[tuple[MoodEntryORM]]:
    """Apply user filter when provided."""
    if user is None:
        return statement
    return statement.where(MoodEntryORM.user == user)


def _apply_mood_filter(
    statement: Select[tuple[MoodEntryORM]],
    mood: Mood | None,
) -> Select[tuple[MoodEntryORM]]:
    """Apply mood filter when provided."""
    if mood is None:
        return statement
    return statement.where(MoodEntryORM.mood == mood.value)


def _apply_start_date_filter(
    statement: Select[tuple[MoodEntryORM]],
    start_date: date | None,
) -> Select[tuple[MoodEntryORM]]:
    """Apply start date filter when provided."""
    if start_date is None:
        return statement
    return statement.where(MoodEntryORM.created_at >= _day_start(start_date))


def _apply_end_date_filter(
    statement: Select[tuple[MoodEntryORM]],
    end_date: date | None,
) -> Select[tuple[MoodEntryORM]]:
    """Apply end date filter when provided."""
    if end_date is None:
        return statement
    return statement.where(MoodEntryORM.created_at <= _day_end(end_date))
