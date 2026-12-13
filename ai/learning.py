"""Small, private experience replay for one citizen's neural learner."""
from __future__ import annotations

import random
from collections import deque


class ExperienceReplay:
    """Keep a bounded history and replay a few older outcomes after each new one."""

    def __init__(self, capacity: int = 256, replay_count: int = 2, seed: int = 0):
        if capacity < 1 or replay_count < 0:
            raise ValueError("capacity must be positive and replay_count non-negative")
        self.capacity = capacity
        self.replay_count = replay_count
        self._examples: deque[tuple[tuple[float, ...], float]] = deque(maxlen=capacity)
        self._rng = random.Random(seed)

    def learn(self, model, features: tuple[float, ...], target: float) -> int:
        """Train on the new outcome and up to replay_count earlier outcomes."""
        if not 0.0 <= target <= 1.0:
            raise ValueError("target must be between 0 and 1")
        previous = list(self._examples)
        self._examples.append((tuple(features), float(target)))
        model.train(tuple(features), target, epochs=16)
        replayed = min(self.replay_count, len(previous))
        if replayed:
            for features_old, target_old in self._rng.sample(previous, replayed):
                model.train(features_old, target_old, epochs=8)
        return replayed

    def status(self) -> dict:
        return {
            "stored_experiences": len(self._examples),
            "capacity": self.capacity,
            "replay_count": self.replay_count,
        }
