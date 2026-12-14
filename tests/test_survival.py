import unittest
import random

from ai.models import NeedType
from ai.needs import decay_needs
from world.life import run_citizen_life_cycle
from world.movement import _advance_local_movement, _local_target
from world.life import _perform_occupation_work
from world.models import Resource
from world.scenario import create_origin_world
from world.survival import find_nearest_water_bank, is_near_water
from world.primitive import _development_options, regenerate_natural_resources, run_primitive_development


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
            if deposits.get(Resource.TIMBER, 0) > 0
        )
        citizen.x, citizen.y = target
        before_deposit = world.map.resource_stock(*target, Resource.TIMBER)
        _perform_occupation_work(world, citizen, world.settlements[citizen.settlement_id],
                                 world.calendar.absolute_hour)
        timber = Resource.TIMBER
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


    def test_camp_storage_capacity_prevents_overfilling(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        camp.change_stock(Resource.FOOD, 100)
        self.assertLessEqual(sum(camp.stores.values()), camp.storage_capacity)

    def test_citizen_crafts_tool_and_consumes_materials(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        camp.change_stock(Resource.TIMBER, -2)
        camp.change_stock(Resource.STONE, 1)
        before_timber, before_stone = camp.stock(Resource.TIMBER), camp.stock(Resource.STONE)
        events = run_primitive_development(world, 4, random.Random(4))
        self.assertEqual(world.citizens["c02"].tools.get("stone_axe"), 1)
        self.assertAlmostEqual(camp.stock(Resource.TIMBER), before_timber - 1)
        self.assertAlmostEqual(camp.stock(Resource.STONE), before_stone - 1)
        self.assertTrue(any(event.category == "crafting" for event in events))

    def test_citizens_can_construct_shelter(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        camp.change_stock(Resource.TIMBER, 1)
        events = run_primitive_development(world, 4, random.Random(4))
        self.assertEqual(camp.buildings.get("shelter"), 1)
        self.assertTrue(any(event.category == "construction" for event in events))

    def test_agriculture_plants_and_grows_a_crop_plot(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        camp.change_stock(Resource.FOOD, -11)
        camp.change_stock(Resource.TIMBER, -2)
        world.calendar.day = 2
        events = run_primitive_development(world, 24, random.Random(4))
        self.assertEqual(len(camp.farm_plots), 1)
        self.assertEqual(camp.fields, 1)
        self.assertTrue(any(event.category == "agriculture" for event in events))
        self.assertEqual(camp.farm_plots[0]["growth"], 0)
        world.calendar.day = 3
        run_primitive_development(world, 48, random.Random(4))
        self.assertEqual(camp.farm_plots[0]["growth"], 1)


    def test_wild_food_and_timber_regrow_but_never_exceed_ecological_capacity(self):
        world, engine = create_origin_world(seed=17)
        position = next(
            pos for pos, deposits in world.map.resources.items()
            if deposits.get(Resource.FOOD, 0) > 0 and deposits.get(Resource.TIMBER, 0) > 0
        )
        food_cap = world.map.resource_capacity[position][Resource.FOOD]
        timber_cap = world.map.resource_capacity[position][Resource.TIMBER]
        world.map.change_resource(*position, Resource.FOOD, -0.5)
        world.map.change_resource(*position, Resource.TIMBER, -0.5)
        regenerate_natural_resources(world)
        self.assertGreater(world.map.resource_stock(*position, Resource.FOOD), food_cap - 0.5)
        self.assertGreater(world.map.resource_stock(*position, Resource.TIMBER), timber_cap - 0.5)
        world.map.change_resource(*position, Resource.FOOD, 100)
        self.assertLessEqual(world.map.resource_stock(*position, Resource.FOOD), food_cap)

    def test_full_storage_does_not_destroy_citizen_inventory(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        camp.change_stock(Resource.FOOD, 10.5)
        citizen = world.citizens["c01"]
        citizen.x, citizen.y = camp.x, camp.y
        citizen.inventory[Resource.TIMBER] = 2.0
        events = _advance_local_movement(world, citizen, world.calendar.absolute_hour)
        self.assertAlmostEqual(camp.stock(Resource.TIMBER), 3.5)
        self.assertAlmostEqual(citizen.inventory[Resource.TIMBER], 1.5)
        self.assertTrue(any(event.category == "resource_delivery" for event in events))


    def test_storehouse_is_delayed_until_storage_pressure_is_high(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        camp.storage_capacity = 100
        camp.change_stock(Resource.TIMBER, 2)
        camp.change_stock(Resource.STONE, 2)
        self.assertNotIn("storehouse", [name for _, name in _development_options(world, camp)])
        camp.storage_capacity = 30
        self.assertIn("storehouse", [name for _, name in _development_options(world, camp)])

    def test_farming_preserves_emergency_food_reserve(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        events = run_primitive_development(world, 4, random.Random(4))
        self.assertEqual(camp.farm_plots, [])
        self.assertEqual(camp.stock(Resource.FOOD), 14)

    def test_crop_growth_continues_across_year_boundary(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        camp.farm_plots.append({
            "planted_day": 360, "planted_absolute_day": 360,
            "last_growth_absolute_day": 360, "growth": 2,
        })
        world.calendar.year = 2
        world.calendar.day = 1
        run_primitive_development(world, world.calendar.absolute_hour, random.Random(4))
        self.assertEqual(camp.farm_plots[0]["growth"], 3)

    def test_partial_crop_harvest_cannot_duplicate_food(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        camp.change_stock(Resource.FOOD, 11)
        camp.farm_plots.append({"planted_day": 1, "growth": 5, "last_growth_day": 1})
        before = camp.stock(Resource.FOOD)
        run_primitive_development(world, 48, random.Random(4))
        self.assertAlmostEqual(camp.stock(Resource.FOOD), before)
        camp.change_stock(Resource.FOOD, -1)
        run_primitive_development(world, 52, random.Random(4))
        self.assertAlmostEqual(camp.stock(Resource.FOOD), before)
        self.assertAlmostEqual(camp.farm_plots[0]["harvest_remaining"], 4)
        camp.change_stock(Resource.FOOD, -1)
        run_primitive_development(world, 56, random.Random(4))
        self.assertAlmostEqual(camp.stock(Resource.FOOD), before)
        self.assertAlmostEqual(camp.farm_plots[0]["harvest_remaining"], 3)

    def test_ripe_crop_is_not_lost_when_storage_is_full(self):
        world, engine = create_origin_world(seed=4)
        camp = world.settlements["first_camp"]
        camp.change_stock(Resource.FOOD, 11)
        camp.farm_plots.append({"planted_day": 1, "growth": 5})
        before = camp.stock(Resource.FOOD)
        events = run_primitive_development(world, 48, random.Random(4))
        self.assertEqual(camp.stock(Resource.FOOD), before)
        self.assertEqual(camp.farm_plots[0]["growth"], 5)
        self.assertFalse(any(event.category == "harvest" for event in events))


if __name__ == "__main__":
    unittest.main()
