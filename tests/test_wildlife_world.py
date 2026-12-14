import random
import unittest

from world.models import Resource, Terrain
from world.scenario import create_origin_world
from world.wildlife import WildlifeCreature, advance_wildlife


class LargeWorldTests(unittest.TestCase):
    def test_origin_world_is_large_and_has_elevation(self):
        world, _ = create_origin_world(seed=41)
        self.assertEqual((world.map.width, world.map.height), (64, 48))
        self.assertGreater(len(world.map.elevations), 2500)
        self.assertGreater(max(world.map.elevations.values()), 0.9)
        self.assertTrue(any(tile.terrain == Terrain.MOUNTAIN for tile in world.map.tiles.values()))
        self.assertTrue(any(tile.terrain == Terrain.FOREST for tile in world.map.tiles.values()))
        self.assertTrue(any(tile.terrain == Terrain.LAKE for tile in world.map.tiles.values()))
        self.assertTrue(any(tile.terrain == Terrain.RIVER for tile in world.map.tiles.values()))

    def test_river_crosses_the_map_from_top_to_bottom(self):
        world, _ = create_origin_world(seed=7)
        river_rows = {
            y for (x, y), tile in world.map.tiles.items()
            if tile.terrain == Terrain.RIVER
        }
        self.assertEqual(min(river_rows), 0)
        self.assertEqual(max(river_rows), world.map.height - 1)

    def test_wildlife_is_real_world_state_and_uses_valid_habitats(self):
        world, _ = create_origin_world(seed=12)
        self.assertGreaterEqual(len(world.wildlife), 20)
        self.assertEqual(len({animal.creature_id for animal in world.wildlife}), len(world.wildlife))
        for animal in world.wildlife:
            self.assertIn(animal.species, {"deer", "boar", "rabbit"})
            self.assertTrue(world.map.in_bounds(animal.x, animal.y))
            self.assertIn(world.map.tile_at(animal.x, animal.y).terrain,
                          {Terrain.FOREST, Terrain.HILLS, Terrain.PLAINS})

    def test_thirsty_wildlife_moves_toward_water_without_entering_it(self):
        world, _ = create_origin_world(seed=2)
        animal = WildlifeCreature("test_rabbit", "rabbit", 25, 24,
                                  hunger=50, thirst=10, energy=90)
        world.wildlife = [animal]
        advance_wildlife(world, 4, random.Random(1))
        self.assertNotEqual((animal.x, animal.y), (25, 24))
        self.assertNotIn(world.map.tile_at(animal.x, animal.y).terrain,
                         {Terrain.RIVER, Terrain.LAKE})
        self.assertGreater(animal.thirst, 10)

    def test_foraging_consumes_finite_food(self):
        world, _ = create_origin_world(seed=4)
        position = next(
            position for position, tile in world.map.tiles.items()
            if tile.terrain == Terrain.FOREST
            and world.map.resource_stock(*position, Resource.FOOD) > 0
        )
        animal = WildlifeCreature("forager", "deer", *position,
                                  hunger=50, thirst=80, energy=80)
        world.wildlife = [animal]
        before = world.map.resource_stock(*position, Resource.FOOD)
        advance_wildlife(world, 4, random.Random(3))
        after = world.map.resource_stock(*position, Resource.FOOD)
        self.assertLess(after, before)
        self.assertGreater(animal.hunger, 49)


if __name__ == "__main__":
    unittest.main()
