"""Pathfinding and autonomous occupation-driven settlement travel."""
from collections import deque

from world.models import Resource, Terrain

GATHERING_TERRAINS = {Terrain.FOREST, Terrain.MARSH, Terrain.HILLS}


def shortest_path(world_map, start: tuple[int, int], goal: tuple[int, int]):
    """Return a shortest passable four-direction route, including both endpoints."""
    if not world_map.in_bounds(*start) or not world_map.in_bounds(*goal):
        raise ValueError("Travel endpoints must be inside the map.")
    if not world_map.tile_at(*start).passable or not world_map.tile_at(*goal).passable:
        return None
    queue = deque([start])
    previous = {start: None}
    while queue:
        current = queue.popleft()
        if current == goal:
            route, cursor = [], current
            while cursor is not None:
                route.append(cursor)
                cursor = previous[cursor]
            return list(reversed(route))
        for tile in world_map.neighbors(*current):
            position = (tile.x, tile.y)
            if tile.passable and position not in previous:
                previous[position] = current
                queue.append(position)
    return None


def _suitability(world, citizen, settlement):
    occupation = citizen.occupation.lower()
    if occupation == "farmer":
        return float(settlement.fields)
    if occupation == "blacksmith":
        return min(settlement.stock(Resource.IRON) / 0.2,
                   settlement.stock(Resource.TIMBER) / 0.1) + settlement.workshops * 0.1
    if occupation == "weaver":
        return settlement.stock(Resource.LIVESTOCK)
    if occupation == "herbalist":
        wild_tiles = [
            (x, y) for (x, y), item in world.map.tiles.items()
            if item.terrain in GATHERING_TERRAINS
        ]
        distance = min(
            (abs(x - settlement.x) + abs(y - settlement.y) for x, y in wild_tiles),
            default=99,
        )
        return max(settlement.stock(Resource.HERBS), 3.0 / (1.0 + distance))
    if occupation == "healer":
        return settlement.stock(Resource.HERBS)
    if occupation in {"scribe", "steward"}:
        return 2.0 if settlement.kind == "capital" else 0.0
    return 0.0


def _best_destination(world, citizen):
    current = world.settlements[citizen.settlement_id]
    if citizen.occupation.lower() == "scout":
        visited = {
            tag.split(":", 1)[1]
            for entry in citizen.agent.memory.recent(limit=len(citizen.agent.memory))
            for tag in entry.tags if tag.startswith("visited_settlement:")
        }
        if current.settlement_id not in visited:
            visited.add(current.settlement_id)
            citizen.agent.remember(
                f"Already know the settlement of {current.name}.",
                ("travel", "visited_settlement:" + current.settlement_id),
                0.0, world.calendar.absolute_hour, "known_location",
            )
        candidates = [
            item for item in world.settlements.values()
            if item.settlement_id != current.settlement_id
            and item.settlement_id not in visited
        ]
        if candidates:
            return min(candidates, key=lambda item: (
                abs(item.x - citizen.x) + abs(item.y - citizen.y), item.settlement_id
            ))
        return None
    ranked = sorted(
        world.settlements.values(),
        key=lambda item: (_suitability(world, citizen, item),
                          -abs(item.x - citizen.x) - abs(item.y - citizen.y)),
        reverse=True,
    )
    if not ranked or ranked[0].settlement_id == current.settlement_id:
        return None
    if _suitability(world, citizen, ranked[0]) <= _suitability(world, citizen, current)+ 0.1:
        return None
    return ranked[0]


def advance_autonomous_travel(world, world_hour: int):
    """Move each travelling citizen one tile and dispatch suitable workers."""
    from world.engine import WorldEvent

    events = []
    for citizen in sorted(world.citizens.values(), key=lambda item: item.citizen_id):
        if not citizen.travel_route:
            destination = _best_destination(world, citizen)
            if destination is None:
                continue
            route = shortest_path(world.map, (citizen.x, citizen.y),
                                  (destination.x, destination.y))
            if not route or len(route) < 2:
                continue
            citizen.destination_settlement_id = destination.settlement_id
            citizen.travel_route = route[1:]
            citizen.agent.remember(
                f"Set out for {destination.name} to pursue work suited to my occupation.",
                ("travel", "journey", citizen.occupation), 0.05, world_hour, "departure",
            )
            events.append(WorldEvent(
                world_hour, "travel_departure",
                f"{citizen.agent.name} set out for {destination.name}.", citizen.settlement_id,
            ))
        if citizen.travel_route:
            next_x, next_y = citizen.travel_route.pop(0)
            if not world.map.tile_at(next_x, next_y).passable:
                citizen.travel_route.clear()
                citizen.destination_settlement_id = None
                continue
            citizen.x, citizen.y = next_x, next_y
            if not citizen.travel_route:
                destination_id = citizen.destination_settlement_id
                destination = world.settlements[destination_id]
                previous_id = citizen.settlement_id
                citizen.settlement_id = destination_id
                citizen.destination_settlement_id = None
                citizen.agent.remember(
                    f"Arrived at {destination.name} after travelling from {world.settlements[previous_id].name}.",
                    ("travel", "arrival", "visited_settlement:" + destination_id),
                    0.1, world_hour, "arrival",
                )
                events.append(WorldEvent(
                    world_hour, "travel_arrival",
                    f"{citizen.agent.name} arrived in {destination.name}.", destination_id,
                ))
    return events
