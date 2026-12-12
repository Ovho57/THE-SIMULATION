"""Small, transparent memory store for each simulated individual."""

from collections import deque
from typing import Iterable

from ai.models import MemoryEntry


class MemoryStore:
    """Keeps a bounded history and supports simple tag-based recall."""

    def __init__(self, capacity: int = 100) -> None:
        if capacity < 1:
            raise ValueError("Memory capacity must be at least 1.")
        self._entries: deque[MemoryEntry] = deque(maxlen=capacity)

    def remember(self, entry: MemoryEntry) -> None:
        self._entries.append(entry)

    def recall(self, tags: Iterable[str] = (), limit: int = 5) -> list[MemoryEntry]:
        """Return recent memories matching at least one requested tag."""
        if limit < 1:
            return []

        requested = set(tags)
        entries = list(self._entries)

        if requested:
            entries = [
                entry for entry in entries
                if requested.intersection(entry.tags)
            ]

        return list(reversed(entries[-limit:]))

    def recent(self, limit: int = 5) -> list[MemoryEntry]:
        if limit < 1:
            return []
        return list(reversed(list(self._entries)[-limit:]))

    def __len__(self) -> int:
        return len(self._entries)
