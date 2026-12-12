"""The individual citizen: state, memory, goals and decision-making."""

from dataclasses import dataclass, field

from ai.decision import choose_action
from ai.memory import MemoryStore
from ai.models import (
    ActionOption,
    Decision,
    Goal,
    MemoryEntry,
    NeedState,
    Personality,
)


@dataclass
class CitizenAgent:
    """A lightweight autonomous individual in the simulated society."""

    citizen_id: str
    name: str
    age: int
    personality: Personality = field(default_factory=Personality)
    needs: NeedState = field(default_factory=NeedState)
    goals: list[Goal] = field(default_factory=list)
    memory: MemoryStore = field(default_factory=MemoryStore)

    def __post_init__(self) -> None:
        if not self.citizen_id.strip():
            raise ValueError("A citizen needs a unique ID.")
        if not self.name.strip():
            raise ValueError("A citizen needs a name.")
        if self.age < 0:
            raise ValueError("Age cannot be negative.")

    def remember(
        self,
        description: str,
        tags: tuple[str, ...] = (),
        emotional_weight: float = 0.0,
        world_time: int = 0,
    ) -> None:
        """Store an experience for future recall."""
        self.memory.remember(
            MemoryEntry(
                description=description,
                tags=tags,
                emotional_weight=emotional_weight,
                world_time=world_time,
            )
        )

    def decide(self, available_actions: list[ActionOption]) -> Decision:
        """Evaluate the actions currently made possible by the world."""
        return choose_action(
            actions=available_actions,
            needs=self.needs,
            personality=self.personality,
            goals=tuple(self.goals),
        )

    def record_outcome(
        self,
        action_name: str,
        outcome: str,
        world_time: int = 0,
        emotional_weight: float = 0.0,
    ) -> None:
        """Remember what happened after an attempted action."""
        self.remember(
            description=f"Attempted {action_name}: {outcome}",
            tags=("action", action_name),
            emotional_weight=emotional_weight,
            world_time=world_time,
        )
