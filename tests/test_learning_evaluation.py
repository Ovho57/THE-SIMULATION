import unittest

from experiments.learning_evaluation import run_evaluation
from world.scenario import create_founders_world


class ControlledLearningEvaluationTests(unittest.TestCase):
    def test_learning_switch_disables_online_neural_and_skill_updates(self):
        world, engine = create_founders_world()
        citizen = world.citizens["c05"]
        citizen.agent.learning_enabled = False
        initial_examples = citizen.agent.neural_model.training_examples
        engine.tick(2)
        self.assertEqual(citizen.agent.development.skills.get("farmer", 0.0), 0.0)
        self.assertEqual(citizen.agent.neural_model.training_examples, initial_examples)
        self.assertEqual(citizen.agent.action_experience, {})

    def test_paired_evaluation_has_matching_citizens_and_control(self):
        report = run_evaluation(days=2)
        self.assertEqual(report["days_simulated_per_group"], 2)
        self.assertEqual(set(report["adaptive_learning"]["citizens"]),
                         set(report["skill_and_neural_learning_disabled_control"]["citizens"]))
        for citizen in report["skill_and_neural_learning_disabled_control"]["citizens"].values():
            self.assertEqual(citizen["skill"], 0.0)
            self.assertEqual(citizen["online_neural_updates"], 0)


if __name__ == "__main__":
    unittest.main()
