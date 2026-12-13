"""Repeatable long-run citizen-learning evaluation.

Run from the repository root:
    python -m experiments.learning_evaluation --days 90
The report is descriptive instrumentation, not proof that the agents are intelligent.
"""
import argparse
import json
import re
from collections import defaultdict

from world.scenario import create_founders_world


SUCCESS_PATTERN = re.compile(r"success ([0-9]+(?:\.[0-9]+)?)")


def run_evaluation(days: int = 90) -> dict:
    if days < 1:
        raise ValueError("days must be at least one.")
    world, engine = create_founders_world()
    initial_skills = {
        citizen.citizen_id: dict(citizen.agent.development.skills)
        for citizen in world.citizens.values()
    }
    total_hours = days * world.calendar.hours_per_day
    early_cutoff = max(1, total_hours // 4)
    late_start = total_hours * 3 // 4
    early_success = defaultdict(list)
    late_success = defaultdict(list)
    action_counts = defaultdict(int)
    travel_events = 0
    conversation_events = 0

    for elapsed in range(1, total_hours + 1):
        for event in engine.tick(1):
            if event.category == "travel_arrival":
                travel_events += 1
            elif event.category == "conversation":
                conversation_events += 1
            elif event.category == "citizen_action":
                match = SUCCESS_PATTERN.search(event.description)
                if match:
                    occupation = next(
                        (citizen.occupation for citizen in world.citizens.values()
                         if citizen.agent.name in event.description),
                        "unknown",
                    )
                    value = float(match.group(1))
                    action_counts[occupation] += 1
                    if elapsed <= early_cutoff:
                        early_success[occupation].append(value)
                    elif elapsed >= late_start:
                        late_success[occupation].append(value)

    skills = {
        citizen.citizen_id: {
            "occupation": citizen.occupation,
            "initial": initial_skills[citizen.citizen_id].get(citizen.occupation, 0.0),
            "final": citizen.agent.development.skills.get(citizen.occupation, 0.0),
            "work_decisions": action_counts[citizen.occupation],
            "neural_examples": citizen.agent.neural_model.training_examples,
        }
        for citizen in world.citizens.values()
    }
    averages = {}
    for occupation in sorted(set(early_success) | set(late_success)):
        early = early_success[occupation]
        late = late_success[occupation]
        averages[occupation] = {
            "early_work_success_mean": round(sum(early) / len(early), 4) if early else None,
            "late_work_success_mean": round(sum(late) / len(late), 4) if late else None,
            "early_samples": len(early),
            "late_samples": len(late),
        }
    return {
        "days_simulated": days,
        "world_hours": total_hours,
        "travel_arrivals": travel_events,
        "conversations": conversation_events,
        "citizens": skills,
        "occupation_comparison": averages,
        "interpretation": (
            "Compare early and late work-success samples and skill changes. "
            "Differences are descriptive; controlled baselines and repeated seeds "
            "are still needed before attributing improvement to learning."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--output", type=str, default="")
    args = parser.parse_args()
    report = run_evaluation(args.days)
    rendered = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(rendered + "\n")
    print(rendered)


if __name__ == "__main__":
    main()
