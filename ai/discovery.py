"""Curiosity and evidence-based discovery for individual citizens."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class AnomalyObservation:
    description: str
    actual_value: float
    expected_value: float
    deviation: float
    strength: float
    world_time: int

    def __post_init__(self):
        if not self.description.strip():
            raise ValueError("Anomaly description cannot be empty.")
        if not 0.0 <= self.strength <= 1.0:
            raise ValueError("Anomaly strength must be between 0 and 1.")
        if self.world_time < 0:
            raise ValueError("World time cannot be negative.")


@dataclass
class DiscoveryHypothesis:
    proposition: str
    confidence: float = 0.5
    supporting_evidence: int = 0
    contradicting_evidence: int = 0

    def __post_init__(self):
        if not self.proposition.strip():
            raise ValueError("Hypothesis cannot be empty.")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Confidence must be between 0 and 1.")
        if self.supporting_evidence < 0 or self.contradicting_evidence < 0:
            raise ValueError("Evidence counts cannot be negative.")

    def evaluate(self, evidence_strength: float, learning_rate: float = 0.15):
        """Update confidence; positive evidence supports, negative contradicts."""
        if not -1.0 <= evidence_strength <= 1.0:
            raise ValueError("Evidence strength must be between -1 and 1.")
        if not 0.0 < learning_rate <= 1.0:
            raise ValueError("Learning rate must be in (0, 1].")
        target = (evidence_strength + 1.0) / 2.0
        self.confidence += learning_rate * (target - self.confidence)
        if evidence_strength > 0:
            self.supporting_evidence += 1
        elif evidence_strength < 0:
            self.contradicting_evidence += 1


@dataclass
class DiscoveryMind:
    """A lightweight, explainable curiosity and hypothesis system."""
    curiosity: float = 0.5
    anomaly_threshold: float = 1.0
    max_observations: int = 100
    observations: list[AnomalyObservation] = field(default_factory=list)
    hypotheses: dict[str, DiscoveryHypothesis] = field(default_factory=dict)

    def __post_init__(self):
        if not 0.0 <= self.curiosity <= 1.0:
            raise ValueError("Curiosity must be between 0 and 1.")
        if self.anomaly_threshold <= 0:
            raise ValueError("Anomaly threshold must be positive.")
        if self.max_observations < 1:
            raise ValueError("Observation capacity must be at least 1.")

    def observe(self, description: str, actual_value: float,
                expected_value: float, tolerance: float, world_time: int = 0):
        """Compare an observation with a world-supplied expectation.

        The world supplies the baseline and tolerance. The citizen only detects
        and remembers deviations; it does not get privileged access to world truth.
        """
        if not description.strip():
            raise ValueError("Observation description cannot be empty.")
        if tolerance <= 0:
            raise ValueError("Tolerance must be positive.")
        if world_time < 0:
            raise ValueError("World time cannot be negative.")
        deviation = actual_value - expected_value
        normalized = abs(deviation) / tolerance
        strength = min(1.0, normalized / self.anomaly_threshold)
        if normalized < self.anomaly_threshold:
            return None
        observation = AnomalyObservation(
            description, actual_value, expected_value, deviation, strength, world_time
        )
        self.observations.append(observation)
        if len(self.observations) > self.max_observations:
            self.observations.pop(0)
        self.curiosity = min(1.0, self.curiosity + 0.08 * strength)
        return observation

    def add_hypothesis(self, proposition: str, confidence: float = 0.5):
        if proposition in self.hypotheses:
            raise ValueError("Hypothesis already exists.")
        hypothesis = DiscoveryHypothesis(proposition, confidence)
        self.hypotheses[proposition] = hypothesis
        return hypothesis

    def evaluate_hypothesis(self, proposition: str, evidence_strength: float):
        if proposition not in self.hypotheses:
            self.add_hypothesis(proposition)
        self.hypotheses[proposition].evaluate(evidence_strength)

    def investigation_interest(self, difficulty: float = 0.5) -> float:
        if not 0.0 <= difficulty <= 1.0:
            raise ValueError("Difficulty must be between 0 and 1.")
        return self.curiosity * (1.0 - difficulty)

    def status(self) -> dict:
        return {
            "curiosity": round(self.curiosity, 3),
            "anomalies_observed": len(self.observations),
            "hypotheses": {
                name: {
                    "confidence": round(item.confidence, 3),
                    "supporting_evidence": item.supporting_evidence,
                    "contradicting_evidence": item.contradicting_evidence,
                }
                for name, item in self.hypotheses.items()
            },
        }
