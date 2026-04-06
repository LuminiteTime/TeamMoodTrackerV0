"""Tests for Streamlit frontend helpers and rendering flow."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Any

import pytest

from team_mood_tracker.domain.models import Mood
from team_mood_tracker.frontend import streamlit_app


class _Context:
    """Simple context manager used by fake Streamlit elements."""

    def __enter__(self) -> _Context:
        """Return context object."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: Any,
    ) -> None:
        """Exit context without handling errors."""


@dataclass
class _FakeSettings:
    """Minimal settings object for frontend tests."""

    api_base_url: str = "http://testserver"


class _FakeStreamlit:
    """Minimal Streamlit replacement for UI unit tests."""

    def __init__(self) -> None:
        """Initialize fake state containers."""
        self.success_messages: list[str] = []
        self.error_messages: list[str] = []
        self.info_messages: list[str] = []
        self.checkbox_value = True

    def subheader(self, *_args: Any, **_kwargs: Any) -> None:
        """No-op subheader."""

    def form(self, *_args: Any, **_kwargs: Any) -> _Context:
        """Return fake form context."""
        return _Context()

    def text_input(self, label: str, *_args: Any, **_kwargs: Any) -> str:
        """Return deterministic text inputs by label."""
        if label == "User":
            return "alex"
        if label == "Filter by user":
            return "anna"
        return ""

    def selectbox(self, label: str, options: list[Any], *_args: Any, **_kwargs: Any) -> Any:
        """Return deterministic selectbox values by label."""
        if label == "Mood":
            return Mood.HAPPY
        if label == "Filter by mood":
            return "all"
        if label == "Sort":
            return "desc"
        return options[0]

    def text_area(self, *_args: Any, **_kwargs: Any) -> str:
        """Return deterministic comment text."""
        return "Good day"

    def form_submit_button(self, *_args: Any, **_kwargs: Any) -> bool:
        """Pretend form submit button was clicked."""
        return True

    def error(self, message: str) -> None:
        """Capture error messages."""
        self.error_messages.append(message)

    def success(self, message: str) -> None:
        """Capture success messages."""
        self.success_messages.append(message)

    def columns(self, count: int) -> tuple[_FakeStreamlit, ...]:
        """Return repeated fake column objects."""
        return tuple(self for _ in range(count))

    def checkbox(self, *_args: Any, **_kwargs: Any) -> bool:
        """Return configured checkbox value."""
        return self.checkbox_value

    def date_input(self, label: str, *_args: Any, **_kwargs: Any) -> date | tuple[date, date]:
        """Return deterministic date values based on widget label."""
        if label in {"Date range", "Trend period"}:
            return (date(2026, 4, 1), date(2026, 4, 2))
        return date(2026, 4, 2)

    def dataframe(self, *_args: Any, **_kwargs: Any) -> None:
        """No-op dataframe renderer."""

    def info(self, message: str) -> None:
        """Capture informational messages."""
        self.info_messages.append(message)

    def plotly_chart(self, *_args: Any, **_kwargs: Any) -> None:
        """No-op chart renderer."""

    def set_page_config(self, *_args: Any, **_kwargs: Any) -> None:
        """No-op page config."""

    def title(self, *_args: Any, **_kwargs: Any) -> None:
        """No-op title."""

    def caption(self, *_args: Any, **_kwargs: Any) -> None:
        """No-op caption."""

    def tabs(self, *_args: Any, **_kwargs: Any) -> tuple[_Context, _Context]:
        """Return fake tab contexts."""
        return _Context(), _Context()


