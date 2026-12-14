"""Paired evaluation of history-dependent citizen life trajectories.

The paired control preserves accumulated preferences, values and interests
while removing episodic recall. This isolates the additional contribution of
retrievable autobiographical episodes more cleanly than removing the entire
identity profile. This is a controlled decision experiment, not a full-world
simulation or a consciousness test.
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
PERSONALITY = Personality(sociability=0.0)
NEEDS = NeedState()
EMOTIONS = EmotionState()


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
    # Match accumulated identity summaries across conditions. This isolates
    # the additional effect of retrievable episodes rather than allowing the
    # same formative events to influence both preferences and episodic recall.
    identity.preferences.clear()
    identity.values.clear()
    identity.interests.clear()
    return identity


def _copy_without_episodes(identity: IdentityProfile) -> IdentityProfile:
    """Copy accumulated identity summaries but remove episodic records."""
    return IdentityProfile(
        biography=identity.biography,
        values=dict(identity.values),
        preferences=dict(identity.preferences),
        interests=set(identity.interests),
        history=[],
        history_limit=identity.history_limit,
        current_world_time=identity.current_world_time,
    )


def _choose(identity: IdentityProfile, include_episodes: bool) -> str:
    """Choose from the same action menu and non-history state."""
    scoring_identity = identity if include_episodes else _copy_without_episodes(identity)
    scored = []
    for index, action in enumerate(ACTIONS):
        score, _ = score_action(
            action, NEEDS, PERSONALITY, (), EMOTIONS,
            identity=scoring_identity,
        )
        scored.append((score, -index, action.name))
    return max(scored)[2]


def _run_branch(identity: IdentityProfile, days: int,
                include_episodes: bool) -> list[str]:
    actions_taken = []
    for day in range(9, 9 + days):
        action_name = _choose(identity, include_episodes)
        actions_taken.append(action_name)
        chosen = next(action for action in ACTIONS if action.name == action_name)
        identity.record_event(LifeEvent(
            f"Completed {action_name.lower()} during the shared trial",
            chosen.identity_tags, day, 0.05, 0.35,
        ))
    return actions_taken


def run_evaluation(days: int = 24) -> dict:
    if days < 1 or days > 365:
        raise ValueError("days must be between 1 and 365")

    conditions = ("social", "solitary", "neutral")
    results = {}
    changed_decisions = 0
    compared_decisions = 0

    for kind in conditions:
        starting_identity = _seed_identity(kind)
        full_identity = _copy_without_episodes(starting_identity)
        full_identity.history = list(starting_identity.history)
        ablated_identity = _copy_without_episodes(starting_identity)

        full_actions = _run_branch(full_identity, days, True)
        ablated_actions = _run_branch(ablated_identity, days, False)
        changed = sum(a != b for a, b in zip(full_actions, ablated_actions))
        changed_decisions += changed
        compared_decisions += days

        results[kind] = {
            "actions": full_actions,
            "ablated_actions": ablated_actions,
            "social_choices": full_actions.count("Visit community"),
            "craft_choices": full_actions.count("Practise craft"),
            "decisions_changed_by_episode_recall": changed,
            "final_preferences": {
                tag: round(value, 4)
                for tag, value in full_identity.preferences.items()
            },
            "retained_history_events": len(full_identity.history),
        }

    personalized_paths = {tuple(results[k]["actions"]) for k in conditions}
    ablated_paths = {tuple(results[k]["ablated_actions"]) for k in conditions}

    return {
        "experiment": "paired_personal_history_trajectory",
        "days": days,
        "conditions": results,
        "metrics": {
            "distinct_personalized_trajectories": len(personalized_paths),
            "distinct_episodic_ablation_trajectories": len(ablated_paths),
            "decisions_changed_by_episode_recall": changed_decisions,
            "decision_change_fraction": round(changed_decisions / compared_decisions, 4),
            "episodic_ablation_paths_identical": len(ablated_paths) == 1,
        },
        "control_definition": (
            "All conditions begin with identical neutral preference, value "
            "and interest summaries. The ablation removes retrievable episodic "
            "records; both branches then update preferences from their own "
            "trial outcomes."
        ),
        "interpretation": (
            "A difference between paired branches estimates the contribution "
            "of episodic recall when initial identity summaries are matched "
            "in this simplified decision model. It does not establish realistic "
            "social development, general intelligence, or subjective experience."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=24)
    args = parser.parse_args()
    print(json.dumps(run_evaluation(args.days), indent=2))


if __name__ == "__main__":
    main()
