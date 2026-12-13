"""Paired adaptive-learning versus fixed-learning evaluation.

Run: python -m experiments.learning_evaluation --days 90
Both groups use the same deterministic founder scenario. The control disables
adaptive skill, action-outcome and online neural updates; episodic memories and
emotional changes remain active in both groups.
"""
import argparse
import json
import re
from collections import defaultdict

from world.models import Resource
from world.scenario import create_founders_world

SUCCESS_PATTERN = re.compile(r"success ([0-9]+(?:[.][0-9]+)?)")


def _run_group(days: int, learning_enabled: bool) -> dict:
    world, engine = create_founders_world()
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
        sid: {resource.value: settlement.stock(resource) for resource in settlement.inventory}
        for sid, settlement in world.settlements.items()
    }
    stock_changes = {
        sid: {key: round(final_stocks[sid].get(key, 0.0) - value, 5)
              for key, value in stocks.items()}
        for sid, stocks in initial_stocks.items()
    }
    return {
        "citizens": citizen_results,
        "settlement_stock_changes": stock_changes,
        "travel_arrivals": travel_arrivals,
        "conversations": conversations,
    }


def run_evaluation(days: int = 90) -> dict:
    if days < 1:
        raise ValueError("days must be at least one.")
    adaptive = _run_group(days, True)
    control = _run_group(days, False)
    paired = {
        citizen_id: {
            "occupation": adaptive["citizens"][citizen_id]["occupation"],
            "adaptive": adaptive["citizens"][citizen_id],
            "control": control["citizens"][citizen_id],
        }
        for citizen_id in adaptive["citizens"]
    }
    return {
        "days_simulated_per_group": days,
        "world_hours": days * 24,
        "adaptive_learning": adaptive,
        "learning_disabled_control": control,
        "paired_citizen_comparison": paired,
        "interpretation": (
            "A deterministic paired pilot, not scientific proof. Compare matched "
            "citizen skill gains, early/late work outcomes and settlement stock "
            "changes. Repeat across multiple starting conditions and seeds before "
            "claiming general improvement."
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
            handle.write(rendered + chr(10))
    print(rendered)


if __name__ == "__main__":
    main()
