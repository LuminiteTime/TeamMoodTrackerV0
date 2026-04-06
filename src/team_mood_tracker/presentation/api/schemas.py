"""Pydantic request and response schemas for API endpoints."""

from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from team_mood_tracker.application.dto import (
    AverageMood,
    DailyTrendPoint,
    MoodDistributionItem,
    MoodEntry,
)
from team_mood_tracker.domain.models import Mood, mood_score


class MoodEntryCreateRequest(BaseModel):
    """Request payload for mood creation."""

    user: str = Field(min_length=1, max_length=80, examples=["alex"])
    mood: Mood = Field(examples=[Mood.HAPPY])
    comment: str = Field(min_length=1, max_length=500, examples=["Sprint review felt productive"])
    created_at: datetime | None = Field(
        default=None,
        description="Optional timestamp. If omitted, current UTC time is used.",
    )


class MoodEntryUpdateRequest(BaseModel):
    """Request payload for mood update."""

    mood: Mood | None = Field(default=None, examples=[Mood.NEUTRAL])
    comment: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
        examples=["Feeling better"],
    )


class MoodEntryResponse(BaseModel):
    """Response schema for one mood entry."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user: str
    mood: Mood
    score: int
    comment: str
    created_at: datetime

    @classmethod
    def from_entity(cls, entry: MoodEntry) -> MoodEntryResponse:
        """Build response model from application entity."""
        return cls(
            id=entry.id,
            user=entry.user,
            mood=entry.mood,
            score=mood_score(entry.mood),
            comment=entry.comment,
            created_at=entry.created_at,
        )


class DailyTrendResponseItem(BaseModel):
    """Response schema for one daily trend point."""

    date: date
    average_score: float
    entry_count: int

    @classmethod
    def from_entity(cls, point: DailyTrendPoint) -> DailyTrendResponseItem:
        """Build response item from service entity."""
        return cls(
            date=point.date,
            average_score=point.average_score,
            entry_count=point.entry_count,
        )


class AverageMoodResponse(BaseModel):
    """Response schema for period average mood."""

    average_score: float | None
    entry_count: int

    @classmethod
    def from_entity(cls, value: AverageMood) -> AverageMoodResponse:
        """Build response from service aggregate."""
        return cls(average_score=value.average_score, entry_count=value.entry_count)


class MoodDistributionItemResponse(BaseModel):
    """Response schema for one mood distribution row."""

    mood: Mood
    count: int
    ratio: float

    @classmethod
    def from_entity(cls, item: MoodDistributionItem) -> MoodDistributionItemResponse:
        """Build response item from distribution entity."""
        return cls(mood=item.mood, count=item.count, ratio=item.ratio)


class MoodDistributionResponse(BaseModel):
    """Response schema for mood distribution endpoint."""

    date: date | None
    total_entries: int
    items: list[MoodDistributionItemResponse]
