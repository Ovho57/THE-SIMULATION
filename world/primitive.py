"""Primitive-era resource, crafting, construction and agriculture systems.

Development responds to survival pressure and available materials. Each communal
decision cycle can start at most one project, and every recipe consumes inputs.
"""
from __future__ import annotations

from world.models import Resource


def _take(settlement, resource: Resource, amount: float) -> bool:
    if settlement.stock(resource) + 1e-9 < amount:
        return False
    settlement.change_stock(resource, -amount)
    return True


def regenerate_natural_resources(world) -> None:
    """Slowly renew wild food and fallen timber without exceeding local limits."""
    for position, capacities in world.map.resource_capacity.items():
        for resource, maximum in capacities.items():
            if resource == Resource.FOOD:
                rate = 0.06 if world.map.tile_at(*position).terrain.value != "marsh" else 0.08
            elif resource == Resource.TIMBER:
                rate = 0.015
            else:
                continue
            room = max(0.0, maximum - world.map.resource_stock(*position, resource))
            if room:
                world.map.change_resource(*position, resource, min(rate, room))


def _development_options(world, settlement):
    """Score projects against current survival pressure and storage conditions."""
    options = []
    food = settlement.stock(Resource.FOOD) + settlement.stock(Resource.GRAIN)
    timber = settlement.stock(Resource.TIMBER)
    stone = settlement.stock(Resource.STONE)
    used = sum(settlement.stores.values())
    capacity = settlement.storage_capacity or 0.0
    pressure = used / capacity if capacity > 0 else 0.0

    if not settlement.buildings.get("shelter") and timber >= 4:
        weather = world.weather.lower()
        urgency = 1.0 if weather in {"rain", "storm", "snow"} else 0.65
        options.append((urgency, "shelter"))

    # Do not turn the founders' emergency food reserve into seed stock.
    if not settlement.farm_plots and food <= 8 and food >= 3 and timber >= 1:
        options.append((0.9 if food <= 5 else 0.7, "farm"))

    if (not settlement.buildings.get("storehouse") and timber >= 5
            and stone >= 2 and pressure >= 0.7):
        options.append((0.8, "storehouse"))

    return options


def _build_project(world, settlement, project, world_hour):
    from world.engine import WorldEvent

    if project == "shelter":
        if not _take(settlement, Resource.TIMBER, 4):
            return None
        settlement.buildings["shelter"] = 1
        return WorldEvent(
            world_hour, "construction",
            f"The people of {settlement.name} built a simple shelter.",
            settlement.settlement_id,
        )

    if project == "farm":
        if not (_take(settlement, Resource.FOOD, 3)
                and _take(settlement, Resource.TIMBER, 1)):
            return None
        absolute_day = (world.calendar.year - 1) * world.calendar.days_per_year + world.calendar.day
        settlement.farm_plots.append({
            "planted_day": world.calendar.day,
            "planted_absolute_day": absolute_day,
            "growth": 0,
            "last_growth_absolute_day": absolute_day,
        })
        settlement.fields = max(1, settlement.fields)
        return WorldEvent(
            world_hour, "agriculture",
            f"{settlement.name} prepared and planted its first small crop plot.",
            settlement.settlement_id,
        )

    if project == "storehouse":
        if not (_take(settlement, Resource.TIMBER, 5)
                and _take(settlement, Resource.STONE, 2)):
            return None
        settlement.buildings["storehouse"] = 1
        settlement.storage_capacity = (settlement.storage_capacity or 0.0) + 30
        return WorldEvent(
            world_hour, "construction",
            f"{settlement.name} built a storehouse; storage capacity is now {settlement.storage_capacity:.0f}.",
            settlement.settlement_id,
        )
    return None


