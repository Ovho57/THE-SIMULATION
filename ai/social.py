"""Lightweight relationship memory and trust-weighted information exchange."""
from dataclasses import dataclass, field


@dataclass
class Relationship:
    citizen_id: str
    familiarity: float = 0.0
    trust: float = 0.0
    interactions: int = 0
    last_interaction: int = 0
    positive_interactions: int = 0
    negative_interactions: int = 0

    def __post_init__(self):
        if not self.citizen_id.strip():
            raise ValueError("Related citizen ID cannot be empty.")
        if not 0.0 <= self.familiarity <= 1.0:
            raise ValueError("Familiarity must be between 0 and 1.")
        if not -1.0 <= self.trust <= 1.0:
            raise ValueError("Trust must be between -1 and 1.")
        if self.interactions < 0 or self.last_interaction < 0:
            raise ValueError("Interaction counts and time cannot be negative.")
        if self.positive_interactions < 0 or self.negative_interactions < 0:
            raise ValueError("Relationship history counts cannot be negative.")
        if self.positive_interactions + self.negative_interactions > self.interactions:
            raise ValueError("Classified interactions cannot exceed total interactions.")

    @property
    def credibility(self) -> float:
        """A modest trust-based weight; even trusted people are not always right."""
        return max(0.1, min(0.9, 0.5 + 0.4 * self.trust))

    @property
    def stage(self) -> str:
        """A cautious, derived social label; one encounter cannot create a bond."""
        if self.interactions == 0:
            return "stranger"
        if self.interactions >= 2 and self.trust <= -0.35:
            return "rival"
        if self.interactions >= 4 and self.familiarity >= 0.4 and self.trust >= 0.3:
            return "friend"
        return "acquaintance"


@dataclass
class SocialMind:
    relationships: dict[str, Relationship] = field(default_factory=dict)

    def relationship(self, citizen_id: str) -> Relationship:
        if citizen_id not in self.relationships:
            self.relationships[citizen_id] = Relationship(citizen_id)
        return self.relationships[citizen_id]

    def record_interaction(self, citizen_id: str, quality: float,
                           world_time: int = 0, learning_rate: float = 0.2):
        if not -1.0 <= quality <= 1.0:
            raise ValueError("Interaction quality must be between -1 and 1.")
        if world_time < 0:
            raise ValueError("World time cannot be negative.")
        if not 0.0 < learning_rate <= 1.0:
            raise ValueError("Learning rate must be in (0, 1].")
        relation = self.relationship(citizen_id)
        relation.trust += learning_rate * (quality - relation.trust)
        relation.trust = max(-1.0, min(1.0, relation.trust))
        relation.familiarity = min(1.0, relation.familiarity + 0.1)
        relation.interactions += 1
        if quality > 0.15:
            relation.positive_interactions += 1
        elif quality < -0.15:
            relation.negative_interactions += 1
        relation.last_interaction = world_time
        return relation

    def weigh_testimony(self, citizen_id: str, evidence_strength: float) -> float:
        if not -1.0 <= evidence_strength <= 1.0:
            raise ValueError("Evidence strength must be between -1 and 1.")
        relation = self.relationship(citizen_id)
        return evidence_strength * relation.credibility

    def status(self) -> dict:
        return {
            citizen_id: {
                "stage": item.stage,
                "familiarity": round(item.familiarity, 3),
                "trust": round(item.trust, 3),
                "credibility": round(item.credibility, 3),
                "interactions": item.interactions,
                "positive_interactions": item.positive_interactions,
                "negative_interactions": item.negative_interactions,
                "last_interaction": item.last_interaction,
            }
            for citizen_id, item in self.relationships.items()
        }
