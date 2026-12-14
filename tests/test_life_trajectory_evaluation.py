import unittest

from experiments.life_trajectory_evaluation import run_evaluation


class LifeTrajectoryEvaluationTests(unittest.TestCase):
    def test_formative_histories_produce_distinct_action_trajectories(self):
        result = run_evaluation(days=24)
        conditions = result["conditions"]
        self.assertEqual(
            conditions["social"]["actions"][0],
            "Visit community",
        )
        self.assertEqual(
            conditions["solitary"]["actions"][0],
            "Practise craft",
        )
        self.assertEqual(
            result["metrics"]["distinct_personalized_trajectories"],
            2,
        )

    def test_history_ablation_removes_between_citizen_divergence(self):
        result = run_evaluation(days=24)
        self.assertTrue(result["metrics"]["ablation_sequences_identical"])
        self.assertEqual(result["metrics"]["distinct_ablated_trajectories"], 1)

    def test_reported_history_effect_is_measurable(self):
        result = run_evaluation(days=24)
        self.assertGreater(
            result["metrics"]["history_affected_decisions_vs_neutral"],
            0,
        )
        self.assertGreater(
            result["metrics"]["history_affected_decision_fraction"],
            0.0,
        )

    def test_evaluation_is_deterministic(self):
        self.assertEqual(run_evaluation(12), run_evaluation(12))

    def test_invalid_duration_is_rejected(self):
        with self.assertRaises(ValueError):
            run_evaluation(0)
        with self.assertRaises(ValueError):
            run_evaluation(366)


if __name__ == "__main__":
    unittest.main()
