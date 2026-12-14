"""A small, inspectable attention system for each citizen.

Attention selects which recent observations are available to influence the
next decision. It is a functional information-selection mechanism, not a
claim about subjective awareness.
"""
from dataclasses import dataclass
from ai.models import Goal, NeedState, NeedType, PerceivedEvent


@dataclass(frozen=True)
class AttentionFocus:
    description: str
    tags: tuple[str, ...]
    world_time: int
    salience: float


class AttentionSystem:
    """Bounded, goal-sensitive attention over events already perceived."""

    def __init__(self, capacity: int = 8, decay_hours: float = 24.0):
        if capacity < 1:
            raise ValueError("Attention capacity must be at least 1.")
        if decay_hours <= 0:
            raise ValueError("Attention decay must be positive.")
        self.capacity = capacity
        self.decay_hours = float(decay_hours)
        self._focus: list[AttentionFocus] = []

    def attend(self, event: PerceivedEvent, goals: tuple[Goal, ...] = (),
               needs: NeedState | None = None, world_time: int = 0) -> AttentionFocus:
        """Prioritise an event by importance and relevance to active concerns."""
        if world_time < 0:
            raise ValueError("World time cannot be negative.")
        tags = set(event.tags)
        goal_tags = {tag for goal in goals for tag in goal.tags}
        goal_overlap = len(tags.intersection(goal_tags))
        goal_bonus = min(0.25, goal_overlap * 0.08)

        need_bonus = 0.0
        if needs is not None:
            for need in NeedType:
                if need.value in tags or f"need:{need.value}" in tags:
                    need_bonus = max(need_bonus, needs.urgency(need) / 100.0 * 0.2)

        salience = min(1.0, event.importance * 0.7 + goal_bonus + need_bonus)
        focus = AttentionFocus(event.description, tuple(sorted(tags)), world_time, salience)
        self._focus.append(focus)
        self._focus = self._focus[-self.capacity:]
        return focus

    def active(self, world_time: int, limit: int = 3) -> tuple[AttentionFocus, ...]:
        """Return the strongest non-expired focus items, newest first on ties."""
        if world_time < 0:
            raise ValueError("World time cannot be negative.")
        if limit <= 0:
            return ()
        ranked = []
        for index, focus in enumerate(self._focus):
            age = max(0, world_time - focus.world_time)
            decayed = focus.salience / (1.0 + age / self.decay_hours)
            if decayed > 0.01:
                ranked.append((decayed, index, focus))
        ranked.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return tuple(item[2] for item in ranked[:limit])

    def tags_for_decision(self, world_time: int) -> set[str]:
        """Tags currently in focus; used to retrieve matching personal memories."""
        return {tag for focus in self.active(world_time) for tag in focus.tags}

    def status(self, world_time: int) -> dict:
        active = self.active(world_time)
        return {
            "active_count": len(active),
            "focus": [
                {"description": item.description, "tags": list(item.tags),
                 "world_time": item.world_time, "salience": round(
                     item.salience / (1.0 + max(0, world_time - item.world_time) / self.decay_hours), 3
                 )}
                for item in active
            ],
        }
