"""Analytics endpoints for trends and mood aggregation."""

from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from team_mood_tracker.application.service import MoodService
from team_mood_tracker.presentation.api.dependencies import get_service
from team_mood_tracker.presentation.api.schemas import (
    AverageMoodResponse,
    DailyTrendResponseItem,
    MoodDistributionItemResponse,
    MoodDistributionResponse,
)

router = APIRouter(prefix="/api/v1/analytics", tags=["Analytics"])


@router.get(
    "/daily-trend",
    response_model=list[DailyTrendResponseItem],
    summary="Get daily mood trend",
    description="Return average mood score grouped by day.",
    responses={
        200: {
            "description": "Daily trend returned",
            "content": {
                "application/json": {
                    "example": [
                        {"date": "2026-04-04", "average_score": 2.5, "entry_count": 4},
                        {"date": "2026-04-05", "average_score": 3.67, "entry_count": 3},
                    ]
                }
            },
        }
    },
)
def get_daily_trend(
    service: Annotated[MoodService, Depends(get_service)],
    start_date: Annotated[date | None, Query(description="Start date for trend")] = None,
    end_date: Annotated[date | None, Query(description="End date for trend")] = None,
) -> list[DailyTrendResponseItem]:
    """Return daily trend points."""
    points = service.daily_trend(start_date, end_date)
    return [DailyTrendResponseItem.from_entity(point) for point in points]


@router.get(
    "/average-mood",
    response_model=AverageMoodResponse,
    summary="Get average mood",
    description="Return average mood score for selected period and optional user.",
    responses={
        200: {
            "description": "Average mood returned",
            "content": {
                "application/json": {
                    "example": {
                        "average_score": 3.4,
                        "entry_count": 15,
                    }
                }
            },
        }
    },
)
def get_average_mood(
    service: Annotated[MoodService, Depends(get_service)],
    start_date: Annotated[date | None, Query(description="Start date for average")] = None,
    end_date: Annotated[date | None, Query(description="End date for average")] = None,
    user: Annotated[str | None, Query(description="Optional user filter")] = None,
) -> AverageMoodResponse:
    """Return average mood aggregate."""
    value = service.average_mood(start_date, end_date, user.strip() if user else None)
    return AverageMoodResponse.from_entity(value)


@router.get(
    "/distribution",
    response_model=MoodDistributionResponse,
    summary="Get mood distribution",
    description="Return mood distribution for selected day or all historical data.",
    responses={
        200: {
            "description": "Mood distribution returned",
            "content": {
                "application/json": {
                    "example": {
                        "date": "2026-04-06",
                        "total_entries": 9,
                        "items": [
                            {"mood": "very_stressed", "count": 1, "ratio": 0.1111},
                            {"mood": "stressed", "count": 2, "ratio": 0.2222},
                            {"mood": "neutral", "count": 3, "ratio": 0.3333},
                            {"mood": "happy", "count": 2, "ratio": 0.2222},
                            {"mood": "excited", "count": 1, "ratio": 0.1111},
                        ],
                    }
                }
            },
        }
    },
)
def get_distribution(
    service: Annotated[MoodService, Depends(get_service)],
    date_filter: Annotated[
        date | None,
        Query(alias="date", description="Optional day filter"),
    ] = None,
) -> MoodDistributionResponse:
    """Return distribution buckets for mood values."""
    items = service.mood_distribution(date_filter)
    response_items = [MoodDistributionItemResponse.from_entity(item) for item in items]
    return MoodDistributionResponse(
        date=date_filter,
        total_entries=sum(item.count for item in response_items),
        items=response_items,
    )
