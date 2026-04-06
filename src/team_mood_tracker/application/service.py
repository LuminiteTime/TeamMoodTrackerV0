"""Business use-cases for mood tracking and analytics."""

from __future__ import annotations

from collections import defaultdict
from datetime import date

from team_mood_tracker.application.dto import (
    AverageMood,
    CreateMoodInput,
    DailyTrendPoint,
    MoodDistributionItem,
    MoodEntry,
    MoodFilters,
    UpdateMoodInput,
)
from team_mood_tracker.domain.models import MOOD_SCORES, Mood, mood_score
from team_mood_tracker.infrastructure.repository import MoodRepository


class MoodService:
    """Use-case orchestrator over repository operations."""

    def __init__(self, repository: MoodRepository) -> None:
        """Initialize service with repository dependency."""
        self._repository = repository

    def create_entry(self, payload: CreateMoodInput) -> MoodEntry:
        """Create and persist a mood entry."""
        return self._repository.create(payload)

    def list_entries(self, filters: MoodFilters) -> list[MoodEntry]:
        """Return mood entries with optional filtering."""
        return self._repository.list(filters)

    def get_entry(self, entry_id: int) -> MoodEntry | None:
        """Return one mood entry by identifier."""
        return self._repository.get(entry_id)

    def update_entry(self, entry_id: int, payload: UpdateMoodInput) -> MoodEntry | None:
        """Update mood entry fields by identifier."""
        return self._repository.update(entry_id, payload)

    def delete_entry(self, entry_id: int) -> bool:
        """Delete mood entry by identifier."""
        return self._repository.delete(entry_id)

    def daily_trend(self, start_date: date | None, end_date: date | None) -> list[DailyTrendPoint]:
        """Compute average mood score grouped by day."""
        entries = self._repository.list(
            MoodFilters(start_date=start_date, end_date=end_date, sort="asc")
        )
        grouped: dict[date, list[int]] = defaultdict(list)
        for entry in entries:
            grouped[entry.created_at.date()].append(mood_score(entry.mood))

        return [
            DailyTrendPoint(
                date=day,
                average_score=round(sum(scores) / len(scores), 2),
                entry_count=len(scores),
            )
            for day, scores in sorted(grouped.items())
        ]

    def average_mood(
        self,
        start_date: date | None,
        end_date: date | None,
        user: str | None,
    ) -> AverageMood:
        """Compute average mood score over selected period and user."""
        entries = self._repository.list(
            MoodFilters(user=user, start_date=start_date, end_date=end_date)
        )
        if not entries:
            return AverageMood(average_score=None, entry_count=0)

        scores = [mood_score(entry.mood) for entry in entries]
        return AverageMood(
            average_score=round(sum(scores) / len(scores), 2),
            entry_count=len(entries),
        )

    def mood_distribution(self, for_date: date | None) -> list[MoodDistributionItem]:
        """Compute mood distribution for one day or for all entries."""
        entries = self._repository.list(MoodFilters(start_date=for_date, end_date=for_date))
        counts: dict[Mood, int] = {mood: 0 for mood in MOOD_SCORES}
        for entry in entries:
            counts[entry.mood] += 1

        total = len(entries)
        return [
            MoodDistributionItem(
                mood=mood,
                count=count,
                ratio=_safe_ratio(count, total),
            )
            for mood, count in counts.items()
        ]


def _safe_ratio(count: int, total: int) -> float:
    """Return rounded ratio while protecting against division by zero."""
    if total == 0:
        return 0.0
    return round((count / total), 4)
