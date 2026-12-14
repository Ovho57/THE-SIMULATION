"""Primitive-era storage, crafting, construction and agriculture.

These are explicit resource-conserving rules for The First Dawn. They do not
create materials: every recipe checks and consumes its inputs before producing
an item or structure.
"""
from __future__ import annotations

from world.models import Resource


def _take(settlement, resource: Resource, amount: float) -> bool:
    if settlement.stock(resource) + 1e-9 < amount:
        return False
    settlement.change_stock(resource, -amount)
    return True


def regenerate_natural_resources(world) -> None:
    """Slowly renew wild food and fallen timber without exceeding local ecology limits."""
    for position, capacities in world.map.resource_capacity.items():
        for resource, maximum in capacities.items():
            if resource == Resource.FOOD:
                rate = 0.06 if world.map.tile_at(*position).terrain.value != "marsh" else 0.08
            elif resource == Resource.TIMBER:
                rate = 0.015
            else:
                continue
            world.map.change_resource(*position, resource, min(rate, max(0.0, maximum - world.map.resource_stock(*position, resource))))


def run_primitive_development(world, world_hour: int, rng) -> list:
    """Advance autonomous primitive technologies at the four-hour decision step."""
    if world.name != "The First Dawn":
        return []
    from world.engine import WorldEvent

    events = []
    for settlement in world.settlements.values():
        # Storehouses expand capacity; overflow is never silently discarded.
        if (not settlement.buildings.get("storehouse")
                and settlement.stock(Resource.TIMBER) >= 5
                and settlement.stock(Resource.STONE) >= 2):
            if _take(settlement, Resource.TIMBER, 5) and _take(settlement, Resource.STONE, 2):
                settlement.buildings["storehouse"] = settlement.buildings.get("storehouse", 0) + 1
                settlement.storage_capacity += 30
                events.append(WorldEvent(world_hour, "construction",
                    f"{settlement.name} built a storehouse; storage capacity is now {settlement.storage_capacity:.0f}.",
                    settlement.settlement_id))

        # A dry shelter is the first communal construction project.
        if not settlement.buildings.get("shelter") and settlement.stock(Resource.TIMBER) >= 4:
            if _take(settlement, Resource.TIMBER, 4):
                settlement.buildings["shelter"] = 1
                events.append(WorldEvent(world_hour, "construction",
                    f"The people of {settlement.name} built a simple shelter.",
                    settlement.settlement_id))

        # Tools are personal possessions and improve later gathering output.
        for citizen in sorted(world.citizens.values(), key=lambda item: item.citizen_id):
            if citizen.settlement_id != settlement.settlement_id:
                continue
            if citizen.tools.get("stone_axe", 0) == 0:
                timber = citizen.inventory.get(Resource.TIMBER, 0.0) + settlement.stock(Resource.TIMBER)
                stone = citizen.inventory.get(Resource.STONE, 0.0) + settlement.stock(Resource.STONE)
                if timber >= 1 and stone >= 1:
                    personal_timber = min(1.0, citizen.inventory.get(Resource.TIMBER, 0.0))
                    personal_stone = min(1.0, citizen.inventory.get(Resource.STONE, 0.0))
                    citizen.inventory[Resource.TIMBER] = round(citizen.inventory.get(Resource.TIMBER, 0.0) - personal_timber, 3)
                    citizen.inventory[Resource.STONE] = round(citizen.inventory.get(Resource.STONE, 0.0) - personal_stone, 3)
                    _take(settlement, Resource.TIMBER, 1.0 - personal_timber)
                    _take(settlement, Resource.STONE, 1.0 - personal_stone)
                    citizen.tools["stone_axe"] = 1
                    events.append(WorldEvent(world_hour, "crafting",
                        f"{citizen.agent.name} crafted a stone axe from timber and stone.",
                        settlement.settlement_id))

        # A plot is established from stored food and timber; growth takes five days.
        if not settlement.farm_plots and settlement.stock(Resource.FOOD) >= 3 and settlement.stock(Resource.TIMBER) >= 1:
            if _take(settlement, Resource.FOOD, 3) and _take(settlement, Resource.TIMBER, 1):
                settlement.farm_plots.append({"planted_day": world.calendar.day, "growth": 0})
                settlement.fields = max(1, settlement.fields)
                events.append(WorldEvent(world_hour, "agriculture",
                    f"{settlement.name} prepared and planted its first small crop plot.",
                    settlement.settlement_id))

        for plot in settlement.farm_plots:
            if world_hour % 24 == 0:
                weather_factor = 0.5 if world.weather in {"storm", "drought", "snow"} else 1.0
                plot["growth"] = min(5, plot.get("growth", 0) + weather_factor)
            if plot.get("growth", 0) >= 5:
                harvest = 5.0 if world.weather != "drought" else 2.5
                before = settlement.stock(Resource.FOOD)
                after = settlement.change_stock(Resource.FOOD, harvest)
                accepted = max(0.0, round(after - before, 3))
                if accepted > 0:
                    events.append(WorldEvent(world_hour, "harvest",
                        f"{settlement.name} stored {accepted:.1f} of {harvest:.1f} available food from its crop plot.",
                        settlement.settlement_id))
                # Keep ripe crops ready until the settlement has room to store them.
                if accepted >= harvest - 1e-9:
                    plot["growth"] = 0
                    plot["planted_day"] = world.calendar.day
    return events
