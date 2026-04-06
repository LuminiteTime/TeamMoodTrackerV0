"""Tests for mood CRUD API endpoints."""

from __future__ import annotations

from datetime import datetime

from fastapi.testclient import TestClient


def _create_entry(client: TestClient, user: str, mood: str, comment: str, created_at: str) -> dict:
    """Create one mood entry through API and return response payload."""
    payload = {
        "user": user,
        "mood": mood,
        "comment": comment,
        "created_at": created_at,
    }
    response = client.post("/api/v1/moods", json=payload)
    assert response.status_code == 201
    return response.json()


def test_create_and_get_mood_entry(client: TestClient) -> None:
    """Mood entries can be created and read by id."""
    created = _create_entry(
        client=client,
        user="alex",
        mood="happy",
        comment="Great sprint review",
        created_at=datetime(2026, 4, 5, 10, 0, 0).isoformat(),
    )

    fetched = client.get(f"/api/v1/moods/{created['id']}")
    assert fetched.status_code == 200
    body = fetched.json()
    assert body["user"] == "alex"
    assert body["mood"] == "happy"
    assert body["score"] == 4


def test_list_with_filters_and_sorting(client: TestClient) -> None:
    """Mood list endpoint supports filtering and sorting."""
    _create_entry(
        client,
        user="anna",
        mood="neutral",
        comment="Regular day",
        created_at=datetime(2026, 4, 4, 9, 0, 0).isoformat(),
    )
    _create_entry(
        client,
        user="anna",
        mood="stressed",
        comment="Incident",
        created_at=datetime(2026, 4, 5, 9, 0, 0).isoformat(),
    )
    _create_entry(
        client,
        user="bob",
        mood="happy",
        comment="Shipped feature",
        created_at=datetime(2026, 4, 6, 9, 0, 0).isoformat(),
    )

    response = client.get(
        "/api/v1/moods",
        params={"user": "anna", "mood": "stressed", "sort": "asc"},
    )
    assert response.status_code == 200
    items = response.json()
    assert len(items) == 1
    assert items[0]["mood"] == "stressed"


def test_update_and_delete_entry(client: TestClient) -> None:
    """Mood entries can be updated and deleted."""
    created = _create_entry(
        client,
        user="maria",
        mood="very_stressed",
        comment="Deployment issue",
        created_at=datetime(2026, 4, 4, 12, 0, 0).isoformat(),
    )

    update_response = client.put(
        f"/api/v1/moods/{created['id']}",
        json={"mood": "happy", "comment": "Issue solved"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["score"] == 4

    delete_response = client.delete(f"/api/v1/moods/{created['id']}")
    assert delete_response.status_code == 204

    missing = client.get(f"/api/v1/moods/{created['id']}")
    assert missing.status_code == 404


def test_openapi_includes_required_endpoint_metadata(client: TestClient) -> None:
    """OpenAPI schema contains summaries, descriptions, and examples."""
    schema = client.get("/openapi.json")
    assert schema.status_code == 200
    paths = schema.json()["paths"]

    post_schema = paths["/api/v1/moods"]["post"]
    assert post_schema["summary"]
    assert post_schema["description"]
    assert post_schema["responses"]["201"]["content"]["application/json"]["example"]
