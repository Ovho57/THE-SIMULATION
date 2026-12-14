"""Bounded, context-aware look-ahead planning for citizen agents.

The planner simulates need changes plus a small, explicit forecast of settlement
resources, local deposits, weather and social conditions. It is deliberately
not a duplicate world engine: uncertain future events are represented as
estimates and citizens re-plan after each real action.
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
    """Compare short action sequences with a bounded beam search."""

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
        self.last_context_summary: dict = {}

    @staticmethod
    def _transition(needs: NeedState, action: ActionOption) -> NeedState:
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
        changes = [
            after.satisfaction(need) - before.satisfaction(need)
            for need in NeedType
        ]
        return max(-0.35, min(0.35, sum(changes) / (len(changes) * 100.0)))

    @staticmethod
    def _copy_context(context: dict | None) -> dict:
        context = context or {}
        return {
            "resources": dict(context.get("resources", {})),
            "local_deposits": dict(context.get("local_deposits", {})),
            "weather": context.get("weather", "unknown"),
            "season": context.get("season", "unknown"),
            "social_quality": float(context.get("social_quality", 0.0)),
            "social_partner": context.get("social_partner"),
            "action_effects": {
                action: dict(effects)
                for action, effects in context.get("action_effects", {}).items()
            },
            "action_requirements": {
                action: dict(requirements)
                for action, requirements in context.get("action_requirements", {}).items()
            },
            "weather_work_factor": float(context.get("weather_work_factor", 1.0)),
            "weather_base_factor": float(context.get("weather_base_factor", context.get("weather_work_factor", 1.0))),
            "weather_forecast": [dict(item) for item in context.get("weather_forecast", [])],
            "other_agent_resource_deltas": [dict(item) for item in context.get("other_agent_resource_deltas", [])],
            "world_model_status": dict(context.get("world_model_status", {})),
        }

    @staticmethod
    def _apply_context_action(context: dict, action: ActionOption) -> tuple[dict, float, bool]:
        """Return next context, estimated world value and whether action remains feasible."""
        next_context = FuturePlanner._copy_context(context)
        name = action.name
        requirements = next_context["action_requirements"].get(name, {})
        for resource, amount in requirements.items():
            if next_context["resources"].get(resource, 0.0) + 1e-9 < amount:
                return next_context, -0.25, False

        effects = next_context["action_effects"].get(name, {})
        world_value = 0.0
        for resource, delta in effects.items():
            before = next_context["resources"].get(resource, 0.0)
            adjusted_delta = float(delta)
            if name == "Work" and resource == "grain" and adjusted_delta > 0:
                base = max(0.01, next_context["weather_base_factor"])
                adjusted_delta *= next_context["weather_work_factor"] / base
            after = max(0.0, before + adjusted_delta)
            next_context["resources"][resource] = after
            # Scarce resources are more valuable; spending the final reserve
            # has a larger forecast cost than using an abundant supply.
            if adjusted_delta < 0:
                scarcity = 1.0 - min(1.0, before / 10.0)
                world_value -= min(0.12, abs(adjusted_delta) * (0.025 + scarcity * 0.06))
            elif adjusted_delta > 0:
                world_value += min(0.08, adjusted_delta * 0.02)

        if name == "Work":
            factor = next_context["weather_work_factor"]
            world_value += (factor - 1.0) * 0.08
        elif name == "Socialise":
            quality = next_context["social_quality"]
            world_value += max(-0.12, min(0.12, quality * 0.12))
            # Estimate a small familiarity/trust shift after the encounter.
            next_context["social_quality"] = max(-1.0, min(1.0, quality + 0.04 * quality))
        return next_context, world_value, True

    def evaluate(self, actions: list[ActionOption], needs: NeedState,
                 personality: Personality, forecaster: ActionForecaster,
                 emotions: EmotionState | None = None,
                 context: dict | None = None) -> dict[str, float]:
        if not actions:
            self.last_plan = None
            self.last_candidates = {}
            self.last_context_summary = {}
            return {}
        initial_context = self._copy_context(context)
        self.last_context_summary = {
            "weather": initial_context["weather"],
            "season": initial_context["season"],
            "resource_stocks": dict(initial_context["resources"]),
            "social_partner": initial_context["social_partner"],
            "social_quality": round(initial_context["social_quality"], 3),
            "weather_forecast": initial_context["weather_forecast"],
            "other_agent_resource_deltas": initial_context["other_agent_resource_deltas"],
            "world_model": initial_context["world_model_status"],
        }
        # Beam entries: simulated needs, simulated world context, action sequence, value.
        beam = [(NeedState(dict(needs.values)), initial_context, tuple(), 0.0)]
        best_by_first: dict[str, FuturePlan] = {}
        for depth in range(self.horizon):
            expanded = []
            discount = self.discount ** depth
            for state, base_world_state, sequence, cumulative in beam:
                world_state = self._copy_context(base_world_state)
                # Advance the estimated environment before this future decision.
                # Other citizens are modelled as independent probabilistic actors;
                # their expected resource use/output is applied to shared stocks.
                if depth < len(world_state["other_agent_resource_deltas"]):
                    for resource, delta in world_state["other_agent_resource_deltas"][depth].items():
                        world_state["resources"][resource] = max(
                            0.0, world_state["resources"].get(resource, 0.0) + float(delta)
                        )
                if depth < len(world_state["weather_forecast"]):
                    forecast = world_state["weather_forecast"][depth]
                    world_state["weather_work_factor"] = float(
                        forecast.get("expected_work_factor", world_state["weather_work_factor"])
                    )
                    world_state["weather"] = forecast.get(
                        "most_likely_weather", world_state["weather"]
                    )
                for action in actions:
                    next_context, world_effect, feasible = self._apply_context_action(world_state, action)
                    if not feasible:
                        continue
                    forecast = forecaster.forecast(action, state, personality, emotions)
                    next_state = self._transition(state, action)
                    state_gain = self._state_value(state, next_state)
                    step_value = forecast["expected_utility"] + state_gain + world_effect
                    next_sequence = sequence + (action.name,)
                    next_total = cumulative + discount * step_value
                    first = next_sequence[0]
                    candidate = FuturePlan(next_sequence, next_total, first)
                    previous = best_by_first.get(first)
                    if previous is None or candidate.expected_utility > previous.expected_utility:
                        best_by_first[first] = candidate
                    expanded.append((next_state, next_context, next_sequence, next_total))
            expanded.sort(key=lambda item: item[3], reverse=True)
            beam = expanded[:self.beam_width]
            if not beam:
                break
        self.last_candidates = {
            name: plan.expected_utility for name, plan in best_by_first.items()
        }
        self.last_plan = (
            max(best_by_first.values(), key=lambda plan: plan.expected_utility)
            if best_by_first else None
        )
        return dict(self.last_candidates)

    def status(self) -> dict:
        plan = None
        if self.last_plan is not None:
            plan = {"actions": self.last_plan.actions,
                    "expected_utility": round(self.last_plan.expected_utility, 3),
                    "first_action": self.last_plan.first_action}
        return {
            "horizon": self.horizon, "beam_width": self.beam_width,
            "model": "needs + shared resources + experience-trained companion action/effect model + probabilistic weather + social estimate",
            "context": self.last_context_summary,
            "last_plan": plan,
            "candidate_scores": {k: round(v, 3) for k, v in self.last_candidates.items()},
        }
