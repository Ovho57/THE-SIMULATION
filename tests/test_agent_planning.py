import unittest

from ai.agent import CitizenAgent
from ai.models import ActionOption
from ai.planning_models import LongTermGoal, Plan, PlanStep


class TestAgentPlanningIntegration(unittest.TestCase):
    def test_ready_plan_step_influences_action_choice(self):
        citizen = CitizenAgent("c1", "Ama", 25)
        citizen.add_long_term_goal(LongTermGoal(
            "career", "Develop a career", "Gain a stable occupation",
            priority=0.8
        ))
        citizen.add_plan(Plan("career-plan", "career", [
            PlanStep(
                "learn", "Study a useful skill", "study_skill",
                "A skill is learned", "World confirms skill learning"
            )
        ]))

        decision = citizen.decide([
            ActionOption("rest"),
            ActionOption("study_skill"),
        ])

        self.assertEqual(decision.action.name, "study_skill")
        self.assertIn("advances an active long-term plan", decision.reasoning)

    def test_planning_does_not_create_world_actions(self):
        citizen = CitizenAgent("c2", "Kojo", 30)
        citizen.add_long_term_goal(LongTermGoal(
            "goal", "Reach a goal", "Goal achieved"
        ))
        citizen.add_plan(Plan("plan", "goal", [
            PlanStep("step", "Do something", "unavailable_action",
                     "Outcome", "World confirms outcome")
        ]))

        decision = citizen.decide([ActionOption("available_action")])
        self.assertEqual(decision.action.name, "available_action")


if __name__ == "__main__":
    unittest.main()
