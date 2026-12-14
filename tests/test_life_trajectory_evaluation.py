import unittest

from experiments.life_trajectory_evaluation import run_evaluation


class LifeTrajectoryEvaluationTests(unittest.TestCase):
    def test_formative_histories_produce_distinct_action_trajectories(self):
        result = run_evaluation(days=24)
        conditions = result["conditions"]
        self.assertEqual(conditions["social"]["actions"][0], "Visit community")
        self.assertEqual(conditions["solitary"]["actions"][0], "Practise craft")
        self.assertEqual(result["metrics"]["distinct_personalized_trajectories"], 2)

    def test_matched_history_ablation_removes_between_citizen_divergence(self):
        result = run_evaluation(days=24)
        self.assertTrue(result["metrics"]["episodic_ablation_paths_identical"])
        self.assertEqual(
            result["metrics"]["distinct_episodic_ablation_trajectories"], 1
        )

    def test_episode_recall_changes_decisions_over_matched_control(self):
        result = run_evaluation(days=24)
        self.assertGreater(
            result["metrics"]["decisions_changed_by_episode_recall"], 0
        )
        self.assertGreater(result["metrics"]["decision_change_fraction"], 0.0)

    def test_report_identifies_control_definition(self):
        result = run_evaluation(days=8)
        self.assertIn("identical neutral", result["control_definition"])
        self.assertIn("episodic records", result["control_definition"])

    def test_evaluation_is_deterministic(self):
        self.assertEqual(run_evaluation(12), run_evaluation(12))

    def test_invalid_duration_is_rejected(self):
        with self.assertRaises(ValueError):
            run_evaluation(0)
        with self.assertRaises(ValueError):
            run_evaluation(366)


if __name__ == "__main__":
    unittest.main()
