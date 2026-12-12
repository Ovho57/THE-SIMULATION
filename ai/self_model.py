"""Self-model and metacognitive reflection for individual citizens.

These systems model self-representation and reasoning review. They do not
establish subjective consciousness.
"""
from dataclasses import dataclass, field
from collections import deque


@dataclass
class SelfModel:
    """A citizen's revisable representation of their own identity and abilities."""
    identity_statement: str = "I am a person learning about the world."
    roles: set[str] = field(default_factory=set)
    perceived_strengths: set[str] = field(default_factory=set)
    perceived_limitations: set[str] = field(default_factory=set)
    competence: dict[str, float] = field(default_factory=dict)
    autobiographical_notes: deque = field(default_factory=lambda: deque(maxlen=50))

    def __post_init__(self):
        if not self.identity_statement.strip():
            raise ValueError("Identity statement cannot be empty.")
        for value in self.competence.values():
            if not 0 <= value <= 1:
                raise ValueError("Competence estimates must be between 0 and 1.")

    def add_role(self, role: str):
        if not role.strip():
            raise ValueError("Role cannot be empty.")
        self.roles.add(role.strip())

    def add_note(self, note: str):
        if not note.strip():
            raise ValueError("Autobiographical note cannot be empty.")
        self.autobiographical_notes.append(note.strip())

    def update_competence(self, domain: str, outcome: float, rate: float = 0.2):
        if not domain.strip():
            raise ValueError("Competence domain cannot be empty.")
        if not 0 <= outcome <= 1 or not 0 < rate <= 1:
            raise ValueError("Outcome must be 0..1 and rate must be in (0, 1].")
        previous = self.competence.get(domain, 0.5)
        self.competence[domain] = previous + rate * (outcome - previous)
        return self.competence[domain]

    def status(self):
        return {
            "identity_statement": self.identity_statement,
            "roles": sorted(self.roles),
            "perceived_strengths": sorted(self.perceived_strengths),
            "perceived_limitations": sorted(self.perceived_limitations),
            "competence": dict(self.competence),
            "autobiographical_notes": list(self.autobiographical_notes),
        }


@dataclass(frozen=True)
class Reflection:
    action: str
    outcome: str
    lesson: str
    decision_confidence: float
    outcome_score: float | None = None


@dataclass
class Metacognition:
    """A lightweight record of how a citizen reviews its own decisions."""
    reflections: deque = field(default_factory=lambda: deque(maxlen=100))
    uncertainty: float = 0.5

    def __post_init__(self):
        if not 0 <= self.uncertainty <= 1:
            raise ValueError("Uncertainty must be between 0 and 1.")

    def reflect(self, action: str, outcome: str, lesson: str,
                decision_confidence: float, outcome_score: float | None = None):
        if not action.strip() or not outcome.strip() or not lesson.strip():
            raise ValueError("Reflection fields cannot be empty.")
        if not 0 <= decision_confidence <= 1:
            raise ValueError("Decision confidence must be between 0 and 1.")
        if outcome_score is not None and not 0 <= outcome_score <= 1:
            raise ValueError("Outcome score must be between 0 and 1.")

        self.reflections.append(
            Reflection(action, outcome, lesson, decision_confidence, outcome_score)
        )

        # Prefer the world-provided outcome score. Keyword inference is only a
        # fallback for manually written reflections without a measured outcome.
        if outcome_score is not None:
            if outcome_score < 0.4:
                self.uncertainty = min(1.0, self.uncertainty + 0.08)
            elif outcome_score > 0.6:
                self.uncertainty = max(0.0, self.uncertainty - 0.04)
        else:
            negative = any(word in outcome.lower() for word in
                           ("failed", "worse", "lost", "rejected", "harm"))
            positive = any(word in outcome.lower() for word in
                           ("succeeded", "worked", "helped", "improved", "gained"))
            if negative:
                self.uncertainty = min(1.0, self.uncertainty + 0.08)
            elif positive:
                self.uncertainty = max(0.0, self.uncertainty - 0.04)
        return self.reflections[-1]

    def status(self):
        return {
            "uncertainty": round(self.uncertainty, 3),
            "reflection_count": len(self.reflections),
            "recent_reflections": [
                {"action": r.action, "outcome": r.outcome, "lesson": r.lesson,
                 "decision_confidence": r.decision_confidence,
                 "outcome_score": r.outcome_score}
                for r in list(self.reflections)[-5:]
            ],
        }
