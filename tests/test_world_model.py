import unittest

from ai.world_model import CitizenWorldModel


class CitizenWorldModelTests(unittest.TestCase):
    def test_model_learns_action_frequencies_and_scores_predictions(self):
        model = CitizenWorldModel()
        predicted = model.predict_action(
            "ena", "farmer", 12, {"Eat": 0.7, "Rest": 0.3}
        )
        self.assertGreater(predicted["Eat"], predicted["Rest"])
        model.observe_action("ena", "farmer", 12, "Eat", {"food": -0.2})
        status = model.status()
        self.assertEqual(status["observations"], 1)
        self.assertEqual(status["prediction_count"], 1)
        self.assertEqual(status["accuracy"], 1.0)
        self.assertIsNotNone(status["brier_score"])

    def test_model_learns_resource_effects_from_observation(self):
        model = CitizenWorldModel()
        model.observe_action("ena", "farmer", 10, "Work", {"grain": 0.45})
        model.observe_action("ena", "farmer", 10, "Work", {"grain": 0.55})
        effects = model.expected_effects("farmer", "Work")
        self.assertAlmostEqual(effects["grain"], 0.5)
        self.assertAlmostEqual(
            model.effect_confidence("farmer", "Work", "grain"), 2 / 7
        )

    def test_predictions_are_personal_and_contextual(self):
        model = CitizenWorldModel()
        model.predict_action("ena", "farmer", 12, {"Eat": 0.8, "Rest": 0.2})
        model.observe_action("ena", "farmer", 12, "Eat", {})
        work = model.predict_action("ena", "farmer", 10, {"Work": 0.8, "Rest": 0.2})
        self.assertGreater(work["Work"], work["Rest"])
        self.assertEqual(model.status()["learned_action_contexts"], 1)


if __name__ == "__main__":
    unittest.main()
