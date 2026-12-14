"""Environmental water access for the primitive-era survival simulation."""
from collections import deque

from world.models import Terrain

WATER_TERRAINS = {Terrain.RIVER, Terrain.LAKE}


def is_near_water(world_map, x: int, y: int) -> bool:
    """A citizen can drink from water on their tile or one cardinal tile away."""
    if world_map.tile_at(x, y).terrain in WATER_TERRAINS:
        return True
    return any(
        world_map.tile_at(nx, ny).terrain in WATER_TERRAINS
        for nx, ny in ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y))
        if world_map.in_bounds(nx, ny)
    )


def find_nearest_water_bank(world_map, start: tuple[int, int]):
    """Find the shortest reachable land tile beside a river or lake."""
    if not world_map.in_bounds(*start):
        raise ValueError("Water search must start inside the map.")
    queue = deque([start])
    previous = {start: None}
    while queue:
        current = queue.popleft()
        x, y = current
        tile = world_map.tile_at(x, y)
        if tile.passable and tile.terrain not in WATER_TERRAINS and is_near_water(world_map, x, y):
            return current
        for neighbor in world_map.neighbors(x, y):
            position = (neighbor.x, neighbor.y)
            if neighbor.passable and position not in previous:
                previous[position] = current
                queue.append(position)
    return None
