"""Long-run First Dawn survival evaluation.

Run: python -m experiments.first_dawn_evaluation --days 30 --seeds 3

This is a measurement tool, not a claim that survival is guaranteed. It records
food shortages, low needs, inventory, stores and ecological resource state.
"""
import argparse
import json

from ai.models import NeedType
from world.models import Resource
from world.scenario import create_origin_world


def evaluate(days: int = 30, seeds: int = 3) -> dict:
    if days < 1 or seeds < 1 or seeds > 100:
        raise ValueError("days must be positive and seeds must be between 1 and 100.")
    reports = []
    for seed in range(seeds):
        world, engine = create_origin_world(seed=seed)
        shortage_events = 0
        for _ in range(days * world.calendar.hours_per_day):
            events = engine.tick(1)
            shortage_events += sum(event.category == "scarcity" for event in events)

        citizens = []
        for citizen in world.citizens.values():
            citizens.append({
                "name": citizen.agent.name,
                "food_need": round(citizen.agent.needs.satisfaction(NeedType.FOOD), 2),
                "thirst_need": round(citizen.agent.needs.satisfaction(NeedType.THIRST), 2),
                "rest_need": round(citizen.agent.needs.satisfaction(NeedType.REST), 2),
                "inventory": {resource.value: round(amount, 3)
                              for resource, amount in citizen.inventory.items()},
            })
        settlements = {}
        for sid, settlement in world.settlements.items():
            settlements[sid] = {
                "stores": {resource.value: round(settlement.stock(resource), 3)
                           for resource in Resource},
                "storage_used": round(sum(settlement.stores.values()), 3),
                "storage_capacity": settlement.storage_capacity,
                "buildings": dict(settlement.buildings),
                "crop_plots": [dict(plot) for plot in settlement.farm_plots],
            }
        natural = [
            {"position": list(position),
             "remaining": {resource.value: round(amount, 3)
                           for resource, amount in deposits.items()},
             "capacity": {resource.value: round(amount, 3)
                          for resource, amount in world.map.resource_capacity.get(position, {}).items()}}
            for position, deposits in world.map.resources.items()
        ]
        reports.append({
            "seed": seed,
            "days": days,
            "scarcity_events": shortage_events,
            "citizens": citizens,
            "settlements": settlements,
            "natural_resource_tiles": len(natural),
            "natural_resource_remaining": natural,
        })

    return {
        "scenario": "The First Dawn",
        "days_per_seed": days,
        "seeds": seeds,
        "reports": reports,
        "interpretation": (
            "Scarcity and low needs are diagnostic outcomes, not automatically test failures. "
            "Compare seeds and inspect the event chronicle before changing survival balance."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--seeds", type=int, default=3)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.days, args.seeds), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
