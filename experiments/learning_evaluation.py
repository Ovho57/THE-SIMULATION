"""Matched multi-trial adaptive-learning evaluation.

Run: python -m experiments.learning_evaluation --days 90 --trials 5
Each trial gives adaptive and control groups identical starting conditions.
The control disables skill, action-outcome and online neural updates.
"""
import argparse
import json
import random
import re
from collections import defaultdict

from world.models import Resource
from world.scenario import create_founders_world

SUCCESS_PATTERN = re.compile(r"success ([0-9]+(?:[.][0-9]+)?)")


def _prepare_trial(world, seed):
    """Apply reproducible exogenous variation shared by both paired groups."""
    rng = random.Random(seed)
    world.weather = rng.choice(("fair", "rain", "storm", "drought"))
    for settlement in world.settlements.values():
        for resource in Resource:
            before = settlement.stock(resource)
            if before:
                factor = rng.uniform(0.92, 1.08)
                settlement.change_stock(resource, before * factor - before)


def _run_group(days: int, learning_enabled: bool, seed: int = 0) -> dict:
    world, engine = create_founders_world()
    _prepare_trial(world, seed)
    citizens = list(world.citizens.values())
    initial_neural = {c.citizen_id: c.agent.neural_model.training_examples for c in citizens}
    initial_skill = {c.citizen_id: c.agent.development.skills.get(c.occupation, 0.0)
                     for c in citizens}
    initial_stocks = {
        sid: {resource.value: settlement.stock(resource) for resource in Resource}
        for sid, settlement in world.settlements.items()
    }
    for citizen in citizens:
        citizen.agent.learning_enabled = learning_enabled

    total_hours = days * world.calendar.hours_per_day
    early_end, late_start = max(1, total_hours // 4), total_hours * 3 // 4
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
                if match is None:
                    continue
                citizen = next((c for c in citizens
                                if event.description.startswith(f"{c.agent.name} chose")), None)
                if citizen is None:
                    continue
                decisions[citizen.citizen_id] += 1
                bucket = ("early" if elapsed <= early_end else
                          "late" if elapsed >= late_start else None)
                if bucket:
                    samples[bucket][citizen.citizen_id].append(float(match.group(1)))

    citizen_results = {}
    for citizen in citizens:
        start = initial_skill[citizen.citizen_id]
        end = citizen.agent.development.skills.get(citizen.occupation, 0.0)
        citizen_results[citizen.citizen_id] = {
            "occupation": citizen.occupation,
            "initial_skill": round(start, 5),
            "skill": round(end, 5),
            "skill_gain": round(end - start, 5),
            "work_decisions": decisions[citizen.citizen_id],
            "online_neural_updates": (
                citizen.agent.neural_model.training_examples - initial_neural[citizen.citizen_id]
            ),
            "early_success_mean": (
                round(sum(samples["early"][citizen.citizen_id]) /
                      len(samples["early"][citizen.citizen_id]), 5)
                if samples["early"][citizen.citizen_id] else None
            ),
            "late_success_mean": (
                round(sum(samples["late"][citizen.citizen_id]) /
                      len(samples["late"][citizen.citizen_id]), 5)
                if samples["late"][citizen.citizen_id] else None
            ),
        }

    final_stocks = {
        sid: {resource.value: settlement.stock(resource) for resource in Resource}
        for sid, settlement in world.settlements.items()
    }
    stock_changes = {
        sid: {key: round(final_stocks[sid].get(key, 0.0) - value, 5)
              for key, value in stocks.items()}
        for sid, stocks in initial_stocks.items()
    }
    return {
        "seed": seed,
        "weather": world.weather,
        "citizens": citizen_results,
        "settlement_stock_changes": stock_changes,
        "travel_arrivals": travel_arrivals,
        "conversations": conversations,
    }


def run_evaluation(days: int = 90, trials: int = 3) -> dict:
    if days < 1:
        raise ValueError("days must be at least one.")
    if trials < 1 or trials > 100:
        raise ValueError("trials must be between 1 and 100.")
    trial_reports = []
    for seed in range(trials):
        adaptive = _run_group(days, True, seed)
        control = _run_group(days, False, seed)
        paired = {
            citizen_id: {
                "occupation": adaptive["citizens"][citizen_id]["occupation"],
                "adaptive": adaptive["citizens"][citizen_id],
                "control": control["citizens"][citizen_id],
                "skill_gain_difference": round(
                    adaptive["citizens"][citizen_id]["skill_gain"]
                    - control["citizens"][citizen_id]["skill_gain"], 5
                ),
            }
            for citizen_id in adaptive["citizens"]
        }
        trial_reports.append({
            "seed": seed, "weather": adaptive["weather"],
            "adaptive_learning": adaptive,
            "learning_disabled_control": control,
            "paired_citizen_comparison": paired,
        })

    differences = [
        citizen["skill_gain_difference"]
        for trial in trial_reports
        for citizen in trial["paired_citizen_comparison"].values()
    ]
    mean_skill_gain_difference = round(sum(differences) / len(differences), 5)
    first = trial_reports[0]
    return {
        "days_simulated_per_group": days,
        "trials": trials,
        "world_hours_per_group_per_trial": days * 24,
        "world_hours": days * 24,
        "adaptive_learning": first["adaptive_learning"],
        "learning_disabled_control": first["learning_disabled_control"],
        "paired_citizen_comparison": first["paired_citizen_comparison"],
        "trial_reports": trial_reports,
        "aggregate": {
            "paired_citizen_skill_gain_difference_mean": mean_skill_gain_difference,
            "paired_citizen_observations": len(differences),
            "interpretation": (
                "Positive values indicate more skill gain in the adaptive group "
                "for this measured sample; they do not prove general intelligence "
                "or better society-wide outcomes. Inspect per-trial work outcomes, "
                "resource changes and failures before drawing conclusions."
            ),
        },
        "interpretation": (
            "Matched trials use the same exogenous weather and stock variation "
            "within each adaptive/control pair. This is stronger than one paired "
            "pilot but remains a small deterministic simulation experiment."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--output", default="")
    args = parser.parse_args()
    rendered = json.dumps(run_evaluation(args.days, args.trials), indent=2, sort_keys=True)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(rendered + chr(10))
    print(rendered)


if __name__ == "__main__":
    main()