def test_api_base_url_uses_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Frontend base URL helper reads value from settings."""
    monkeypatch.setattr(streamlit_app, "get_settings", lambda: _FakeSettings())
    assert streamlit_app._api_base_url() == "http://testserver"


def test_request_json_calls_http_client(monkeypatch: pytest.MonkeyPatch) -> None:
    """HTTP helper executes request and returns decoded JSON."""

    class _FakeResponse:
        """Fake HTTP response with static payload."""

        def raise_for_status(self) -> None:
            """No-op status check."""

        def json(self) -> dict[str, str]:
            """Return fake JSON payload."""
            return {"status": "ok"}

    class _FakeClient:
        """Fake HTTP client for context manager usage."""

        def __enter__(self) -> _FakeClient:
            """Return self inside context manager."""
            return self

        def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc: BaseException | None,
            traceback: Any,
        ) -> None:
            """Close context manager."""

        def request(self, *_args: Any, **_kwargs: Any) -> _FakeResponse:
            """Return fake HTTP response."""
            return _FakeResponse()

    monkeypatch.setattr(streamlit_app, "get_settings", lambda: _FakeSettings())
    monkeypatch.setattr(streamlit_app.httpx, "Client", lambda *_args, **_kwargs: _FakeClient())

    payload = streamlit_app._request_json("GET", "/health")
    assert payload == {"status": "ok"}


def test_normalize_date_range_handles_both_shapes() -> None:
    """Date helper normalizes one-date and two-date inputs."""
    start, end = streamlit_app._normalize_date_range(date(2026, 4, 1))
    assert start == end == date(2026, 4, 1)

    start, end = streamlit_app._normalize_date_range([date(2026, 4, 1), date(2026, 4, 2)])
    assert start == date(2026, 4, 1)
    assert end == date(2026, 4, 2)


def test_render_functions_happy_path(monkeypatch: pytest.MonkeyPatch) -> None:
    """Main render helpers execute without reporting errors."""
    fake_st = _FakeStreamlit()

    def _fake_request(method: str, path: str, **kwargs: Any) -> Any:
        """Return fake API payloads for frontend render calls."""
        if method == "POST" and path == "/api/v1/moods":
            return {"id": 1, "user": "alex"}
        if path == "/api/v1/moods":
            return [
                {
                    "id": 1,
                    "user": "anna",
                    "mood": "happy",
                    "score": 4,
                    "comment": "Great day",
                    "created_at": "2026-04-01T10:00:00",
                }
            ]
        if path == "/api/v1/analytics/daily-trend":
            return [{"date": "2026-04-01", "average_score": 4.0, "entry_count": 1}]
        if path == "/api/v1/analytics/distribution" and kwargs.get("params"):
            return {
                "date": "2026-04-02",
                "total_entries": 1,
                "items": [{"mood": "happy", "count": 1, "ratio": 1.0}],
            }
        if path == "/api/v1/analytics/distribution":
            return {
                "date": None,
                "total_entries": 2,
                "items": [
                    {"mood": "happy", "count": 1, "ratio": 0.5},
                    {"mood": "neutral", "count": 1, "ratio": 0.5},
                ],
            }
        raise AssertionError("Unexpected request")

    monkeypatch.setattr(streamlit_app, "st", fake_st)
    monkeypatch.setattr(streamlit_app, "_request_json", _fake_request)

    streamlit_app._render_submit_tab()
    streamlit_app._render_entries_table()
    streamlit_app._render_daily_trend()
    streamlit_app._render_distribution()

    assert fake_st.error_messages == []
    assert fake_st.success_messages


def test_main_invokes_section_renderers(monkeypatch: pytest.MonkeyPatch) -> None:
    """Main function invokes submit and insight rendering blocks."""
    fake_st = _FakeStreamlit()
    calls: list[str] = []

    def _mark(label: str) -> Callable[[], None]:
        """Create marker callback for one render function."""

        def _inner() -> None:
            """Store invocation label."""
            calls.append(label)

        return _inner

    monkeypatch.setattr(streamlit_app, "st", fake_st)
    monkeypatch.setattr(streamlit_app, "_render_submit_tab", _mark("submit"))
    monkeypatch.setattr(streamlit_app, "_render_entries_table", _mark("entries"))
    monkeypatch.setattr(streamlit_app, "_render_daily_trend", _mark("trend"))
    monkeypatch.setattr(streamlit_app, "_render_distribution", _mark("distribution"))

    streamlit_app.main()

    assert calls == ["submit", "entries", "trend", "distribution"]
