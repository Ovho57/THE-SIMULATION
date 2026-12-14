import unittest

from ai.future import FuturePlanner
from ai.models import ActionOption, NeedState, NeedType, Personality
from ai.reasoning import ActionForecaster


class FuturePlannerTests(unittest.TestCase):
    def test_planner_compares_candidates_and_returns_a_sequence(self):
        planner = FuturePlanner(horizon=3, beam_width=8)
        needs = NeedState()
        needs.change(NeedType.FOOD, -55)
        actions = [
            ActionOption("Eat", need_relief={NeedType.FOOD: 25}),
            ActionOption("Rest", need_relief={NeedType.REST: 15}, energy_cost=0.02),
            ActionOption("Explore", risk=0.3, energy_cost=0.15),
        ]
        scores = planner.evaluate(actions, needs, Personality(), ActionForecaster())
        self.assertEqual(set(scores), {"Eat", "Rest", "Explore"})
        self.assertIsNotNone(planner.last_plan)
        self.assertEqual(len(planner.last_plan.actions), 3)
        self.assertIn(planner.last_plan.first_action, scores)
        self.assertEqual(planner.last_plan.first_action, planner.last_plan.actions[0])

    def test_simulated_action_changes_only_modeled_needs(self):
        planner = FuturePlanner()
        before = NeedState()
        after = planner._transition(
            before, ActionOption("Drink", need_relief={NeedType.THIRST: 40})
        )
        self.assertEqual(after.satisfaction(NeedType.THIRST), 100.0)
        self.assertEqual(before.satisfaction(NeedType.THIRST), 75.0)
        self.assertEqual(after.satisfaction(NeedType.FOOD), 75.0)

    def test_planner_configuration_is_bounded(self):
        with self.assertRaises(ValueError):
            FuturePlanner(horizon=6)
        with self.assertRaises(ValueError):
            FuturePlanner(beam_width=100)


if __name__ == "__main__":
    unittest.main()
