"""Reusable FastAPI dependencies."""

from __future__ import annotations

from fastapi import Request

from team_mood_tracker.application.service import MoodService


def get_service(request: Request) -> MoodService:
    """Resolve mood service from app state."""
    return request.app.state.mood_service
