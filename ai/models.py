"""Shared data structures used by the citizen intelligence system."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping


class NeedType(str, Enum):
    """Basic human needs represented by the simulation."""

    FOOD = "food"
    REST = "rest"
    SAFETY = "safety"
    SOCIAL = "social"
    BELONGING = "belonging"
    PURPOSE = "purpose"
    FINANCIAL = "financial"


@dataclass
class NeedState:
    """Need satisfaction values: 0 means unmet, 100 means fully satisfied."""

    values: dict[NeedType, float] = field(
        default_factory=lambda: {need: 75.0 for need in NeedType}
    )

    def __post_init__(self) -> None:
        for need, value in self.values.items():
            if not isinstance(need, NeedType):
                raise TypeError("NeedState keys must be NeedType values.")
            if not 0.0 <= value <= 100.0:
                raise ValueError("Need satisfaction must be between 0 and 100.")

    def satisfaction(self, need: NeedType) -> float:
        return self.values.get(need, 75.0)

    def urgency(self, need: NeedType) -> float:
        """Return how strongly an unmet need demands attention."""
        return 100.0 - self.satisfaction(need)

    def change(self, need: NeedType, amount: float) -> None:
        """Change satisfaction while keeping it inside the valid range."""
        self.values[need] = max(0.0, min(100.0, self.satisfaction(need) + amount))


@dataclass(frozen=True)
class Personality:
    """Stable tendencies that influence choices, not absolute behaviour."""

    openness: float = 0.5
    sociability: float = 0.5
    diligence: float = 0.5
    caution: float = 0.5
    empathy: float = 0.5
    ambition: float = 0.5

    def __post_init__(self) -> None:
        for name, value in self.as_dict().items():
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1.")

    def as_dict(self) -> dict[str, float]:
        return {
            "openness": self.openness,
            "sociability": self.sociability,
            "diligence": self.diligence,
            "caution": self.caution,
            "empathy": self.empathy,
            "ambition": self.ambition,
        }


@dataclass(frozen=True)
class Goal:
    """A goal an individual is trying to achieve."""

    description: str
    tags: tuple[str, ...] = ()
    priority: float = 0.5

    def __post_init__(self) -> None:
        if not self.description.strip():
            raise ValueError("A goal needs a description.")
        if not 0.0 <= self.priority <= 1.0:
            raise ValueError("Goal priority must be between 0 and 1.")


@dataclass(frozen=True)
class MemoryEntry:
    """A recorded experience that can influence later decisions."""

    description: str
    tags: tuple[str, ...] = ()
    emotional_weight: float = 0.0
    world_time: int = 0

    def __post_init__(self) -> None:
        if not self.description.strip():
            raise ValueError("A memory needs a description.")
        if not -1.0 <= self.emotional_weight <= 1.0:
            raise ValueError("Emotional weight must be between -1 and 1.")


@dataclass(frozen=True)
class ActionOption:
    """An action an agent is capable of attempting in its current situation."""

    name: str
    need_relief: Mapping[NeedType, float] = field(default_factory=dict)
    goal_tags: tuple[str, ...] = ()
    personality_affinity: Mapping[str, float] = field(default_factory=dict)
    risk: float = 0.0
    energy_cost: float = 0.0

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("An action needs a name.")
        for value in (self.risk, self.energy_cost):
            if not 0.0 <= value <= 1.0:
                raise ValueError("Risk and energy cost must be between 0 and 1.")
        for value in self.need_relief.values():
            if not -100.0 <= value <= 100.0:
                raise ValueError("Need relief must be between -100 and 100.")
        for trait, value in self.personality_affinity.items():
            if trait not in Personality().as_dict():
                raise ValueError(f"Unknown personality trait: {trait}")
            if not -1.0 <= value <= 1.0:
                raise ValueError("Personality affinity must be between -1 and 1.")


@dataclass(frozen=True)
class Decision:
    """The selected action and the scores that explain the choice."""

    action: ActionOption
    score: float
    reasoning: tuple[str, ...]
