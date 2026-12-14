"""Pathfinding, local gathering trips, and autonomous settlement travel."""
from collections import deque

from ai.models import NeedType
from world.models import Resource, Terrain
from world.survival import find_nearest_water_bank, is_near_water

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


def _reachable_distances(world_map, start: tuple[int, int]) -> dict[tuple[int, int], int]:
    """Compute shortest distances to every reachable tile with one breadth-first search."""
    if not world_map.in_bounds(*start) or not world_map.tile_at(*start).passable:
        return {}
    distances = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        next_distance = distances[current] + 1
        for tile in world_map.neighbors(*current):
            position = (tile.x, tile.y)
            if tile.passable and position not in distances:
                distances[position] = next_distance
                queue.append(position)
    return distances


def _local_work_terrain(world, citizen):
    occupation = citizen.occupation.lower()
    if occupation == "forager":
        return {Terrain.FOREST, Terrain.HILLS, Terrain.MARSH}
    if occupation == "gatherer":
        return {Terrain.FOREST}
    return GATHERING_TERRAINS


def _local_target(world, citizen):
    """Choose a nearby work tile by reachable path length, avoiding occupied targets."""
    home = world.settlements[citizen.settlement_id]
    hour = world.calendar.hour
    needs = citizen.agent.needs

    # Thirst overrides the work schedule: find a reachable bank before it becomes
    # an emergency. Citizens remember their current water destination while walking.
    if needs.satisfaction(NeedType.THIRST) < 60:
        if citizen.activity_target is not None:
            tx, ty = citizen.activity_target
            if world.map.in_bounds(tx, ty) and is_near_water(world.map, tx, ty):
                return citizen.activity_target
        water_target = find_nearest_water_bank(world.map, (citizen.x, citizen.y))
        if water_target is not None:
            return water_target

    inventory_load = sum(citizen.inventory.values())
    return_home = (
        hour < 7 or hour >= 16
        or needs.satisfaction(NeedType.FOOD) < 28
        or needs.satisfaction(NeedType.REST) < 25
        or inventory_load >= 3.5
    )
    if return_home:
        return (home.x, home.y)

    distances = _reachable_distances(world.map, (citizen.x, citizen.y))
    resource = Resource.FOOD if citizen.occupation.lower() == "forager" else (
        Resource.STONE if citizen.occupation.lower() == "gatherer"
        and world.settlements[citizen.settlement_id].stock(Resource.STONE) < 1.0
        else Resource.TIMBER if citizen.occupation.lower() == "gatherer" else None
    )
    if resource is not None:
        # Keep a still-useful destination, otherwise find the closest reachable
        # tile with an unexhausted deposit of the required resource.
        if citizen.activity_target is not None:
            tx, ty = citizen.activity_target
            if (world.map.in_bounds(tx, ty)
                    and world.map.tile_at(tx, ty).passable
                    and world.map.resource_stock(tx, ty, resource) > 0.05):
                return citizen.activity_target
        occupied = {
            (other.x, other.y) for other in world.citizens.values()
            if other.citizen_id != citizen.citizen_id
        }
        candidates = []
        for (x, y), deposits in world.map.resources.items():
            if deposits.get(resource, 0.0) <= 0.05 or not world.map.tile_at(x, y).passable:
                continue
            distance = distances.get((x, y))
            if distance is not None:
                candidates.append((distance, (x, y) in occupied, x, y))
        if candidates:
            _, _, x, y = min(candidates)
            return (x, y)
        return (home.x, home.y)

    terrain_choices = _local_work_terrain(world, citizen)
    if citizen.activity_target is not None:
        tx, ty = citizen.activity_target
        if (world.map.in_bounds(tx, ty)
                and world.map.tile_at(tx, ty).terrain in terrain_choices):
            return citizen.activity_target
    occupied = {
        (other.x, other.y) for other in world.citizens.values()
        if other.citizen_id != citizen.citizen_id
    }
    candidates = []
    for (x, y), tile in world.map.tiles.items():
        if tile.passable and tile.terrain in terrain_choices:
            distance = distances.get((x, y))
            if distance is not None:
                candidates.append((distance, (x, y) in occupied, x, y))
    if not candidates:
        return (home.x, home.y)
    _, _, x, y = min(candidates)
    return (x, y)


def _advance_local_movement(world, citizen, world_hour):
    """Move primitive-era citizens between camp and useful gathering terrain."""
    from world.engine import WorldEvent

    target = _local_target(world, citizen)
    current = (citizen.x, citizen.y)
    if citizen.activity_target != target:
        citizen.activity_target = target
        citizen.travel_route.clear()
        route = shortest_path(world.map, current, target)
        citizen.travel_route = route[1:] if route and len(route) > 1 else []
        if citizen.travel_route:
            citizen.agent.remember(
                f"Set out from ({citizen.x}, {citizen.y}) toward useful ground at {target}.",
                ("travel", "foraging_trip", citizen.occupation), 0.05,
                world_hour, "departure",
            )
    if not citizen.travel_route:
        if current == (world.settlements[citizen.settlement_id].x,
                       world.settlements[citizen.settlement_id].y) and citizen.inventory:
            settlement = world.settlements[citizen.settlement_id]
            delivered = []
            for resource, amount in list(citizen.inventory.items()):
                if amount > 0:
                    before = settlement.stock(resource)
                    after = settlement.change_stock(resource, amount)
                    accepted = max(0.0, round(after - before, 3))
                    if accepted > 0:
                        delivered.append(f"{accepted:.2f} {resource.value}")
                        citizen.inventory[resource] = round(amount - accepted, 3)
            if delivered:
                return [WorldEvent(
                    world_hour, "resource_delivery",
                    f"{citizen.agent.name} brought {', '.join(delivered)} back to {settlement.name}.",
                    citizen.settlement_id,
                )]
        return []
    next_x, next_y = citizen.travel_route.pop(0)
    if not world.map.tile_at(next_x, next_y).passable:
        citizen.travel_route.clear()
        citizen.activity_target = None
        return []
    citizen.x, citizen.y = next_x, next_y
    if not citizen.travel_route:
        citizen.agent.remember(
            f"Reached useful ground at ({citizen.x}, {citizen.y}).",
            ("travel", "gathering_ground", citizen.occupation), 0.08,
            world_hour, "arrival",
        )
    return [WorldEvent(
        world_hour, "citizen_movement",
        f"{citizen.agent.name} walked to ({citizen.x}, {citizen.y}).",
        citizen.settlement_id,
    )]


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
    if _suitability(world, citizen, ranked[0]) <= _suitability(world, citizen, current) + 0.1:
        return None
    return ranked[0]


def advance_autonomous_travel(world, world_hour: int):
    """Move primitive citizens locally; preserve inter-settlement travel elsewhere."""
    from world.engine import WorldEvent

    if len(world.settlements) == 1 and world.name == "The First Dawn":
        events = []
        for citizen in sorted(world.citizens.values(), key=lambda item: item.citizen_id):
            events.extend(_advance_local_movement(world, citizen, world_hour))
        return events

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
