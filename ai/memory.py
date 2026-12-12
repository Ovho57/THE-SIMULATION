"""Bounded personal memory with tag recall and recency-aware retrieval."""
from collections import deque
from typing import Iterable
from ai.models import MemoryEntry


class MemoryStore:
    def __init__(self, capacity: int=200):
        if capacity < 1: raise ValueError("Memory capacity must be at least 1.")
        self._entries=deque(maxlen=capacity)
    def remember(self, entry: MemoryEntry):
        self._entries.append(entry)
    def recall(self, tags: Iterable[str]=(), limit: int=5) -> list[MemoryEntry]:
        if limit < 1: return []
        requested=set(tags)
        entries=list(self._entries)
        if requested:
            entries=[e for e in entries if requested.intersection(e.tags)]
        return list(reversed(entries[-limit:]))
    def relevant(self, tags: Iterable[str]=(), limit: int=5) -> list[MemoryEntry]:
        """Rank matching memories by tag overlap, importance and recency."""
        requested=set(tags)
        indexed=list(enumerate(self._entries))
        if requested:
            indexed=[(i,e) for i,e in indexed if requested.intersection(e.tags)]
        ranked=sorted(indexed,key=lambda pair:(
            len(requested.intersection(pair[1].tags)) if requested else 0,
            abs(pair[1].emotional_weight),
            pair[0]),reverse=True)
        return [entry for _,entry in ranked[:max(0,limit)]]
    def recent(self, limit: int=5):
        return list(reversed(list(self._entries)[-max(0,limit):]))
    def __len__(self): return len(self._entries)
