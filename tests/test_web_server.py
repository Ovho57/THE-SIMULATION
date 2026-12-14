import unittest

from world.web_server import snapshot


class BrowserWorldSnapshotTests(unittest.TestCase):
    def test_snapshot_contains_map_settlements_and_founders(self):
        state = snapshot()
        self.assertEqual((state["width"], state["height"]), (64, 48))
        self.assertEqual(len(state["tiles"]), 64 * 48)
        self.assertTrue(all(0.0 <= tile["elevation"] <= 1.0 for tile in state["tiles"]))
        self.assertGreaterEqual(len(state["wildlife"]), 20)
        self.assertEqual(len(state["settlements"]), 1)
        self.assertEqual(len(state["citizens"]), 2)
        self.assertEqual(state["season"], "spring")
        self.assertIn(state["weather"], {"fair", "cloudy", "rain", "storm", "snow", "drought", "harmattan"})
        self.assertIsInstance(state["temperature_c"], float)
        self.assertEqual(state["world"], "The First Dawn")
        self.assertEqual(state["settlements"][0]["name"], "First Camp")

    def test_origin_population_is_one_male_and_one_female(self):
        genders = sorted(citizen["gender"] for citizen in snapshot()["citizens"])
        self.assertEqual(genders, ["female", "male"])
        positions = {(citizen["x"], citizen["y"]) for citizen in snapshot()["citizens"]}
        self.assertEqual(len(positions), 2)

    def test_citizen_snapshot_contains_inspectable_needs(self):
        citizen = snapshot()["citizens"][0]
        self.assertIn("name", citizen)
        self.assertIn("occupation", citizen)
        for need in ("food", "thirst", "social", "rest"):
            self.assertGreaterEqual(citizen[need], 0)
            self.assertLessEqual(citizen[need], 100)

    def test_citizen_snapshot_exposes_model_cognitive_state(self):
        citizen = snapshot()["citizens"][0]
        self.assertIn("mind", citizen)
        self.assertIn("goals", citizen["mind"])
        self.assertIn("emotions", citizen["mind"])
        self.assertIn("memory_count", citizen["mind"])
        self.assertIn("last_action", citizen["mind"])
        self.assertIn("decision_reasoning", citizen["mind"])


if __name__ == "__main__":
    unittest.main()
