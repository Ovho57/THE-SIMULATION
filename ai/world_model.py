"""Small, experience-trained causal model of other citizens.

The model learns which actions occupations tend to take at different hours,
what shared-resource changes follow those actions, and how accurate its own
action predictions were. It is deliberately bounded and explainable.
"""
from dataclasses import dataclass, field
from collections import defaultdict


def _hour_bucket(hour: int) -> str:
    if 22 <= hour or hour < 6:
        return "sleep"
    if 7 <= hour < 16:
        return "work"
    if hour in {6, 12, 18}:
        return "meal"
    if 17 <= hour < 22:
        return "social"
    return "other"


@dataclass
class CitizenWorldModel:
    action_counts: dict[str, dict[str, int]] = field(default_factory=dict)
    effect_stats: dict[str, dict[str, tuple[int, float]]] = field(default_factory=dict)
    pending_predictions: dict[str, dict[str, float]] = field(default_factory=dict)
    prediction_count: int = 0
    brier_total: float = 0.0
    correct_predictions: int = 0
    observations: int = 0

    @staticmethod
    def _key(occupation: str, hour: int) -> str:
        return f"{occupation.lower()}|{_hour_bucket(hour)}"

    @staticmethod
    def _effect_key(occupation: str, action: str) -> str:
        return f"{occupation.lower()}|{action.lower()}"

    def predict_action(self, citizen_id: str, occupation: str, hour: int,
                       prior: dict[str, float]) -> dict[str, float]:
        """Blend a schedule/need prior with this citizen's observed behaviour."""
        key = self._key(occupation, hour)
        counts = self.action_counts.get(key, {})
        total = sum(counts.values())
        prior_total = sum(max(0.0, value) for value in prior.values())
        if prior_total <= 0:
            prior = {"Rest": 1.0}
            prior_total = 1.0
        prior = {name: max(0.0, value) / prior_total for name, value in prior.items()}
        names = set(prior) | set(counts)
        confidence = total / (total + 8.0) if total else 0.0
        learned_total = total + 2.0
        probabilities = {}
        for name in names:
            empirical = (counts.get(name, 0) + 1.0) / learned_total
            probabilities[name] = (
                prior.get(name, 0.0) * (1.0 - confidence)
                + empirical * confidence
            )
        normalizer = sum(probabilities.values()) or 1.0
        probabilities = {name: value / normalizer for name, value in probabilities.items()}
        self.pending_predictions[f"{citizen_id}|{hour}"] = probabilities
        if len(self.pending_predictions) > 256:
            self.pending_predictions.pop(next(iter(self.pending_predictions)))
        return probabilities

    def observe_action(self, citizen_id: str, occupation: str, hour: int,
                       action: str, resource_deltas: dict[str, float]) -> None:
        """Learn an observed action and the shared-resource changes that followed."""
        key = self._key(occupation, hour)
        counts = self.action_counts.setdefault(key, {})
        counts[action] = counts.get(action, 0) + 1
        prediction = self.pending_predictions.pop(f"{citizen_id}|{hour}", None)
        if prediction:
            names = set(prediction) | {action}
            self.brier_total += sum(
                (prediction.get(name, 0.0) - (1.0 if name == action else 0.0)) ** 2
                for name in names
            )
            self.prediction_count += 1
            self.correct_predictions += int(
                max(prediction, key=prediction.get) == action
            )
        self.observations += 1
        effect_key = self._effect_key(occupation, action)
        effects = self.effect_stats.setdefault(effect_key, {})
        for resource, delta in resource_deltas.items():
            count, average = effects.get(resource, (0, 0.0))
            count += 1
            effects[resource] = (count, average + (float(delta) - average) / count)

    def expected_effects(self, occupation: str, action: str) -> dict[str, float]:
        return {
            resource: average
            for resource, (count, average) in self.effect_stats.get(
                self._effect_key(occupation, action), {}
            ).items()
            if count > 0
        }

    def effect_confidence(self, occupation: str, action: str, resource: str) -> float:
        count, _ = self.effect_stats.get(
            self._effect_key(occupation, action), {}
        ).get(resource, (0, 0.0))
        return count / (count + 5.0) if count else 0.0

    def status(self) -> dict:
        return {
            "observations": self.observations,
            "prediction_count": self.prediction_count,
            "accuracy": round(self.correct_predictions / self.prediction_count, 3)
            if self.prediction_count else None,
            "brier_score": round(self.brier_total / self.prediction_count, 4)
            if self.prediction_count else None,
            "learned_action_contexts": len(self.action_counts),
            "learned_action_effects": len(self.effect_stats),
        }
