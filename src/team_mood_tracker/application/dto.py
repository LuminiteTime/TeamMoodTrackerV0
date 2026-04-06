"""Application-level DTOs used across layers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

from team_mood_tracker.domain.models import Mood


@dataclass(frozen=True)
class CreateMoodInput:
    """Input data for creating a mood entry."""

    user: str
    mood: Mood
    comment: str
    created_at: datetime | None = None


@dataclass(frozen=True)
class UpdateMoodInput:
    """Input data for updating a mood entry."""

    mood: Mood | None = None
    comment: str | None = None


@dataclass(frozen=True)
class MoodFilters:
    """Optional filters for listing mood entries."""

    user: str | None = None
    mood: Mood | None = None
    start_date: date | None = None
    end_date: date | None = None
    sort: str = "desc"


@dataclass(frozen=True)
class MoodEntry:
    """Persisted mood entry model."""

    id: int
    user: str
    mood: Mood
    comment: str
    created_at: datetime


@dataclass(frozen=True)
class DailyTrendPoint:
    """Daily average mood metric."""

    date: date
    average_score: float
    entry_count: int


@dataclass(frozen=True)
class AverageMood:
    """Aggregated average mood for a period."""

    average_score: float | None
    entry_count: int


@dataclass(frozen=True)
class MoodDistributionItem:
    """Distribution item for one mood value."""

    mood: Mood
    count: int
    ratio: float
