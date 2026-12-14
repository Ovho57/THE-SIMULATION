"""Typed domain models for the individual intelligence system."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping


class NeedType(str, Enum):
    FOOD="food"; REST="rest"; THIRST="thirst"; SAFETY="safety"; SOCIAL="social"
    BELONGING="belonging"; PURPOSE="purpose"; FINANCIAL="financial"


@dataclass
class NeedState:
    """Satisfaction values from 0 (unmet) to 100 (satisfied)."""
    values: dict[NeedType, float] = field(default_factory=lambda: {n: 75.0 for n in NeedType})
    def __post_init__(self):
        for need, value in self.values.items():
            if not isinstance(need, NeedType): raise TypeError("Need keys must be NeedType values.")
            if not 0 <= value <= 100: raise ValueError("Need satisfaction must be between 0 and 100.")
    def satisfaction(self, need): return self.values.get(need, 75.0)
    def urgency(self, need): return 100.0 - self.satisfaction(need)
    def change(self, need, amount):
        self.values[need] = max(0.0, min(100.0, self.satisfaction(need) + amount))


@dataclass(frozen=True)
class Personality:
    """Stable tendencies; traits influence behaviour but never dictate it."""
    openness: float=.5
    sociability: float=.5
    diligence: float=.5
    caution: float=.5
    empathy: float=.5
    ambition: float=.5
    patience: float=.5
    def __post_init__(self):
        for name, value in self.as_dict().items():
            if not 0 <= value <= 1: raise ValueError(f"{name} must be between 0 and 1.")
    def as_dict(self):
        return {name:getattr(self,name) for name in
                ("openness","sociability","diligence","caution","empathy","ambition","patience")}


@dataclass
class EmotionState:
    """Temporary affective state represented as bounded intensities."""
    happiness: float=.5
    stress: float=.2
    fear: float=.1
    sadness: float=.1
    confidence: float=.5
    def __post_init__(self):
        self._validate()
    def _validate(self):
        for name in ("happiness","stress","fear","sadness","confidence"):
            value=getattr(self,name)
            if not 0 <= value <= 1: raise ValueError(f"{name} must be between 0 and 1.")
    def adjust(self, **changes):
        for name, amount in changes.items():
            if name not in ("happiness","stress","fear","sadness","confidence"):
                raise ValueError(f"Unknown emotion: {name}")
            setattr(self,name,max(0.0,min(1.0,getattr(self,name)+amount)))


@dataclass(frozen=True)
class BeliefEvidence:
    """One piece of evidence and its provenance, kept separate from world truth."""
    strength: float
    reliability: float
    source: str
    description: str
    world_time: int

    def __post_init__(self):
        if not -1 <= self.strength <= 1:
            raise ValueError("Evidence strength must be between -1 and 1.")
        if not 0 <= self.reliability <= 1:
            raise ValueError("Evidence reliability must be between 0 and 1.")
        if not self.source.strip() or not self.description.strip():
            raise ValueError("Evidence source and description cannot be empty.")
        if self.world_time < 0:
            raise ValueError("Evidence time cannot be negative.")


@dataclass
class Belief:
    """A revisable proposition with confidence and an auditable evidence trail."""
    proposition: str
    confidence: float=.5
    evidence_count: int=0
    evidence_history: list[BeliefEvidence]=field(default_factory=list)

    def __post_init__(self):
        if not self.proposition.strip(): raise ValueError("Belief proposition cannot be empty.")
        if not 0 <= self.confidence <= 1: raise ValueError("Confidence must be between 0 and 1.")
        if self.evidence_count < 0: raise ValueError("Evidence count cannot be negative.")

    def update(self, evidence_strength: float, learning_rate: float=.15,
               reliability: float=1.0, source: str="observation",
               description: str="Evidence received", world_time: int=0):
        if not -1 <= evidence_strength <= 1: raise ValueError("Evidence strength must be between -1 and 1.")
        if not 0 < learning_rate <= 1: raise ValueError("Learning rate must be in (0, 1].")
        evidence = BeliefEvidence(evidence_strength, reliability, source, description, world_time)
        target=(evidence_strength+1)/2
        effective_rate=learning_rate*reliability
        self.confidence += effective_rate*(target-self.confidence)
        self.confidence=max(0.0,min(1.0,self.confidence))
        self.evidence_count += 1
        self.evidence_history.append(evidence)


@dataclass(frozen=True)
class Goal:
    description: str
    tags: tuple[str,...]=()
    priority: float=.5
    def __post_init__(self):
        if not self.description.strip(): raise ValueError("Goal description cannot be empty.")
        if not 0 <= self.priority <= 1: raise ValueError("Goal priority must be between 0 and 1.")


@dataclass(frozen=True)
class MemoryEntry:
    description: str
    tags: tuple[str,...]=()
    emotional_weight: float=0.0
    world_time: int=0
    outcome: str="observed"
    def __post_init__(self):
        if not self.description.strip(): raise ValueError("Memory description cannot be empty.")
        if not -1 <= self.emotional_weight <= 1: raise ValueError("Emotional weight must be between -1 and 1.")
        if self.world_time < 0: raise ValueError("World time cannot be negative.")


@dataclass(frozen=True)
class PerceivedEvent:
    """A filtered event as interpreted by one citizen, not objective world truth."""
    description: str
    tags: tuple[str,...]=()
    importance: float=.5
    source_id: str|None=None
    def __post_init__(self):
        if not self.description.strip(): raise ValueError("Event description cannot be empty.")
        if not 0 <= self.importance <= 1: raise ValueError("Importance must be between 0 and 1.")


@dataclass(frozen=True)
class ActionOption:
    name: str
    need_relief: Mapping[NeedType,float]=field(default_factory=dict)
    goal_tags: tuple[str,...]=()
    personality_affinity: Mapping[str,float]=field(default_factory=dict)
    risk: float=0.0
    energy_cost: float=0.0
    memory_tags: tuple[str,...]=()
    social: bool=False
    skill_requirements: Mapping[str,float]=field(default_factory=dict)
    identity_tags: tuple[str,...]=()
    def __post_init__(self):
        if not self.name.strip(): raise ValueError("Action name cannot be empty.")
        if not 0 <= self.risk <= 1 or not 0 <= self.energy_cost <= 1:
            raise ValueError("Risk and energy cost must be between 0 and 1.")
        for value in self.need_relief.values():
            if not -100 <= value <= 100: raise ValueError("Need relief must be between -100 and 100.")
        for domain,value in self.skill_requirements.items():
            if not domain.strip(): raise ValueError("Skill domains cannot be empty.")
            if not 0 <= value <= 1: raise ValueError("Skill requirements must be between 0 and 1.")
        for trait,value in self.personality_affinity.items():
            if trait not in Personality().as_dict(): raise ValueError(f"Unknown trait: {trait}")
            if not -1 <= value <= 1: raise ValueError("Affinity must be between -1 and 1.")


@dataclass(frozen=True)
class Decision:
    action: ActionOption
    score: float
    reasoning: tuple[str,...]
    alternatives: tuple[tuple[str,float],...]=()
