import unittest

from ai.models import NeedType
from world.engine import WorldEngine
from world.models import (
    MapTile, MedievalWorld, Resource, Settlement, Terrain, WorldCalendar, WorldMap,
)
from world.scenario import create_founders_world
from world.life import _perform_occupation_work
from world.economy import clear_market
from world.governance import run_governance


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
        self.assertIn("Work", citizen.agent.action_experience)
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

    def test_farmer_production_depends_on_season_and_weather(self):
        world, _ = create_founders_world()
        farmer = world.citizens["c05"]
        settlement = world.settlements[farmer.settlement_id]
        before = settlement.stock(Resource.GRAIN)
        _, _, success, output = _perform_occupation_work(world, farmer, settlement, 8)
        self.assertGreater(output, 0)
        self.assertGreater(settlement.stock(Resource.GRAIN), before)
        self.assertGreater(success, 0)

        storm_world, _ = create_founders_world()
        storm_world.weather = "storm"
        storm_farmer = storm_world.citizens["c05"]
        storm_settlement = storm_world.settlements[storm_farmer.settlement_id]
        _, _, _, storm_output = _perform_occupation_work(
            storm_world, storm_farmer, storm_settlement, 8
        )
        self.assertLess(storm_output, output)

    def test_blacksmith_consumes_inputs_before_producing_coin(self):
        world, _ = create_founders_world()
        smith = world.citizens["c03"]
        settlement = world.settlements[smith.settlement_id]
        iron_before = settlement.stock(Resource.IRON)
        timber_before = settlement.stock(Resource.TIMBER)
        coin_before = settlement.stock(Resource.COIN)
        _, detail, success, output = _perform_occupation_work(world, smith, settlement, 8)
        self.assertIn("used 0.2 iron", detail)
        self.assertAlmostEqual(settlement.stock(Resource.IRON), iron_before - 0.2)
        self.assertAlmostEqual(settlement.stock(Resource.TIMBER), timber_before - 0.1)
        self.assertGreater(settlement.stock(Resource.COIN), coin_before)
        self.assertGreater(success, 0)
        self.assertGreater(output, 0)

    def test_weaver_produces_wool_from_flock(self):
        world, _ = create_founders_world()
        weaver = world.citizens["c06"]
        settlement = world.settlements[weaver.settlement_id]
        before = settlement.stock(Resource.WOOL)
        _, _, _, output = _perform_occupation_work(world, weaver, settlement, 8)
        self.assertGreater(output, 0)
        self.assertGreater(settlement.stock(Resource.WOOL), before)

    def test_repeated_occupation_practice_develops_skill(self):
        world, _ = create_founders_world()
        farmer = world.citizens["c05"]
        settlement = world.settlements[farmer.settlement_id]
        before = farmer.agent.development.skills.get("farmer", 0.0)
        for hour in range(4):
            _perform_occupation_work(world, farmer, settlement, 8 + hour)
        after = farmer.agent.development.skills["farmer"]
        self.assertGreater(after, before)
        self.assertEqual(farmer.agent.development.exposure_counts["farmer"], 4)


    def test_sleep_schedule_activates_during_night(self):
        world, engine = create_founders_world()
        citizen = world.citizens["c05"]
        citizen.agent.needs.change(NeedType.REST, -80)
        world.calendar.hour = 23
        events = engine.tick(1)
        action = next(event.description for event in events
                      if event.category == "citizen_action"
                      and event.description.startswith(f"{citizen.agent.name} chose"))
        self.assertIn("sleep", action)

    def test_governance_collects_real_tax_and_funds_food_relief(self):
        world, _ = create_founders_world()
        house = world.houses["house_mere"]
        seat = world.settlements["willowmere"]
        donor = world.settlements["alderkeep"]
        seat.change_stock(Resource.GRAIN, -seat.stock(Resource.GRAIN))
        treasury_before = house.treasury
        coin_before = seat.stock(Resource.COIN)
        events = run_governance(world, 24)
        self.assertGreater(house.treasury, treasury_before - 2.0)
        self.assertLess(seat.stock(Resource.COIN), coin_before)
        self.assertTrue(any(item[1] == "house_relief" for item in events))
        self.assertGreater(seat.stock(Resource.GRAIN), 0)
        self.assertGreater(donor.stock(Resource.GRAIN), 0)

    def test_market_trades_goods_for_coin_without_creating_resources(self):
        world, _ = create_founders_world()
        buyer = world.settlements["thornford"]
        seller = world.settlements["alderkeep"]
        buyer.change_stock(Resource.GRAIN, -buyer.stock(Resource.GRAIN))
        total_grain_before = sum(s.stock(Resource.GRAIN) for s in world.settlements.values())
        total_coin_before = sum(s.stock(Resource.COIN) for s in world.settlements.values())
        events = clear_market(world, 24)
        total_grain_after = sum(s.stock(Resource.GRAIN) for s in world.settlements.values())
        total_coin_after = sum(s.stock(Resource.COIN) for s in world.settlements.values())
        self.assertGreater(buyer.stock(Resource.GRAIN), 0)
        self.assertEqual(total_grain_before, total_grain_after)
        self.assertAlmostEqual(total_coin_before, total_coin_after)
        self.assertTrue(any(item[1] == "market_trade" for item in events))


    def test_daily_world_cycle_consolidates_repeated_personal_memories(self):
        world, engine = create_founders_world()
        agent = world.citizens["c05"].agent
        agent.remember("A good harvest", ("harvest", "work"), 0.2, 1)
        agent.remember("Another good harvest", ("harvest", "work"), 0.3, 2)
        world.calendar.hour = 23
        engine.tick(1)
        self.assertIn("harvest", agent.memory_consolidator.themes)
        self.assertEqual(agent.memory_consolidator.themes["harvest"].episode_count, 2)


    def test_social_encounter_order_and_pairing_can_vary_by_seed(self):
        def first_encounter(seed):
            world, engine = create_founders_world(seed=seed)
            events = engine._social_encounters(world.calendar.absolute_hour)
            return tuple(event.description for event in events)

        first = first_encounter(11)
        second = first_encounter(29)
        self.assertNotEqual(first, second)

    def test_social_encounters_are_reproducible_with_same_seed(self):
        def encounter_log(seed):
            world, engine = create_founders_world(seed=seed)
            return tuple(event.description for event in engine._social_encounters(
                world.calendar.absolute_hour
            ))

        self.assertEqual(encounter_log(41), encounter_log(41))

    def test_tick_rejects_zero_hours(self):
        world, engine = create_founders_world()
        with self.assertRaises(ValueError):
            engine.tick(0)


if __name__ == "__main__":
    unittest.main()
