import unittest

from ai.models import NeedType
from ai.needs import decay_needs
from world.life import run_citizen_life_cycle
from world.movement import _local_target
from world.scenario import create_origin_world
from world.survival import find_nearest_water_bank, is_near_water


class WaterSurvivalTests(unittest.TestCase):
    def test_thirst_decays_over_time(self):
        world, engine = create_origin_world(seed=4)
        needs = world.citizens["c01"].agent.needs
        before = needs.satisfaction(NeedType.THIRST)
        decay_needs(needs, 3)
        self.assertAlmostEqual(needs.satisfaction(NeedType.THIRST), before - 4.8)

    def test_water_bank_search_returns_reachable_land(self):
        world, engine = create_origin_world(seed=4)
        citizen = world.citizens["c01"]
        bank = find_nearest_water_bank(world.map, (citizen.x, citizen.y))
        self.assertIsNotNone(bank)
        self.assertTrue(world.map.tile_at(*bank).passable)
        self.assertTrue(is_near_water(world.map, *bank))

    def test_thirst_changes_local_movement_target_to_water(self):
        world, engine = create_origin_world(seed=4)
        citizen = world.citizens["c01"]
        citizen.agent.needs.values[NeedType.THIRST] = 40
        target = _local_target(world, citizen)
        self.assertIsNotNone(target)
        self.assertTrue(is_near_water(world.map, *target))

    def test_natural_deposits_are_finite_and_seeded(self):
        first, _ = create_origin_world(seed=21)
        repeat, _ = create_origin_world(seed=21)
        other, _ = create_origin_world(seed=22)
        self.assertEqual(first.map.resources, repeat.map.resources)
        self.assertNotEqual(first.map.resources, other.map.resources)
        self.assertTrue(any(
            amount > 0 for deposits in first.map.resources.values()
            for amount in deposits.values()
        ))

    def test_gatherer_collects_finite_timber_into_inventory(self):
        world, engine = create_origin_world(seed=4)
        citizen = world.citizens["c02"]
        target = next(
            position for position, deposits in world.map.resources.items()
            if deposits.get(__import__("world.models", fromlist=["Resource"]).Resource.TIMBER, 0) > 0
        )
        citizen.x, citizen.y = target
        before_deposit = world.map.resource_stock(*target, __import__("world.models", fromlist=["Resource"]).Resource.TIMBER)
        from world.life import _perform_occupation_work
        _perform_occupation_work(world, citizen, world.settlements[citizen.settlement_id],
                                 world.calendar.absolute_hour)
        timber = __import__("world.models", fromlist=["Resource"]).Resource.TIMBER
        self.assertGreater(citizen.inventory.get(timber, 0), 0)
        self.assertLess(world.map.resource_stock(*target, timber), before_deposit)
        self.assertEqual(world.settlements[citizen.settlement_id].stock(timber), 3)

    def test_citizen_drinks_when_thirsty_and_at_water(self):
        world, engine = create_origin_world(seed=4)
        citizen = world.citizens["c01"]
        bank = find_nearest_water_bank(world.map, (citizen.x, citizen.y))
        citizen.x, citizen.y = bank
        citizen.agent.needs.values[NeedType.THIRST] = 20
        events = run_citizen_life_cycle(world, world.calendar.absolute_hour)
        self.assertGreater(citizen.agent.needs.satisfaction(NeedType.THIRST), 20)
        self.assertTrue(any("drank from nearby water" in event.description for event in events))


if __name__ == "__main__":
    unittest.main()
