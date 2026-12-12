"""Experience-driven development across a citizen's life course.

This is a deliberately simplified simulation model, not a clinical or biological
model of human development. It changes learned capabilities and preferences,
not a citizen's stable baseline personality.
"""
from dataclasses import dataclass, field
from enum import Enum
from collections import deque


class LifeStage(str, Enum):
    INFANCY = "infancy"          # 0-2
    CHILDHOOD = "childhood"      # 3-11
    ADOLESCENCE = "adolescence"  # 12-17
    ADULTHOOD = "adulthood"      # 18-64
    OLDER_ADULTHOOD = "older_adulthood"  # 65+


def stage_for_age(age_years: float) -> LifeStage:
    if age_years < 0:
        raise ValueError("Age cannot be negative.")
    if age_years < 3:
        return LifeStage.INFANCY
    if age_years < 12:
        return LifeStage.CHILDHOOD
    if age_years < 18:
        return LifeStage.ADOLESCENCE
    if age_years < 65:
        return LifeStage.ADULTHOOD
    return LifeStage.OLDER_ADULTHOOD


@dataclass(frozen=True)
class DevelopmentExperience:
    """A meaningful learning event supplied by the world or a social interaction."""
    domain: str
    outcome: float
    intensity: float = 0.5
    source_type: str = "self"  # self, caregiver, peer, community
    description: str = ""
    world_time: int = 0

    def __post_init__(self):
        if not self.domain.strip():
            raise ValueError("Experience domain cannot be empty.")
        if not 0 <= self.outcome <= 1:
            raise ValueError("Outcome must be between 0 and 1.")
        if not 0 <= self.intensity <= 1:
            raise ValueError("Intensity must be between 0 and 1.")
        if self.source_type not in {"self", "caregiver", "peer", "community"}:
            raise ValueError("Unknown experience source_type.")
        if self.world_time < 0:
            raise ValueError("world_time cannot be negative.")


@dataclass(frozen=True)
class DevelopmentRecord:
    age_years: float
    stage: LifeStage
    domain: str
    outcome: float
    source_type: str
    description: str


@dataclass
class DevelopmentMind:
    """Tracks gradual, experience-based growth without scripting a fixed identity."""
    age_years: float
    skills: dict[str, float] = field(default_factory=dict)
    interests: dict[str, float] = field(default_factory=dict)
    habits: dict[str, float] = field(default_factory=dict)
    exposure_counts: dict[str, int] = field(default_factory=dict)
    history: deque = field(default_factory=lambda: deque(maxlen=200))

    def __post_init__(self):
        if self.age_years < 0:
            raise ValueError("Age cannot be negative.")
        for collection in (self.skills, self.interests, self.habits):
            for value in collection.values():
                if not 0 <= value <= 1:
                    raise ValueError("Development values must be between 0 and 1.")

    @property
    def life_stage(self) -> LifeStage:
        return stage_for_age(self.age_years)

    def advance(self, years_elapsed: float,
                experiences: tuple[DevelopmentExperience, ...] = ()) -> list[DevelopmentRecord]:
        """Advance simulated age and apply only the experiences explicitly supplied.

        The caller/world decides when time passes and which experiences occurred.
        Merely aging does not grant skills, interests, habits, or life events.
        """
        if years_elapsed < 0:
            raise ValueError("years_elapsed cannot be negative.")
        self.age_years += years_elapsed
        records = []
        for experience in experiences:
            record = self._apply_experience(experience)
            records.append(record)
        return records

    def learn(self, experience: DevelopmentExperience) -> DevelopmentRecord:
        """Apply one experience without advancing age."""
        return self._apply_experience(experience)

    def _apply_experience(self, experience: DevelopmentExperience) -> DevelopmentRecord:
        stage = self.life_stage
        # Earlier stages are more experience-sensitive in this simplified model,
        # while adults and older citizens remain capable of learning.
        stage_rate = {
            LifeStage.INFANCY: 1.00,
            LifeStage.CHILDHOOD: 0.90,
            LifeStage.ADOLESCENCE: 0.75,
            LifeStage.ADULTHOOD: 0.55,
            LifeStage.OLDER_ADULTHOOD: 0.45,
        }[stage]
        source_rate = {
            "self": 0.85,
            "caregiver": 1.00,
            "peer": 0.90,
            "community": 0.80,
        }[experience.source_type]
        rate = (0.04 + 0.12 * experience.intensity) * stage_rate * source_rate

        domain = experience.domain.strip().lower()
        old_skill = self.skills.get(domain, 0.0)
        self.skills[domain] = max(0.0, min(1.0,
            old_skill + rate * (experience.outcome - old_skill)))

        old_interest = self.interests.get(domain, 0.5)
        interest_target = 0.15 + 0.85 * experience.outcome
        interest_rate = rate * 0.45
        self.interests[domain] = max(0.0, min(1.0,
            old_interest + interest_rate * (interest_target - old_interest)))

        self.exposure_counts[domain] = self.exposure_counts.get(domain, 0) + 1
        # Repeated constructive practice strengthens a habit; a poor or harmful
        # outcome does not automatically become a habit.
        old_habit = self.habits.get(domain, 0.0)
        if experience.outcome >= 0.5:
            habit_target = min(1.0, self.exposure_counts[domain] / 8.0)
            self.habits[domain] = old_habit + rate * 0.35 * (habit_target - old_habit)

        record = DevelopmentRecord(
            self.age_years, stage, domain, experience.outcome,
            experience.source_type, experience.description
        )
        self.history.append(record)
        return record

    def status(self) -> dict:
        return {
            "age_years": round(self.age_years, 2),
            "life_stage": self.life_stage.value,
            "skills": dict(self.skills),
            "interests": dict(self.interests),
            "habits": dict(self.habits),
            "exposure_counts": dict(self.exposure_counts),
            "development_records": len(self.history),
        }
