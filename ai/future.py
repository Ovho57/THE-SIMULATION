"""Bounded look-ahead planning over currently available citizen actions.

This is a lightweight need-state model, not a full copy of the world. It assumes
that the supplied actions remain available during the short planning horizon.
Only the first action is executed; citizens re-plan after observing the world.
"""
from dataclasses import dataclass
from ai.models import ActionOption, NeedState, NeedType, Personality, EmotionState
from ai.reasoning import ActionForecaster


@dataclass(frozen=True)
class FuturePlan:
    actions: tuple[str, ...]
    expected_utility: float
    first_action: str


class FuturePlanner:
    """Use bounded beam search to compare short action sequences."""

    def __init__(self, horizon: int = 3, beam_width: int = 12,
                 discount: float = 0.82):
        if horizon < 1 or horizon > 5:
            raise ValueError("Planning horizon must be between 1 and 5.")
        if beam_width < 1 or beam_width > 64:
            raise ValueError("Beam width must be between 1 and 64.")
        if not 0 < discount <= 1:
            raise ValueError("Discount must be in (0, 1].")
        self.horizon = horizon
        self.beam_width = beam_width
        self.discount = discount
        self.last_plan: FuturePlan | None = None
        self.last_candidates: dict[str, float] = {}

    @staticmethod
    def _transition(needs: NeedState, action: ActionOption) -> NeedState:
        """Apply only effects explicitly represented by the action model."""
        next_needs = NeedState(dict(needs.values))
        for need, relief in action.need_relief.items():
            next_needs.change(need, relief)
        if action.energy_cost:
            next_needs.change(NeedType.REST, -action.energy_cost * 12.0)
        if action.risk:
            next_needs.change(NeedType.SAFETY, -action.risk * 5.0)
        return next_needs

    @staticmethod
    def _state_value(before: NeedState, after: NeedState) -> float:
        """Small bounded value for simulated need changes, not a reward oracle."""
        changes = [
            after.satisfaction(need) - before.satisfaction(need)
            for need in NeedType
        ]
        return max(-0.35, min(0.35, sum(changes) / (len(changes) * 100.0)))

    def evaluate(self, actions: list[ActionOption], needs: NeedState,
                 personality: Personality, forecaster: ActionForecaster,
                 emotions: EmotionState | None = None) -> dict[str, float]:
        if not actions:
            self.last_plan = None
            self.last_candidates = {}
            return {}
        # Each beam entry: simulated needs, sequence, discounted cumulative value.
        beam = [(NeedState(dict(needs.values)), tuple(), 0.0)]
        best_by_first: dict[str, FuturePlan] = {}
        for depth in range(self.horizon):
            expanded = []
            discount = self.discount ** depth
            for state, sequence, cumulative in beam:
                for action in actions:
                    forecast = forecaster.forecast(action, state, personality, emotions)
                    next_state = self._transition(state, action)
                    state_gain = self._state_value(state, next_state)
                    step_value = forecast["expected_utility"] + state_gain
                    next_sequence = sequence + (action.name,)
                    next_total = cumulative + discount * step_value
                    first = next_sequence[0]
                    candidate = FuturePlan(next_sequence, next_total, first)
                    previous = best_by_first.get(first)
                    if previous is None or candidate.expected_utility > previous.expected_utility:
                        best_by_first[first] = candidate
                    expanded.append((next_state, next_sequence, next_total))
            expanded.sort(key=lambda item: item[2], reverse=True)
            beam = expanded[:self.beam_width]
            if not beam:
                break
        self.last_candidates = {
            name: plan.expected_utility for name, plan in best_by_first.items()
        }
        if best_by_first:
            self.last_plan = max(best_by_first.values(),
                                 key=lambda plan: plan.expected_utility)
        else:
            self.last_plan = None
        return dict(self.last_candidates)

    def status(self) -> dict:
        plan = None
        if self.last_plan is not None:
            plan = {"actions": self.last_plan.actions,
                    "expected_utility": round(self.last_plan.expected_utility, 3),
                    "first_action": self.last_plan.first_action}
        return {"horizon": self.horizon, "beam_width": self.beam_width,
                "assumption": "currently available actions remain available during the simulated horizon",
                "last_plan": plan,
                "candidate_scores": {k: round(v, 3) for k, v in self.last_candidates.items()}}
