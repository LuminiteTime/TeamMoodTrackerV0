"""Locust performance script for Team Mood Tracker API."""

from __future__ import annotations

import random
from datetime import datetime

from locust import HttpUser, between, task

MOODS = ["very_stressed", "stressed", "neutral", "happy", "excited"]


class MoodUser(HttpUser):
    """Simple user behavior for API load testing."""

    wait_time = between(0.5, 2.0)

    @task(2)
    def create_mood(self) -> None:
        """Submit a random mood entry."""
        payload = {
            "user": f"user-{random.randint(1, 20)}",
            "mood": random.choice(MOODS),
            "comment": "Automated load-test entry",
            "created_at": datetime.utcnow().isoformat(),
        }
        self.client.post("/api/v1/moods", json=payload)

    @task(1)
    def list_moods(self) -> None:
        """Request mood entries list."""
        self.client.get("/api/v1/moods")

    @task(1)
    def analytics(self) -> None:
        """Request analytics endpoints."""
        self.client.get("/api/v1/analytics/daily-trend")
        self.client.get("/api/v1/analytics/average-mood")
        self.client.get("/api/v1/analytics/distribution")
