"""Utilities for evaluating and updating an individual's needs."""

from ai.models import NeedState, NeedType


def most_urgent_need(needs: NeedState) -> NeedType:
    """Find the least-satisfied need, using enum order to break ties."""
    return max(NeedType, key=needs.urgency)


def decay_needs(needs: NeedState, elapsed_hours: float) -> None:
    """Apply simple time-based need changes.

    These are starter rates for experimentation, not biological claims.
    The world simulation will eventually decide when and how time advances.
    """
    if elapsed_hours < 0:
        raise ValueError("Elapsed time cannot be negative.")

    hourly_changes = {
        NeedType.FOOD: -2.0,
        NeedType.REST: -2.5,
        NeedType.SOCIAL: -0.5,
        NeedType.PURPOSE: -0.25,
    }

    for need, rate in hourly_changes.items():
        needs.change(need, rate * elapsed_hours)
