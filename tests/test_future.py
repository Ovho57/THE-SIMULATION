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


    def test_future_model_prevents_spending_the_same_last_resource_twice(self):
        context = {
            "resources": {"food": 0.2},
            "action_requirements": {"Eat": {"food": 0.2}},
            "action_effects": {"Eat": {"food": -0.2}},
        }
        after_first, value, feasible = FuturePlanner._apply_context_action(context, ActionOption("Eat"))
        self.assertTrue(feasible)
        self.assertAlmostEqual(after_first["resources"]["food"], 0.0)
        after_second, value, feasible = FuturePlanner._apply_context_action(after_first, ActionOption("Eat"))
        self.assertFalse(feasible)

    def test_world_context_records_weather_resources_and_social_partner(self):
        planner = FuturePlanner()
        planner.evaluate(
            [ActionOption("Socialise", social=True)],
            NeedState(), Personality(), ActionForecaster(),
            context={
                "resources": {"food": 4.0, "timber": 2.0},
                "weather": "storm", "season": "winter",
                "social_quality": 0.35, "social_partner": "Ena",
            },
        )
        status = planner.status()
        self.assertEqual(status["context"]["weather"], "storm")
        self.assertEqual(status["context"]["season"], "winter")
        self.assertEqual(status["context"]["social_partner"], "Ena")
        self.assertEqual(status["context"]["resource_stocks"]["food"], 4.0)

    def test_future_weather_forecast_changes_later_work_estimate(self):
        planner = FuturePlanner(horizon=1)
        action = ActionOption("Work", need_relief={NeedType.PURPOSE: 20})
        planner.evaluate(
            [action], NeedState(), Personality(), ActionForecaster(),
            context={"weather_forecast": [{
                "most_likely_weather": "storm",
                "expected_work_factor": 0.65,
                "probabilities": {"storm": 1.0},
            }]},
        )
        self.assertEqual(planner.last_context_summary["weather_forecast"][0]["most_likely_weather"], "storm")
        self.assertLess(
            planner._apply_context_action({"weather_work_factor": 0.65}, action)[1],
            planner._apply_context_action({"weather_work_factor": 1.0}, action)[1],
        )

    def test_future_weather_scales_predicted_farm_output(self):
        context = {
            "resources": {"grain": 0.0},
            "action_effects": {"Work": {"grain": 1.0}},
            "weather_work_factor": 0.65,
            "weather_base_factor": 1.0,
        }
        after, _, feasible = FuturePlanner._apply_context_action(
            context, ActionOption("Work")
        )
        self.assertTrue(feasible)
        self.assertAlmostEqual(after["resources"]["grain"], 0.65)

    def test_independent_companion_actions_can_consume_shared_stock(self):
        planner = FuturePlanner(horizon=1)
        actions = [
            ActionOption("Eat", need_relief={NeedType.FOOD: 20}),
            ActionOption("Rest", need_relief={NeedType.REST: 10}),
        ]
        scores = planner.evaluate(
            actions, NeedState(), Personality(), ActionForecaster(),
            context={
                "resources": {"food": 0.2},
                "action_requirements": {"Eat": {"food": 0.2}},
                "action_effects": {"Eat": {"food": -0.2}},
                "other_agent_resource_deltas": [{"food": -0.2}],
            },
        )
        self.assertNotIn("Eat", scores)
        self.assertIn("Rest", scores)

    def test_work_forecast_accounts_for_bad_weather(self):
        planner = FuturePlanner()
        action = ActionOption("Work", need_relief={NeedType.PURPOSE: 20})
        fair = planner._apply_context_action({"weather_work_factor": 1.0}, action)[1]
        storm = planner._apply_context_action({"weather_work_factor": 0.65, "weather": "storm"}, action)[1]
        self.assertGreater(fair, storm)

if __name__ == "__main__":
    unittest.main()
