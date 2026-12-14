"""Matched integration probe for autobiographical influence in the real First Dawn loop.

Run: python -m experiments.first_dawn_history_integration
This tests action selection in the actual world lifecycle. It is a functional
causal probe, not a consciousness test or a model of human development.
"""
import json

from ai.identity import LifeEvent
from ai.models import NeedType
from world.life import run_citizen_life_cycle
from world.scenario import create_origin_world


def _run(condition: str, seed: int = 17) -> dict:
    world, _engine = create_origin_world(seed=seed)
    # Hold the starting world, clock, needs, personality, skills and other
    # agent state constant. Only Ena's accessible autobiographical episode
    # differs between matched copies.
    world.calendar.hour = 18  # Socialise is available in the real action menu.
    ena = world.citizens["c02"].agent
    ena.identity.values.clear()
    ena.identity.preferences.clear()
    ena.identity.interests.clear()
    ena.identity.history.clear()
    ena.identity.current_world_time = world.calendar.absolute_hour
    # Match the decision context and remove thirst as a competing urgent need.
    # Social pressure makes the community-tagged action genuinely relevant.
    ena.needs.values[NeedType.THIRST] = 100.0
    ena.needs.values[NeedType.SOCIAL] = 65.0

    if condition != "control":
        valence = 1.0 if condition == "supportive" else -1.0
        ena.identity.record_event(LifeEvent(
            description=f"A formative {condition} community experience.",
            tags=("community",),
            world_time=max(0, world.calendar.absolute_hour - 24),
            valence=valence,
            importance=0.9,
        ))
        # Remove the summary update so the comparison isolates episode recall,
        # not the slower preference summary also written by record_event().
        ena.identity.preferences.clear()

    events = run_citizen_life_cycle(world, world.calendar.absolute_hour)
    ena_event = next(
        event.description for event in events
        if "Ena chose to" in event.description
    )
    return {
        "condition": condition,
        "ena_action": ena.last_decision.action.name,
        "decision_reasons": list(ena.last_decision.reasoning),
        "event": ena_event,
        "social_need_after": round(ena.needs.satisfaction(NeedType.SOCIAL), 2),
        "history_count": len(ena.identity.history),
        "formative_episode_retained": any(
            episode.description.startswith("A formative")
            for episode in ena.identity.history
        ),
    }


def evaluate(seed: int = 17) -> dict:
    if seed < 0:
        raise ValueError("Seed must be non-negative.")
    runs = [_run(condition, seed) for condition in
            ("control", "supportive", "adverse")]
    actions = {item["condition"]: item["ena_action"] for item in runs}
    return {
        "experiment": "First Dawn autobiographical action-selection integration",
        "seed": seed,
        "matched_starting_world": True,
        "conditions": runs,
        "episode_recall_changed_action": len(set(actions.values())) > 1,
        "interpretation": (
            "The probe uses the real First Dawn citizen lifecycle and action menu. "
            "Only one citizen's accessible episode differs; initial identity summaries "
            "are cleared and matched. A changed action is evidence of functional "
            "influence in this implementation, not evidence of subjective experience. "
            "A single seed and one decision do not establish robust effects."
        ),
    }


def main():
    print(json.dumps(evaluate(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
