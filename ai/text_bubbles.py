"""Presentation data for short text bubbles above simulated citizens.

This module is renderer-independent: the future Pygame scene reads active
bubbles and draws them above sprites. It deliberately contains no audio.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class TextBubble:
    bubble_id: str
    citizen_id: str
    text: str
    created_at: int
    duration: int = 4

    def __post_init__(self):
        if not self.bubble_id.strip() or not self.citizen_id.strip():
            raise ValueError("Bubble and citizen IDs cannot be empty.")
        if not self.text.strip():
            raise ValueError("Bubble text cannot be empty.")
        if self.created_at < 0 or self.duration < 1:
            raise ValueError("Bubble time must be non-negative and duration positive.")

    @property
    def expires_at(self) -> int:
        return self.created_at + self.duration

    def is_visible(self, world_time: int) -> bool:
        return self.created_at <= world_time < self.expires_at


@dataclass
class TextBubbleManager:
    """Keeps only the latest visible message per citizen by default."""
    bubbles: dict[str, TextBubble] = field(default_factory=dict)
    max_characters: int = 90
    default_duration: int = 4

    def __post_init__(self):
        if self.max_characters < 8 or self.default_duration < 1:
            raise ValueError("Bubble limits are too small.")

    def show(self, bubble_id: str, citizen_id: str, text: str,
             world_time: int, duration: int | None = None) -> TextBubble:
        clean = " ".join(text.split())
        if len(clean) > self.max_characters:
            clean = clean[:self.max_characters - 1].rstrip() + "…"
        bubble = TextBubble(
            bubble_id, citizen_id, clean, world_time,
            self.default_duration if duration is None else duration,
        )
        self.bubbles[citizen_id] = bubble
        return bubble

    def active(self, world_time: int) -> tuple[TextBubble, ...]:
        expired = [
            citizen_id for citizen_id, bubble in self.bubbles.items()
            if not bubble.is_visible(world_time)
        ]
        for citizen_id in expired:
            del self.bubbles[citizen_id]
        return tuple(sorted(self.bubbles.values(), key=lambda item: item.citizen_id))

    def clear(self, citizen_id: str) -> None:
        self.bubbles.pop(citizen_id, None)