def _craft_gatherer_tools(world, settlement, world_hour):
    """Craft at most one tool per cycle, prioritising citizens who gather."""
    from world.engine import WorldEvent

    gatherers = [
        citizen for citizen in world.citizens.values()
        if citizen.settlement_id == settlement.settlement_id
        and citizen.occupation.lower() == "gatherer"
        and citizen.tools.get("stone_axe", 0) == 0
    ]
    if not gatherers:
        return None
    citizen = min(gatherers, key=lambda item: (
        item.agent.development.skills.get(item.occupation.lower(), 0.0),
        item.citizen_id,
    ))
    personal_timber = min(1.0, citizen.inventory.get(Resource.TIMBER, 0.0))
    personal_stone = min(1.0, citizen.inventory.get(Resource.STONE, 0.0))
    needed_timber = 1.0 - personal_timber
    needed_stone = 1.0 - personal_stone
    if (settlement.stock(Resource.TIMBER) + 1e-9 < needed_timber
            or settlement.stock(Resource.STONE) + 1e-9 < needed_stone):
        return None
    citizen.inventory[Resource.TIMBER] = round(
        citizen.inventory.get(Resource.TIMBER, 0.0) - personal_timber, 3
    )
    citizen.inventory[Resource.STONE] = round(
        citizen.inventory.get(Resource.STONE, 0.0) - personal_stone, 3
    )
    if needed_timber:
        _take(settlement, Resource.TIMBER, needed_timber)
    if needed_stone:
        _take(settlement, Resource.STONE, needed_stone)
    citizen.tools["stone_axe"] = 1
    return WorldEvent(
        world_hour, "crafting",
        f"{citizen.agent.name} crafted a stone axe from timber and stone.",
        settlement.settlement_id,
    )


def run_primitive_development(world, world_hour: int, rng) -> list:
    """Choose one need-led communal project and one useful tool opportunity."""
    if world.name != "The First Dawn":
        return []
    from world.engine import WorldEvent

    events = []
    for settlement in world.settlements.values():
        options = _development_options(world, settlement)
        if options:
            highest = max(score for score, _ in options)
            preferred = [name for score, name in options if abs(score - highest) < 1e-9]
            # A small seeded variation avoids identical project order when
            # multiple projects have equal urgency.
            project = rng.choice(preferred)
            event = _build_project(world, settlement, project, world_hour)
            if event is not None:
                events.append(event)

        tool_event = _craft_gatherer_tools(world, settlement, world_hour)
        if tool_event is not None:
            events.append(tool_event)

        # Crops grow once per full day after planting, never on their planting day.
        absolute_day = (world.calendar.year - 1) * world.calendar.days_per_year + world.calendar.day
        for plot in settlement.farm_plots:
            # Older saves without absolute-day metadata begin accruing growth
            # from the day they are first loaded under this version.
            last_growth_day = plot.setdefault("last_growth_absolute_day", absolute_day)
            if absolute_day > last_growth_day:
                weather_factor = 0.5 if world.weather in {"storm", "drought", "snow"} else 1.0
                plot["growth"] = min(5, plot.get("growth", 0) + weather_factor)
                plot["last_growth_absolute_day"] = absolute_day
            if plot.get("growth", 0) >= 5:
                if "harvest_remaining" not in plot:
                    plot["harvest_remaining"] = 5.0 if world.weather != "drought" else 2.5
                remaining = plot["harvest_remaining"]
                before = settlement.stock(Resource.FOOD)
                after = settlement.change_stock(Resource.FOOD, remaining)
                accepted = max(0.0, round(after - before, 3))
                if accepted > 0:
                    plot["harvest_remaining"] = round(max(0.0, remaining - accepted), 3)
                    events.append(WorldEvent(
                        world_hour, "harvest",
                        f"{settlement.name} stored {accepted:.1f} food; {plot['harvest_remaining']:.1f} remains to be stored.",
                        settlement.settlement_id,
                    ))
                if plot["harvest_remaining"] <= 1e-9:
                    plot["growth"] = 0
                    plot.pop("harvest_remaining", None)
                    plot["planted_day"] = world.calendar.day
                    plot["planted_absolute_day"] = absolute_day
                    plot["last_growth_absolute_day"] = absolute_day
    return events
