"""CRUD endpoints for mood entries."""

from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from team_mood_tracker.application.dto import CreateMoodInput, MoodFilters, UpdateMoodInput
from team_mood_tracker.application.service import MoodService
from team_mood_tracker.domain.models import Mood
from team_mood_tracker.presentation.api.dependencies import get_service
from team_mood_tracker.presentation.api.schemas import (
    MoodEntryCreateRequest,
    MoodEntryResponse,
    MoodEntryUpdateRequest,
)

router = APIRouter(prefix="/api/v1/moods", tags=["Mood Entries"])


@router.post(
    "",
    response_model=MoodEntryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create mood entry",
    description="Create a mood entry for a user without authentication.",
    responses={
        201: {
            "description": "Mood entry created",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "user": "alex",
                        "mood": "happy",
                        "score": 4,
                        "comment": "Sprint review felt productive",
                        "created_at": "2026-04-06T10:30:00",
                    }
                }
            },
        }
    },
)
def create_mood_entry(
    request: MoodEntryCreateRequest,
    service: Annotated[MoodService, Depends(get_service)],
) -> MoodEntryResponse:
    """Create and return a mood entry."""
    entry = service.create_entry(
        CreateMoodInput(
            user=request.user.strip(),
            mood=request.mood,
            comment=request.comment.strip(),
            created_at=request.created_at,
        )
    )
    return MoodEntryResponse.from_entity(entry)


@router.get(
    "",
    response_model=list[MoodEntryResponse],
    summary="List mood entries",
    description="Return all mood entries with optional filtering and sorting.",
    responses={
        200: {
            "description": "Mood entries list",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "user": "alex",
                            "mood": "neutral",
                            "score": 3,
                            "comment": "Busy day",
                            "created_at": "2026-04-06T10:00:00",
                        }
                    ]
                }
            },
        }
    },
)
def list_mood_entries(
    service: Annotated[MoodService, Depends(get_service)],
    user: Annotated[str | None, Query(description="Filter by user name")] = None,
    mood: Annotated[Mood | None, Query(description="Filter by mood value")] = None,
    start_date: Annotated[date | None, Query(description="Filter entries from date")] = None,
    end_date: Annotated[date | None, Query(description="Filter entries to date")] = None,
    sort: Annotated[str, Query(pattern="^(asc|desc)$", description="Sort by created_at")] = "desc",
) -> list[MoodEntryResponse]:
    """List mood entries filtered by optional query params."""
    filters = MoodFilters(
        user=user.strip() if user else None,
        mood=mood,
        start_date=start_date,
        end_date=end_date,
        sort=sort,
    )
    entries = service.list_entries(filters)
    return [MoodEntryResponse.from_entity(entry) for entry in entries]


@router.get(
    "/{entry_id}",
    response_model=MoodEntryResponse,
    summary="Get mood entry",
    description="Return one mood entry by identifier.",
    responses={
        200: {
            "description": "Mood entry returned",
            "content": {
                "application/json": {
                    "example": {
                        "id": 7,
                        "user": "maria",
                        "mood": "stressed",
                        "score": 2,
                        "comment": "Production incident",
                        "created_at": "2026-04-06T12:20:00",
                    }
                }
            },
        }
    },
)
def get_mood_entry(
    entry_id: int,
    service: Annotated[MoodService, Depends(get_service)],
) -> MoodEntryResponse:
    """Get one mood entry by identifier."""
    entry = service.get_entry(entry_id)
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mood entry not found")
    return MoodEntryResponse.from_entity(entry)


@router.put(
    "/{entry_id}",
    response_model=MoodEntryResponse,
    summary="Update mood entry",
    description="Update mood and/or comment for an existing mood entry.",
    responses={
        200: {
            "description": "Mood entry updated",
            "content": {
                "application/json": {
                    "example": {
                        "id": 3,
                        "user": "alex",
                        "mood": "happy",
                        "score": 4,
                        "comment": "Issue solved",
                        "created_at": "2026-04-06T11:00:00",
                    }
                }
            },
        }
    },
)
def update_mood_entry(
    entry_id: int,
    request: MoodEntryUpdateRequest,
    service: Annotated[MoodService, Depends(get_service)],
) -> MoodEntryResponse:
    """Update a mood entry by identifier."""
    entry = service.update_entry(
        entry_id,
        UpdateMoodInput(
            mood=request.mood,
            comment=request.comment.strip() if request.comment else None,
        ),
    )
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mood entry not found")
    return MoodEntryResponse.from_entity(entry)


@router.delete(
    "/{entry_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete mood entry",
    description="Delete mood entry by identifier.",
    responses={
        204: {"description": "Mood entry deleted"},
        404: {
            "description": "Mood entry not found",
            "content": {
                "application/json": {
                    "example": {"detail": "Mood entry not found"},
                }
            },
        },
    },
)
def delete_mood_entry(
    entry_id: int,
    service: Annotated[MoodService, Depends(get_service)],
) -> Response:
    """Delete one mood entry by identifier."""
    deleted = service.delete_entry(entry_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mood entry not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
