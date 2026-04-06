"""Shared pytest fixtures for API tests."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from team_mood_tracker.presentation.api.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    """Create isolated API client with temporary SQLite database."""
    db_path = tmp_path / "test.db"
    app = create_app(f"sqlite:///{db_path}")
    with TestClient(app) as test_client:
        yield test_client
