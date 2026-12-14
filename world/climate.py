"""Lightweight seasonal weather cycle for the browser simulation."""
from __future__ import annotations

WEATHER_TYPES = ("fair", "cloudy", "rain", "storm", "harmattan", "drought", "snow")


def natural_weather(season: str, day: int) -> str:
    """Return deterministic seasonal weather; god overrides are managed by the server."""
    if day < 1:
        raise ValueError("Day must be positive.")
    season = season.lower()
    cycle = (day - 1) % 12
    patterns = {
        "spring": ("fair", "cloudy", "rain", "rain", "fair", "cloudy", "storm", "rain", "fair", "cloudy", "rain", "fair"),
        "summer": ("fair", "fair", "drought", "fair", "cloudy", "storm", "rain", "fair", "drought", "fair", "cloudy", "fair"),
        "autumn": ("cloudy", "rain", "rain", "fair", "storm", "rain", "cloudy", "fair", "rain", "rain", "fair", "cloudy"),
        "winter": ("harmattan", "harmattan", "fair", "cloudy", "harmattan", "fair", "cloudy", "harmattan", "fair", "harmattan", "cloudy", "fair"),
    }
    return patterns.get(season, patterns["spring"])[cycle]
