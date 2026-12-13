import unittest

from ai.models import NeedType
from world.engine import WorldEngine
from world.models import (
    MapTile, MedievalWorld, Resource, Settlement, Terrain, WorldCalendar, WorldMap,
)
from world.scenario import create_founders_world


class MedievalWorldTests(unittest.TestCase):
    def test_founders_scenario_has_eight_citizens_and_three_settlements(self):
        world, engine = create_founders_world()
        self.assertEqual(len(world.citizens), 8)
        self.assertEqual(len(world.settlements), 3)
        self.assertEqual(len(world.houses), 2)
        self.assertEqual(world.name, "The Vale of Alder")
        self.assertEqual(world.calendar.season, "spring")

    def test_map_ascii_contains_settlement_markers(self):
        world, _ = create_founders_world()
        rendered = world.map.render_ascii()
        self.assertIn("C", rendered)
        self.assertEqual(len(rendered.splitlines()), 11)

    def test_mountain_tiles_are_impassable(self):
        tile = MapTile(1, 1, Terrain.MOUNTAIN)
        self.assertFalse(tile.passable)

    def test_clock_advances_days_and_seasons(self):
        calendar = WorldCalendar(day=90, hour=23)
        self.assertTrue(calendar.advance_hour())
        self.assertEqual(calendar.day, 91)
        self.assertEqual(calendar.season, "summer")

    def test_food_consumption_and_shortage(self):
        world, engine = create_founders_world()
        village = world.settlements["willowmere"]
        initial = village.stock(Resource.GRAIN)
        village.change_stock(Resource.GRAIN, -initial)
        before = world.citizens["c05"].agent.needs.satisfaction(NeedType.FOOD)
        engine.tick(18)  # from hour 6 to midnight, then day begins
        after = world.citizens["c05"].agent.needs.satisfaction(NeedType.FOOD)
        self.assertLess(after, before)

    def test_trade_moves_goods_without_creating_them(self):
        world, engine = create_founders_world()
        source = world.settlements["alderkeep"]
        target = world.settlements["thornford"]
        before_total = source.stock(Resource.TIMBER) + target.stock(Resource.TIMBER)
        engine.transfer_goods("alderkeep", "thornford", Resource.TIMBER, 3)
        after_total = source.stock(Resource.TIMBER) + target.stock(Resource.TIMBER)
        self.assertEqual(before_total, after_total)
        self.assertEqual(target.stock(Resource.TIMBER), 10)

    def test_cannot_trade_more_than_available(self):
        world, engine = create_founders_world()
        with self.assertRaises(ValueError):
            engine.transfer_goods("willowmere", "thornford", Resource.GRAIN, 999)

    def test_citizen_cannot_enter_mountain(self):
        world, engine = create_founders_world()
        with self.assertRaises(ValueError):
            engine.move_citizen("c01", 12, 1)

    def test_citizen_movement_records_memory(self):
        world, engine = create_founders_world()
        engine.move_citizen("c01", 5, 4)
        self.assertEqual((world.citizens["c01"].x, world.citizens["c01"].y), (5, 4))
        self.assertGreater(len(world.citizens["c01"].agent.memory), 0)


    def test_world_life_cycle_trains_citizens_from_real_actions(self):
        world, engine = create_founders_world()
        citizen = world.citizens["c05"]
        model = citizen.agent.neural_model
        before_examples = model.training_examples
        events = engine.tick(2)  # reaches world hour 8, the first life-cycle slot
        self.assertEqual(model.training_examples, before_examples + 1)
        self.assertEqual(citizen.agent.experience_replay.status()["stored_experiences"], 1)
        self.assertIn("world_action", [tag for memory in citizen.agent.memory.recent(limit=10)
                                      for tag in memory.tags])
        self.assertTrue(any(event.category == "citizen_action" for event in events))

    def test_eating_uses_real_settlement_grain(self):
        world, engine = create_founders_world()
        citizen = world.citizens["c05"]
        settlement = world.settlements[citizen.settlement_id]
        settlement.change_stock(Resource.GRAIN, -19.8)
        citizen.agent.needs.change(NeedType.FOOD, -65)
        before = settlement.stock(Resource.GRAIN)
        engine.tick(2)
        after = settlement.stock(Resource.GRAIN)
        self.assertLess(after, before)

    def test_tick_rejects_zero_hours(self):
        world, engine = create_founders_world()
        with self.assertRaises(ValueError):
            engine.tick(0)


if __name__ == "__main__":
    unittest.main()
