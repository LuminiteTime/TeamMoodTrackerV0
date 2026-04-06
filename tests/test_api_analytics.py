"""Tests for analytics API endpoints."""

from __future__ import annotations

from datetime import datetime

from fastapi.testclient import TestClient


def _create_entry(client: TestClient, user: str, mood: str, created_at: datetime) -> None:
    """Create mood entry for analytics setup."""
    payload = {
        "user": user,
        "mood": mood,
        "comment": f"{mood} event",
        "created_at": created_at.isoformat(),
    }
    response = client.post("/api/v1/moods", json=payload)
    assert response.status_code == 201


def test_daily_trend_returns_grouped_averages(client: TestClient) -> None:
    """Daily trend aggregates average score by day."""
    _create_entry(client, "alex", "stressed", datetime(2026, 4, 1, 9, 0, 0))
    _create_entry(client, "alex", "happy", datetime(2026, 4, 1, 12, 0, 0))
    _create_entry(client, "alex", "excited", datetime(2026, 4, 2, 11, 0, 0))

    response = client.get(
        "/api/v1/analytics/daily-trend",
        params={"start_date": "2026-04-01", "end_date": "2026-04-02"},
    )
    assert response.status_code == 200

    points = response.json()
    assert len(points) == 2
    assert points[0]["date"] == "2026-04-01"
    assert points[0]["average_score"] == 3.0
    assert points[1]["average_score"] == 5.0


def test_average_mood_can_be_filtered_by_user(client: TestClient) -> None:
    """Average mood endpoint respects user filter."""
    _create_entry(client, "anna", "neutral", datetime(2026, 4, 3, 8, 0, 0))
    _create_entry(client, "anna", "happy", datetime(2026, 4, 3, 9, 0, 0))
    _create_entry(client, "bob", "very_stressed", datetime(2026, 4, 3, 10, 0, 0))

    response = client.get(
        "/api/v1/analytics/average-mood",
        params={"start_date": "2026-04-03", "end_date": "2026-04-03", "user": "anna"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["entry_count"] == 2
    assert body["average_score"] == 3.5


def test_distribution_for_day_and_all_time(client: TestClient) -> None:
    """Distribution endpoint works for specific date and all entries."""
    _create_entry(client, "maria", "neutral", datetime(2026, 4, 4, 10, 0, 0))
    _create_entry(client, "maria", "happy", datetime(2026, 4, 4, 11, 0, 0))
    _create_entry(client, "maria", "happy", datetime(2026, 4, 5, 11, 0, 0))

    day_distribution = client.get("/api/v1/analytics/distribution", params={"date": "2026-04-04"})
    assert day_distribution.status_code == 200
    day_payload = day_distribution.json()
    assert day_payload["total_entries"] == 2

    all_time_distribution = client.get("/api/v1/analytics/distribution")
    assert all_time_distribution.status_code == 200
    all_time_payload = all_time_distribution.json()
    happy_count = next(
        item["count"] for item in all_time_payload["items"] if item["mood"] == "happy"
    )
    assert happy_count == 2
