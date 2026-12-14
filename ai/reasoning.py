"""Per-citizen action forecasting and prediction-error learning."""
from dataclasses import dataclass, field
from ai.models import ActionOption, NeedState, Personality, EmotionState

@dataclass
class ActionForecaster:
    observations: dict[str, tuple[int, float]] = field(default_factory=dict)
    prediction_errors: dict[str, tuple[int, float]] = field(default_factory=dict)

    def forecast(self, action: ActionOption, needs: NeedState, personality: Personality,
                 emotions: EmotionState | None = None) -> dict[str, float]:
        benefit = max(-1.0, min(1.0, sum(
            needs.urgency(need) / 100.0 * relief / 100.0
            for need, relief in action.need_relief.items())))
        fear = emotions.fear if emotions else 0.0
        risk_cost = action.risk * (0.25 + personality.caution * 0.25 + fear * 0.15)
        risk_cost += action.energy_cost * 0.15
        baseline = max(-1.0, min(1.0, benefit - risk_cost))
        count, average = self.observations.get(action.name, (0, 0.0))
        confidence = count / (count + 4.0) if count else 0.0
        blended = baseline * (1.0 - 0.65 * confidence) + average * 0.65 * confidence
        error_count, mean_error = self.prediction_errors.get(action.name, (0, 0.0))
        calibration = error_count / (error_count + 4.0) if error_count else 0.0
        predicted = max(-1.0, min(1.0, blended + mean_error * calibration))
        return {"predicted_outcome": predicted, "expected_benefit": benefit,
                "risk_cost": risk_cost, "confidence": max(confidence, calibration),
                "expected_utility": predicted}

    def learn(self, action_name: str, predicted_outcome: float, actual_outcome: float) -> float:
        if not action_name.strip() or not -1 <= predicted_outcome <= 1 or not -1 <= actual_outcome <= 1:
            raise ValueError("Action name and outcomes must be valid; outcomes are in [-1, 1]")
        count, average = self.observations.get(action_name, (0, 0.0))
        count += 1
        self.observations[action_name] = (count, average + (actual_outcome - average) / count)
        error = actual_outcome - predicted_outcome
        count, average = self.prediction_errors.get(action_name, (0, 0.0))
        count += 1
        self.prediction_errors[action_name] = (count, average + (error - average) / count)
        return abs(error)

    def status(self) -> dict:
        return {"observations": {k: {"count": n, "average_outcome": round(v, 3)} for k, (n, v) in self.observations.items()},
                "prediction_errors": {k: {"count": n, "mean_error": round(v, 3)} for k, (n, v) in self.prediction_errors.items()}}
