import unittest

from world.scenario import create_origin_world
from world.models import Terrain


class LocalCitizenMovementTests(unittest.TestCase):
    def test_founders_walk_to_gathering_ground_during_day(self):
        world, engine = create_origin_world(seed=7)
        before = {key: (citizen.x, citizen.y) for key, citizen in world.citizens.items()}
        engine.tick(3)
        after = {key: (citizen.x, citizen.y) for key, citizen in world.citizens.items()}
        self.assertTrue(any(before[key] != after[key] for key in before))
        self.assertTrue(any(
            event.category == "citizen_movement" for event in engine.events
        ))

    def test_founders_return_toward_camp_after_work(self):
        world, engine = create_origin_world(seed=7)
        engine.tick(3)
        citizen = world.citizens["c01"]
        work_position = (citizen.x, citizen.y)
        self.assertNotEqual(work_position, (world.settlements["first_camp"].x,
                                            world.settlements["first_camp"].y))
        world.calendar.hour = 15
        engine.tick(1)
        self.assertEqual(citizen.activity_target,
                         (world.settlements["first_camp"].x,
                          world.settlements["first_camp"].y))

    def test_local_path_never_crosses_impassable_terrain(self):
        world, engine = create_origin_world(seed=7)
        for _ in range(12):
            engine.tick(1)
        for citizen in world.citizens.values():
            self.assertTrue(world.map.tile_at(citizen.x, citizen.y).passable)


if __name__ == "__main__":
    unittest.main()
