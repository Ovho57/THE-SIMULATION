import unittest

from experiments.first_dawn_history_integration import evaluate


class FirstDawnHistoryIntegrationTests(unittest.TestCase):
    def test_uses_matched_real_world_conditions(self):
        report = evaluate(seed=17)
        self.assertTrue(report["matched_starting_world"])
        self.assertEqual(
            [item["condition"] for item in report["conditions"]],
            ["control", "supportive", "adverse"],
        )

    def test_all_conditions_run_through_real_first_dawn_action_loop(self):
        report = evaluate(seed=17)
        for item in report["conditions"]:
            self.assertIn(item["ena_action"], {"Rest", "Sleep", "Drink", "Work", "Eat", "Socialise"})
            self.assertIn("Ena chose to", item["event"])

    def test_episode_recall_is_reported_separately_from_summary_preferences(self):
        report = evaluate(seed=17)
        for item in report["conditions"]:
            self.assertEqual(item["formative_episode_retained"], item["condition"] != "control")

    def test_social_history_can_change_a_real_lifecycle_decision(self):
        report = evaluate(seed=17)
        self.assertTrue(report["episode_recall_changed_action"])
        actions = {item["condition"]: item["ena_action"] for item in report["conditions"]}
        self.assertNotEqual(actions["supportive"], actions["adverse"])

    def test_reproducible_for_fixed_seed(self):
        self.assertEqual(evaluate(seed=17), evaluate(seed=17))

    def test_rejects_negative_seed(self):
        with self.assertRaises(ValueError):
            evaluate(seed=-1)


if __name__ == "__main__":
    unittest.main()
