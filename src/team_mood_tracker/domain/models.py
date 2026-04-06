"""Domain mood model and score mapping."""

from __future__ import annotations

from enum import Enum


class Mood(str, Enum):
    """Allowed mood values for entries."""

    VERY_STRESSED = "very_stressed"
    STRESSED = "stressed"
    NEUTRAL = "neutral"
    HAPPY = "happy"
    EXCITED = "excited"


MOOD_SCORES: dict[Mood, int] = {
    Mood.VERY_STRESSED: 1,
    Mood.STRESSED: 2,
    Mood.NEUTRAL: 3,
    Mood.HAPPY: 4,
    Mood.EXCITED: 5,
}

MOOD_LABELS: dict[Mood, str] = {
    Mood.VERY_STRESSED: "😫 Very Stressed",
    Mood.STRESSED: "😟 Stressed",
    Mood.NEUTRAL: "😐 Neutral",
    Mood.HAPPY: "🙂 Happy",
    Mood.EXCITED: "🤩 Excited",
}


def mood_score(mood: Mood) -> int:
    """Convert mood enum into numeric score."""
    return MOOD_SCORES[mood]
