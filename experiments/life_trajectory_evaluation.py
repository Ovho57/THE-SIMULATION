"""Paired evaluation of history-dependent citizen life trajectories.

This is a controlled decision experiment, not a full-world simulation or a
consciousness test. Citizens share personality, needs and available actions;
only their formative histories differ. A matched ablation removes identity
history from scoring to test whether observed divergence depends on it.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass

from ai.decision import score_action
from ai.identity import IdentityProfile, LifeEvent
from ai.models import ActionOption, EmotionState, NeedState, Personality


SOCIAL_ACTION = ActionOption(
    "Visit community",
    memory_tags=("community", "friendship"),
    identity_tags=("community", "friendship"),
)
CRAFT_ACTION = ActionOption(
    "Practise craft",
    memory_tags=("craft", "independence"),
    identity_tags=("craft", "independence"),
)
ACTIONS = (SOCIAL_ACTION, CRAFT_ACTION)


@dataclass
class CitizenTrial:
    name: str
    identity: IdentityProfile
    actions: list[str]


def _seed_identity(kind: str) -> IdentityProfile:
    identity = IdentityProfile()
    if kind == "social":
        episodes = (
            ("A neighbour helped when I needed support", ("community", "friendship"), 0.9),
            ("A shared meal made the day easier", ("community", "friendship"), 0.8),
            ("A companion kept an important promise", ("community", "friendship"), 0.9),
            ("Working together solved a difficult problem", ("community", "friendship"), 0.8),
            ("A neighbour offered useful help", ("community", "friendship"), 0.7),
            ("A friend listened carefully", ("community", "friendship"), 0.9),
            ("The group shared scarce supplies fairly", ("community", "friendship"), 0.8),
            ("A companion helped during bad weather", ("community", "friendship"), 0.9),
        )
        counter = ("A difficult solo task was completed", ("craft", "independence"), 0.2)
    elif kind == "solitary":
        episodes = (
            ("A neighbour broke an important promise", ("community", "friendship"), -0.9),
            ("A group ignored a request for help", ("community", "friendship"), -0.8),
            ("A companion took shared supplies unfairly", ("community", "friendship"), -0.9),
            ("A meeting ended in an argument", ("community", "friendship"), -0.8),
            ("A neighbour spread an inaccurate report", ("community", "friendship"), -0.7),
            ("A companion refused to cooperate", ("community", "friendship"), -0.9),
            ("A group decision caused a setback", ("community", "friendship"), -0.8),
            ("A trusted person failed to keep a promise", ("community", "friendship"), -0.9),
        )
        counter = ("A careful craft project succeeded", ("craft", "independence"), 0.8)
    elif kind == "neutral":
        episodes = ()
        counter = None
    else:
        raise ValueError(f"Unknown formative-history condition: {kind}")

    for index, (description, tags, valence) in enumerate(episodes):
        identity.record_event(LifeEvent(description, tags, index, valence, 0.9))
    if counter is not None:
        identity.record_event(LifeEvent(counter[0], counter[1], 8, counter[2], 0.3))
    return identity


def _choose(identity: IdentityProfile | None, world_time: int) -> str:
    """Choose from the same menu using identical non-history state."""
    scored = []
    for index, action in enumerate(ACTIONS):
        score, _ = score_action(
            action,
            NeedState(),
            Personality(sociability=0.0),
            (),
            EmotionState(),
            identity=identity,
        )
        scored.append((score, -index, action.name))
    return max(scored)[2]


def run_evaluation(days: int = 24) -> dict:
    if days < 1 or days > 365:
        raise ValueError("days must be between 1 and 365")

    conditions = ("social", "solitary", "neutral")
    personalized = {
        kind: CitizenTrial(kind, _seed_identity(kind), [])
        for kind in conditions
    }
    ablated = {kind: [] for kind in conditions}

    for day in range(9, 9 + days):
        for kind, trial in personalized.items():
            action_name = _choose(trial.identity, day)
            trial.actions.append(action_name)
            chosen = next(action for action in ACTIONS if action.name == action_name)
            # Matched, mild positive outcome for either available activity.
            # This prevents the experiment from hard-coding a group-specific
            # reward after choices have been made.
            trial.identity.record_event(LifeEvent(
                f"Completed {action_name.lower()} during the shared trial",
                chosen.identity_tags,
                day,
                0.05,
                0.35,
            ))
            # History ablation: retain the same current state and action menu,
            # but remove personal history from the action scorer.
            ablated[kind].append(_choose(None, day))

    sequences = {kind: trial.actions for kind, trial in personalized.items()}
    baseline = sequences["neutral"]
    affected = sum(
        sequences[kind][index] != baseline[index]
        for kind in ("social", "solitary")
        for index in range(days)
    )
    total_comparisons = 2 * days
    distinct_paths = len({tuple(path) for path in sequences.values()})
    ablated_paths = len({tuple(path) for path in ablated.values()})

    return {
        "experiment": "paired_personal_history_trajectory",
        "days": days,
        "conditions": {
            kind: {
                "actions": path,
                "social_choices": path.count("Visit community"),
                "craft_choices": path.count("Practise craft"),
                "final_preferences": {
                    tag: round(value, 4)
                    for tag, value in personalized[kind].identity.preferences.items()
                },
                "retained_history_events": len(personalized[kind].identity.history),
            }
            for kind, path in sequences.items()
        },
        "metrics": {
            "distinct_personalized_trajectories": distinct_paths,
            "history_affected_decisions_vs_neutral": affected,
            "history_affected_decision_fraction": round(
                affected / total_comparisons, 4
            ),
            "distinct_ablated_trajectories": ablated_paths,
            "ablation_sequences_identical": ablated_paths == 1,
        },
        "interpretation": (
            "In this controlled toy environment, formative history can alter "
            "action selection when it is available to the scorer. This does "
            "not establish realistic social behaviour, long-term adaptation "
            "in the full world, or subjective experience."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=24)
    args = parser.parse_args()
    print(json.dumps(run_evaluation(args.days), indent=2))


if __name__ == "__main__":
    main()
