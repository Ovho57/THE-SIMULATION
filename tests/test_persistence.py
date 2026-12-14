"""End-to-end tests for complete world save and resume."""
import json
import tempfile
import unittest
from pathlib import Path

from ai.models import NeedType
from world.models import Resource
from world.movement import shortest_path
from world.persistence import SaveFormatError, load_world, save_world
from world.scenario import create_founders_world, create_origin_world


class WorldPersistenceTests(unittest.TestCase):
    def test_round_trip_preserves_world_citizens_and_engine_state(self):
        world, engine = create_founders_world(seed=73)
        engine.tick(10)
        citizen = world.citizens["c05"].agent
        citizen.needs.change(NeedType.FOOD, -23)
        citizen.add_belief("The northern road is unsafe", 0.72)
        citizen.remember("I found a useful herb patch", ("herbs", "discovery"), 0.8,
                         world.calendar.absolute_hour, "discovery")
        citizen.neural_model.train(tuple([0.25] * citizen.neural_model.input_count), 0.9)
        citizen.experience_replay.learn(
            citizen.neural_model, tuple([0.4] * citizen.neural_model.input_count), 0.7
        )
        travelling = world.citizens["c05"]
        travelling.destination_settlement_id = "alderkeep"
        travelling.travel_route = shortest_path(
            world.map, (travelling.x, travelling.y),
            (world.settlements["alderkeep"].x, world.settlements["alderkeep"].y),
        )[1:]
        world.weather = "rain"
        world.chronicles.append("A private test chronicle entry.")
        engine.tick(1)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "vale.json"
            save_world(world, engine, path)
            self.assertTrue(path.exists())
            self.assertFalse(path.with_name(path.name + ".tmp").exists())
            raw = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(raw["format"], "the-simulation-world")
            self.assertEqual(raw["version"], 1)
            self.assertIn("world", raw)
            self.assertIn("engine", raw)

            loaded_world, loaded_engine = load_world(path)

        self.assertEqual(loaded_world.name, world.name)
        self.assertEqual(loaded_world.calendar, world.calendar)
        self.assertEqual(loaded_world.weather, world.weather)
        self.assertEqual(loaded_world.map.tiles, world.map.tiles)
        self.assertEqual(loaded_world.map.resources, world.map.resources)
        self.assertEqual(loaded_world.map.resource_capacity, world.map.resource_capacity)
        self.assertEqual(loaded_world.chronicles, world.chronicles)
        self.assertEqual(loaded_world.settlements["alderkeep"].stores,
                         world.settlements["alderkeep"].stores)
        self.assertEqual(loaded_world.houses["house_ashford"].treasury,
                         world.houses["house_ashford"].treasury)
        self.assertEqual(loaded_world.citizens["c05"].travel_route,
                         world.citizens["c05"].travel_route)

        restored = loaded_world.citizens["c05"].agent
        self.assertEqual(restored.status(), citizen.status())
        self.assertEqual(restored.beliefs, citizen.beliefs)
        self.assertEqual(restored.memory.recent(20), citizen.memory.recent(20))
        self.assertEqual(restored.neural_model.w1, citizen.neural_model.w1)
        self.assertEqual(restored.experience_replay.status(),
                         citizen.experience_replay.status())
        self.assertEqual(loaded_engine.events, engine.events)
        self.assertEqual(loaded_engine.communication.dialogue.history,
                         engine.communication.dialogue.history)

        # A restored session must continue with the same seeded random sequence.
        expected = engine.tick(8)
        actual = loaded_engine.tick(8)
        self.assertEqual(actual, expected)
        self.assertEqual(loaded_world.calendar, world.calendar)


    def test_primitive_storage_tools_buildings_and_crops_survive_save_load(self):
        world, engine = create_origin_world(seed=91)
        camp = world.settlements["first_camp"]
        camp.buildings["shelter"] = 1
        camp.farm_plots.append({"planted_day": 3, "growth": 2.5})
        world.citizens["c01"].tools["stone_axe"] = 1
        world.citizens["c01"].inventory[Resource.STONE] = 0.4
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "first-dawn.json"
            save_world(world, engine, path)
            restored_world, restored_engine = load_world(path)
        restored_camp = restored_world.settlements["first_camp"]
        self.assertEqual(restored_camp.storage_capacity, 30.0)
        self.assertEqual(restored_camp.buildings, {"shelter": 1})
        self.assertEqual(restored_camp.farm_plots, [{"planted_day": 3, "growth": 2.5}])
        self.assertEqual(restored_world.citizens["c01"].tools, {"stone_axe": 1})
        self.assertEqual(restored_world.citizens["c01"].inventory[Resource.STONE], 0.4)
        self.assertEqual(restored_world.map.elevations, world.map.elevations)
        self.assertEqual(restored_world.wildlife, world.wildlife)

    def test_rejects_wrong_format_and_unsupported_version(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text(json.dumps({"format": "other", "version": 1}))
            with self.assertRaises(SaveFormatError):
                load_world(path)
            path.write_text(json.dumps({
                "format": "the-simulation-world", "version": 999,
                "world": {}, "engine": {},
            }))
            with self.assertRaises(SaveFormatError):
                load_world(path)

    def test_rejects_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.json"
            path.write_text("{not valid json")
            with self.assertRaises(SaveFormatError):
                load_world(path)

    def test_refuses_to_save_an_engine_attached_to_another_world(self):
        first_world, first_engine = create_founders_world(seed=1)
        second_world, _ = create_founders_world(seed=2)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                save_world(second_world, first_engine, Path(directory) / "wrong.json")


if __name__ == "__main__":
    unittest.main()
