import unittest
from pathlib import Path

from ai.agent import CitizenAgent
from ai.models import ActionOption, NeedState, NeedType, Personality
from ai.neural import INPUT_COUNT, NeuralActionModel, action_features


class NeuralModelTests(unittest.TestCase):
    def test_feature_encoder_returns_fixed_bounded_vector(self):
        action = ActionOption("Rest", need_relief={NeedType.REST: 60})
        features = action_features(action, NeedState(), Personality())
        self.assertEqual(len(features), INPUT_COUNT)
        self.assertTrue(all(0.0 <= value <= 1.0 for value in features))

    def test_network_learns_from_repeated_positive_examples(self):
        model = NeuralActionModel(seed=7)
        features = tuple(0.25 for _ in range(INPUT_COUNT))
        before = model.predict(features)
        for _ in range(30):
            model.train(features, 0.95, epochs=24)
        after = model.predict(features)
        self.assertGreater(after, before)
        self.assertEqual(model.training_examples, 30)

    def test_citizen_trains_network_after_action_outcome(self):
        citizen = CitizenAgent("citizen-test", "Test Citizen", 30)
        action = ActionOption("Rest", need_relief={NeedType.REST: 60})
        decision = citizen.decide([action])
        self.assertEqual(decision.action.name, "Rest")
        self.assertEqual(citizen.neural_model.training_examples, 3000)

        citizen.record_outcome("Rest", "felt rested", emotional_weight=0.8)
        self.assertEqual(citizen.neural_model.training_examples, 3001)
        self.assertEqual(citizen.status()["neural_model"]["training_examples"], 3001)

    def test_trained_checkpoint_loads_and_has_low_validation_error(self):
        checkpoint = Path(__file__).parents[1] / "ai" / "neural_checkpoint.json"
        model = NeuralActionModel.from_checkpoint(checkpoint)
        self.assertEqual(model.training_examples, 3000)
        self.assertLess(model.pretraining_info["held_out_mse_after"], 0.002)
        self.assertGreater(model.pretraining_info["optimizer_updates"], 200000)

    def test_citizens_get_independent_copies_of_pretrained_weights(self):
        first = CitizenAgent("citizen-one", "One", 25)
        second = CitizenAgent("citizen-two", "Two", 25)
        self.assertEqual(first.neural_model.w1, second.neural_model.w1)
        first.neural_model.train(tuple(0.4 for _ in range(INPUT_COUNT)), 0.9)
        self.assertNotEqual(first.neural_model.w1, second.neural_model.w1)

    def test_untrained_network_does_not_change_rule_based_scores(self):
        from ai.decision import choose_action

        actions = [
            ActionOption("Rest", need_relief={NeedType.REST: 60}),
            ActionOption("Work", need_relief={NeedType.PURPOSE: 30}),
        ]
        model = NeuralActionModel(seed=11)
        plain = choose_action(actions, NeedState(), Personality())
        combined = choose_action(actions, NeedState(), Personality(),
                                 neural_model=model)
        self.assertEqual(plain.action.name, combined.action.name)
        self.assertEqual(plain.score, combined.score)


if __name__ == "__main__":
    unittest.main()
