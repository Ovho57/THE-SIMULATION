"""Paired learning-vs-fixed-policy evaluation for the Vale of Alder.

Run: python -m experiments.learning_evaluation --days 90
Both groups start from the same deterministic founder scenario. The control
group still acts and experiences the same world rules, but its adaptive skill,
action-outcome and online neural updates are disabled.
"""
import argparse
import json
import re
from collections import defaultdict

from world.scenario import create_founders_world

SUCCESS_PATTERN = re.compile(r"success ([0-9]+(?:\\.[0-9]+)?)")


def _run_group(days: int, learning_enabled: bool) -> dict:
    world, engine = create_founders_world()
    initial_neural_examples = {c.citizen_id: c.agent.neural_model.training_examples
                               for c in world.citizens.values()}
    for citizen in world.citizens.values():
        citizen.agent.learning_enabled = learning_enabled

    total_hours = days * world.calendar.hours_per_day
    early_end = max(1, total_hours // 4)
    late_start = total_hours * 3 // 4
    samples = {"early": defaultdict(list), "late": defaultdict(list)}
    decisions = defaultdict(int)
    travel_arrivals = conversations = 0

    for elapsed in range(1, total_hours + 1):
        for event in engine.tick(1):
            if event.category == "travel_arrival":
                travel_arrivals += 1
            elif event.category == "conversation":
                conversations += 1
            elif event.category == "citizen_action":
                match = SUCCESS_PATTERN.search(event.description)
                if not match:
                    continue
                citizen = next((c for c in world.citizens.values()
                                if c.agent.name in event.description), None)
                if citizen is None:
                    continue
                decisions[citizen.occupation] += 1
                bucket = "early" if elapsed <= early_end else (
                    "late" if elapsed >= late_start else None
                )
                if bucket:
                    samples[bucket][citizen.occupation].append(float(match.group(1)))

    citizen_results = {}
    for citizen in world.citizens.values():
        occupation = citizen.occupation
        citizen_results[citizen.citizen_id] = {
            "occupation": occupation,
            "initial_skill": round(initial_skills[citizen.citizen_id], 5),\n            "skill": round(citizen.agent.development.skills.get(occupation, 0.0), 5),\n            "skill_gain": round(citizen.agent.development.skills.get(occupation, 0.0)\n                                - initial_skills[citizen.citizen_id], 5),
            "work_decisions": decisions[occupation],
            "online_neural_updates": citizen.agent.neural_model.training_examples
                - initial_neural_examples[citizen.citizen_id],
        }

    comparison = {}
    for occupation in sorted(set(samples["early"]) | set(samples["late"])):
        early, late = samples["early"][occupation], samples["late"][occupation]
        comparison[occupation] = {
            "early_mean": round(sum(early) / len(early), 5) if early else None,
            "late_mean": round(sum(late) / len(late), 5) if late else None,
            "early_n": len(early),
            "late_n": len(late),
        }
    return {
        "citizens": citizen_results,
        "occupation_success": comparison,
        "travel_arrivals": travel_arrivals,
        "conversations": conversations,
    }


def run_evaluation(days: int = 90) -> dict:
    if days < 1:
        raise ValueError("days must be at least one.")
    adaptive = _run_group(days, True)
    fixed = _run_group(days, False)
    paired = {}
    for citizen_id, learned in adaptive["citizens"].items():
        control = fixed["citizens"][citizen_id]
        paired[citizen_id] = {
            "occupation": learned["occupation"],
            "adaptive_initial_skill": learned["initial_skill"],\n            "adaptive_final_skill": learned["skill"],\n            "adaptive_skill_gain": learned["skill_gain"],
            "fixed_initial_skill": control["initial_skill"],\n            "fixed_final_skill": control["skill"],\n            "fixed_skill_gain": control["skill_gain"],
            "adaptive_work_decisions": learned["work_decisions"],
            "fixed_work_decisions": control["work_decisions"],
        }
    return {
        "days_simulated_per_group": days,
        "world_hours_per_group": days * 24,
        "world_hours": days * 24,
        "citizens": adaptive["citizens"],
        "occupation_comparison": adaptive["occupation_success"],
        "conversations": adaptive["conversations"],
        "travel_arrivals": adaptive["travel_arrivals"],\n        "adaptive_stock_changes": adaptive["settlement_stock_changes"],\n        "control_stock_changes": fixed["settlement_stock_changes"],
        "adaptive_learning": adaptive,
        "skill_and_neural_learning_disabled_control": fixed,
        "paired_citizen_comparison": paired,
        "interpretation": (
            "This is a deterministic paired pilot, not a broad scientific proof. "
            "Compare matched citizens and occupation outcomes. Run multiple "
            "starting conditions and seeds, and add resource/output metrics "
            "before concluding that learning improves society."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--output", default="")
    args = parser.parse_args()
    rendered = json.dumps(run_evaluation(args.days), indent=2, sort_keys=True)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(rendered + "\\n")
    print(rendered)


if __name__ == "__main__":
    main()
