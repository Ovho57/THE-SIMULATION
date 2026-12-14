"""Explicit episodic records linking expectations to observed outcomes."""
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class ExperienceRecord:
    action: str
    predicted_outcome: float
    actual_outcome: float
    prediction_error: float
    world_time: int
    outcome_description: str
    lesson: str

    def __post_init__(self):
        if not self.action.strip() or not self.outcome_description.strip() or not self.lesson.strip():
            raise ValueError("Experience text fields cannot be empty.")
        if not -1 <= self.predicted_outcome <= 1 or not -1 <= self.actual_outcome <= 1:
            raise ValueError("Experience outcomes must be between -1 and 1.")
        if self.world_time < 0:
            raise ValueError("World time cannot be negative.")
        expected_error = self.actual_outcome - self.predicted_outcome
        if abs(self.prediction_error - expected_error) > 1e-9:
            raise ValueError("Prediction error must equal actual minus predicted outcome.")


class ExperienceHistory:
    """A bounded, chronological record of what a citizen expected and observed."""

    def __init__(self, capacity: int = 100):
        if capacity < 1:
            raise ValueError("Experience history capacity must be at least 1.")
        self._records = deque(maxlen=capacity)

    def record(self, action: str, predicted_outcome: float, actual_outcome: float,
               world_time: int, outcome_description: str) -> ExperienceRecord:
        error = actual_outcome - predicted_outcome
        if error > 0.1:
            lesson = "The outcome was better than expected; revise future expectations upward cautiously."
        elif error < -0.1:
            lesson = "The outcome was worse than expected; reconsider the assumptions behind this action."
        else:
            lesson = "The outcome was close to the prediction; retain the current estimate provisionally."
        item = ExperienceRecord(
            action, predicted_outcome, actual_outcome, error, world_time,
            outcome_description, lesson,
        )
        self._records.append(item)
        return item

    def recent(self, limit: int = 5) -> tuple[ExperienceRecord, ...]:
        if limit <= 0:
            return ()
        return tuple(list(self._records)[-limit:][::-1])

    def __len__(self) -> int:
        return len(self._records)

    def status(self) -> dict:
        records = self.recent()
        return {
            "count": len(self._records),
            "mean_absolute_prediction_error": round(
                sum(abs(item.prediction_error) for item in self._records) / len(self._records), 3
            ) if self._records else None,
            "recent": [
                {
                    "action": item.action,
                    "predicted": round(item.predicted_outcome, 3),
                    "actual": round(item.actual_outcome, 3),
                    "prediction_error": round(item.prediction_error, 3),
                    "world_time": item.world_time,
                    "outcome": item.outcome_description,
                    "lesson": item.lesson,
                }
                for item in records
            ],
        }
