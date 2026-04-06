"""FastAPI application factory and runtime entrypoint."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.responses import RedirectResponse, Response

from team_mood_tracker.application.service import MoodService
from team_mood_tracker.infrastructure.database import Database
from team_mood_tracker.infrastructure.repository import SqlAlchemyMoodRepository
from team_mood_tracker.presentation.api.routers import analytics, moods
from team_mood_tracker.settings import get_settings


def create_app(database_url: str | None = None) -> FastAPI:
    """Create configured FastAPI app instance."""
    settings = get_settings()
    db = Database(database_url or settings.database_url)
    db.create_tables()
    repository = SqlAlchemyMoodRepository(db)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        """Release database resources when app stops."""
        yield
        db.close()

    app = FastAPI(
        title="Team Mood Tracker API",
        description="API for recording and analyzing team mood entries.",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.mood_service = MoodService(repository)

    app.include_router(moods.router)
    app.include_router(analytics.router)

    @app.get(
        "/",
        include_in_schema=False,
    )
    def root() -> RedirectResponse:
        """Redirect root URL to Swagger UI."""
        return RedirectResponse(url="/docs")

    @app.get(
        "/favicon.ico",
        include_in_schema=False,
    )
    def favicon() -> Response:
        """Return empty favicon response to avoid 404 noise."""
        return Response(status_code=204)

    @app.get(
        "/health",
        summary="Health check",
        description="Simple endpoint for monitoring service health.",
        responses={
            200: {
                "description": "Health state",
                "content": {"application/json": {"example": {"status": "ok"}}},
            }
        },
    )
    def health() -> dict[str, str]:
        """Return service health state."""
        return {"status": "ok"}

    return app


app = create_app()


def run() -> None:
    """Run development API server."""
    uvicorn.run(
        "team_mood_tracker.presentation.api.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
