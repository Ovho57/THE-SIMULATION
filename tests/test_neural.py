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


    def test_experience_replay_is_private_bounded_and_revisits_old_examples(self):
        from ai.learning import ExperienceReplay

        model = NeuralActionModel(seed=19)
        replay = ExperienceReplay(capacity=3, replay_count=2, seed=19)
        features_a = tuple(0.1 for _ in range(INPUT_COUNT))
        features_b = tuple(0.9 for _ in range(INPUT_COUNT))
        self.assertEqual(replay.learn(model, features_a, 0.2), 0)
        self.assertEqual(replay.learn(model, features_b, 0.8), 1)
        self.assertEqual(replay.status()["stored_experiences"], 2)
        replay.learn(model, features_a, 0.3)
        replay.learn(model, features_b, 0.7)
        self.assertEqual(replay.status()["stored_experiences"], 3)
        self.assertEqual(replay.status()["capacity"], 3)

    def test_citizen_replay_buffer_learns_only_from_own_recorded_outcomes(self):
        first = CitizenAgent("replay-one", "First", 25)
        second = CitizenAgent("replay-two", "Second", 25)
        action = ActionOption("Rest", need_relief={NeedType.REST: 60})
        first.decide([action])
        first.record_outcome("Rest", "rested", emotional_weight=0.8)
        first.decide([action])
        first.record_outcome("Rest", "rested again", emotional_weight=0.7)
        self.assertEqual(first.experience_replay.status()["stored_experiences"], 2)
        self.assertEqual(second.experience_replay.status()["stored_experiences"], 0)
        self.assertEqual(first.neural_model.training_examples, 3003)

    def test_trained_checkpoint_loads_and_has_low_validation_error(self):
        checkpoint = Path(__file__).parents[1] / "ai" / "neural_checkpoint.json"
        model = NeuralActionModel.from_checkpoint(checkpoint)
        self.assertEqual(model.training_examples, 3000)
        self.assertLess(model.pretraining_info["held_out_mse_after"], 0.002)
        self.assertGreater(model.pretraining_info["optimizer_updates"], 200000)

    def test_pretrained_checkpoint_starts_with_no_personal_learning_evidence(self):
        checkpoint = Path(__file__).parents[1] / "ai" / "neural_checkpoint.json"
        model = NeuralActionModel.from_checkpoint(checkpoint)
        self.assertEqual(model.training_examples, 3000)
        self.assertEqual(model.online_training_examples, 0)
        model.train(tuple(0.3 for _ in range(INPUT_COUNT)), 0.8)
        self.assertEqual(model.online_training_examples, 1)

    def test_neural_influence_grows_with_personal_learning(self):
        from ai.decision import choose_action

        checkpoint = Path(__file__).parents[1] / "ai" / "neural_checkpoint.json"
        model = NeuralActionModel.from_checkpoint(checkpoint)
        actions = [
            ActionOption("Rest", need_relief={NeedType.REST: 60}),
            ActionOption("Work", need_relief={NeedType.PURPOSE: 30}),
        ]
        decision = choose_action(actions, NeedState(), Personality(),
                                 neural_model=model)
        self.assertTrue(any("confidence 0.25" in reason
                            for reason in decision.reasoning))
        features = action_features(actions[0], NeedState(), Personality())
        for _ in range(20):
            model.train(features, 0.9)
        decision = choose_action(actions, NeedState(), Personality(),
                                 neural_model=model)
        self.assertTrue(any("confidence 1.00" in reason
                            for reason in decision.reasoning))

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
