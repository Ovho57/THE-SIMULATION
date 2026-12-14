"""Small, inspectable wildlife simulation for the wilderness world."""
from __future__ import annotations

from dataclasses import dataclass
import random

from world.models import MedievalWorld, Resource, Terrain


@dataclass
class WildlifeCreature:
    creature_id: str
    species: str
    x: int
    y: int
    hunger: float = 82.0
    thirst: float = 86.0
    energy: float = 90.0
    herd_id: str | None = None

    def __post_init__(self):
        if not self.creature_id.strip():
            raise ValueError("Wildlife needs a stable ID.")
        if self.species not in {"deer", "boar", "rabbit"}:
            raise ValueError("Unsupported wildlife species.")
        if min(self.x, self.y) < 0:
            raise ValueError("Wildlife coordinates cannot be negative.")
        if any(not 0 <= value <= 100 for value in (self.hunger, self.thirst, self.energy)):
            raise ValueError("Wildlife needs must be between 0 and 100.")


def _near_water(world: MedievalWorld, x: int, y: int) -> bool:
    return any(
        world.map.in_bounds(x + dx, y + dy)
        and world.map.tile_at(x + dx, y + dy).terrain in {Terrain.RIVER, Terrain.LAKE}
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
    )


def advance_wildlife(world: MedievalWorld, world_hour: int,
                     rng: random.Random) -> list[str]:
    """Advance needs and cautious habitat-seeking movement every four hours."""
    events = []
    for animal in world.wildlife:
        animal.hunger = max(0.0, animal.hunger - 0.55)
        animal.thirst = max(0.0, animal.thirst - 0.8)
        animal.energy = max(0.0, animal.energy - 0.25)

        here = world.map.tile_at(animal.x, animal.y)
        if here.terrain in {Terrain.FOREST, Terrain.HILLS, Terrain.PLAINS}:
            available_food = world.map.resource_stock(animal.x, animal.y, Resource.FOOD)
            if available_food > 0:
                world.map.change_resource(animal.x, animal.y, Resource.FOOD, -0.08)
                animal.hunger = min(100.0, animal.hunger + 1.2)
            elif animal.species == "rabbit":
                animal.hunger = min(100.0, animal.hunger + 0.2)
            if animal.species == "rabbit":
                animal.energy = min(100.0, animal.energy + 0.5)

        if _near_water(world, animal.x, animal.y):
            animal.thirst = min(100.0, animal.thirst + 1.2)

        # A small local choice set keeps the simulation cheap and explainable.
        candidates = [(animal.x, animal.y)]
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0),
                       (1, -1), (1, 1), (-1, 1), (-1, -1)):
            nx, ny = animal.x + dx, animal.y + dy
            if world.map.in_bounds(nx, ny) and world.map.tile_at(nx, ny).passable and world.map.tile_at(nx, ny).terrain not in {Terrain.RIVER, Terrain.LAKE}:
                candidates.append((nx, ny))

        def score(position):
            x, y = position
            terrain = world.map.tile_at(x, y).terrain
            habitat = {
                "deer": {Terrain.FOREST: 4.0, Terrain.HILLS: 2.0, Terrain.PLAINS: 1.0},
                "boar": {Terrain.FOREST: 4.0, Terrain.MARSH: 2.5, Terrain.HILLS: 1.0},
                "rabbit": {Terrain.PLAINS: 3.0, Terrain.FOREST: 2.0, Terrain.HILLS: 1.0},
            }[animal.species].get(terrain, -3.0)
            water = 2.5 if _near_water(world, x, y) else 0.0
            food = 0.0
            deposits = world.map.resources.get((x, y), {})
            if deposits.get(Resource.FOOD, 0) > 0:
                food = 2.0
            distance_penalty = 0.15 if position != (animal.x, animal.y) else 0.0
            return habitat + (water if animal.thirst < 65 else 0.0) + (food if animal.hunger < 75 else 0.0) - distance_penalty

        best_score = max(score(position) for position in candidates)
        best = [position for position in candidates if abs(score(position) - best_score) < 1e-9]
        destination = rng.choice(best)
        if destination != (animal.x, animal.y) and animal.energy > 8:
            animal.x, animal.y = destination
            animal.energy = max(0.0, animal.energy - 0.35)

        if _near_water(world, animal.x, animal.y):
            animal.thirst = min(100.0, animal.thirst + 1.0)
        if world_hour % 24 == 0 and animal.hunger < 20:
            events.append(f"A {animal.species} is struggling to find enough food.")
    return events
