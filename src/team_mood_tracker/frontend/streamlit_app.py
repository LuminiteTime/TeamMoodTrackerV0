"""Streamlit dashboard for Team Mood Tracker."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from typing import Any, cast

import httpx
import pandas as pd
import plotly.express as px
import streamlit as st

from team_mood_tracker.domain.models import MOOD_LABELS, Mood
from team_mood_tracker.settings import get_settings

JsonDict = dict[str, Any]


def _api_base_url() -> str:
    """Return API base URL for frontend calls."""
    return get_settings().api_base_url


def _request_json(
    method: str,
    path: str,
    *,
    params: dict[str, str] | None = None,
    payload: JsonDict | None = None,
) -> Any:
    """Call API endpoint and return JSON payload."""
    with httpx.Client(timeout=10.0) as client:
        response = client.request(method, f"{_api_base_url()}{path}", params=params, json=payload)
        response.raise_for_status()
        return response.json()


def _normalize_date_range(value: date | Sequence[date]) -> tuple[date, date]:
    """Return a stable start/end tuple from Streamlit date input output."""
    if isinstance(value, date):
        return value, value
    if len(value) == 2:
        return value[0], value[1]
    return date.today(), date.today()


def _is_valid_submission(user: str, comment: str) -> bool:
    """Validate required input fields for mood submission."""
    if user.strip() and comment.strip():
        return True
    st.error("User and comment are required.")
    return False


def _submit_entry(payload: JsonDict) -> JsonDict | None:
    """Submit mood entry and return created row, or None on failure."""
    try:
        return cast(JsonDict, _request_json("POST", "/api/v1/moods", payload=payload))
    except httpx.HTTPError as error:
        st.error(f"Failed to submit mood entry: {error}")
        return None


def _render_submit_tab() -> None:
    """Render form used to submit new mood entries."""
    st.subheader("Submit mood")
    with st.form("mood_submit_form", clear_on_submit=True):
        user = st.text_input("User", max_chars=80)
        mood = st.selectbox(
            "Mood",
            options=list(Mood),
            format_func=lambda value: MOOD_LABELS[value],
        )
        comment = st.text_area("Comment", max_chars=500)
        submitted = st.form_submit_button("Submit Entry")

    if not submitted:
        return
    if not _is_valid_submission(user, comment):
        return

    payload = {"user": user.strip(), "mood": mood.value, "comment": comment.strip()}
    created = _submit_entry(payload)
    if created is None:
        return
    st.success(f"Entry #{created['id']} created for {created['user']}.")


def _build_entries_query(
    user: str,
    mood: str,
    sort: str,
    use_date_filter: bool,
) -> dict[str, str]:
    """Build query params for mood list endpoint."""
    params: dict[str, str] = {"sort": sort}
    if user.strip():
        params["user"] = user.strip()
    if mood != "all":
        params["mood"] = mood
    if use_date_filter:
        date_range = st.date_input(
            "Date range",
            value=(date.today().replace(day=1), date.today()),
        )
        start_date, end_date = _normalize_date_range(cast(date | Sequence[date], date_range))
        params["start_date"] = str(start_date)
        params["end_date"] = str(end_date)
    return params


def _render_entries_frame(entries: list[JsonDict]) -> None:
    """Render entries table or empty-state message."""
    frame = pd.DataFrame(entries)
    if frame.empty:
        st.info("No mood entries found for selected filters.")
        return
    st.dataframe(frame, use_container_width=True)


def _render_entries_table() -> None:
    """Render entries table with optional filters."""
    st.subheader("Mood entries")
    left, middle, right = st.columns(3)
    user = left.text_input("Filter by user")
    mood = middle.selectbox("Filter by mood", options=["all", *[item.value for item in Mood]])
    sort = right.selectbox("Sort", options=["desc", "asc"])
    use_date_filter = st.checkbox("Use date range filter", value=False)
    params = _build_entries_query(user, mood, sort, use_date_filter)
    try:
        entries = cast(list[JsonDict], _request_json("GET", "/api/v1/moods", params=params))
    except httpx.HTTPError as error:
        st.error(f"Failed to load entries: {error}")
        return
    _render_entries_frame(entries)


def _render_daily_trend() -> None:
    """Render line chart for daily average mood trend."""
    st.subheader("Daily trend")
    date_range = st.date_input(
        "Trend period",
        value=(date.today().replace(day=1), date.today()),
        key="trend_range",
    )
    start_date, end_date = _normalize_date_range(cast(date | Sequence[date], date_range))
    params: dict[str, str] = {}
    params["start_date"] = str(start_date)
    params["end_date"] = str(end_date)

    try:
        trend_points = cast(
            list[JsonDict],
            _request_json("GET", "/api/v1/analytics/daily-trend", params=params),
        )
    except httpx.HTTPError as error:
        st.error(f"Failed to load daily trend: {error}")
        return

    frame = pd.DataFrame(trend_points)
    if frame.empty:
        st.info("No trend data for selected period.")
        return
    figure = px.line(
        frame,
        x="date",
        y="average_score",
        markers=True,
        title="Average mood per day",
        labels={"average_score": "Average score (1-5)", "date": "Date"},
    )
    st.plotly_chart(figure, use_container_width=True)


def _render_distribution() -> None:
    """Render mood distribution charts for selected date and all-time."""
    st.subheader("Mood distribution")
    selected_day = st.date_input("Distribution date", value=date.today(), key="dist_date")

    day_params = {"date": str(selected_day)}
    try:
        daily_distribution = cast(
            JsonDict,
            _request_json(
                "GET",
                "/api/v1/analytics/distribution",
                params=day_params,
            ),
        )
        all_time_distribution = cast(
            JsonDict,
            _request_json("GET", "/api/v1/analytics/distribution"),
        )
    except httpx.HTTPError as error:
        st.error(f"Failed to load mood distribution: {error}")
        return

    _plot_distribution(
        data=daily_distribution,
        title=f"Distribution for {selected_day.isoformat()}",
        key="daily_distribution_plot",
    )
    _plot_distribution(
        data=all_time_distribution,
        title="All-time distribution",
        key="all_distribution_plot",
    )


def _plot_distribution(data: dict, title: str, key: str) -> None:
    """Render one mood distribution bar chart."""
    frame = pd.DataFrame(data["items"])
    if frame.empty:
        st.info(f"No data available for {title.lower()}.")
        return
    figure = px.bar(
        frame,
        x="mood",
        y="count",
        title=f"{title} (total entries: {data['total_entries']})",
        text="count",
    )
    st.plotly_chart(figure, use_container_width=True, key=key)


def main() -> None:
    """Render full Streamlit dashboard."""
    st.set_page_config(page_title="Team Mood Tracker", layout="wide")
    st.title("Team Mood Tracker")
    st.caption("Track team morale, spot stress periods, and celebrate momentum.")

    submit_tab, insights_tab = st.tabs(["Submit", "Insights"])
    with submit_tab:
        _render_submit_tab()
        _render_entries_table()
    with insights_tab:
        _render_daily_trend()
        _render_distribution()


if __name__ == "__main__":
    main()
