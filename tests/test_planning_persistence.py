import tempfile
import unittest
from pathlib import Path

from ai.planning import PlanningSystem
from ai.planning_models import LongTermGoal, Plan, PlanStep, StepStatus
from ai.planning_persistence import load_planning, save_planning


class TestPlanningPersistence(unittest.TestCase):
    def test_round_trip_preserves_goal_plan_and_resource_data(self):
        system = PlanningSystem()
        system.add_goal(LongTermGoal(
            "home", "Build a home", "A safe home", priority=0.9,
            created_at=2, deadline=50
        ))
        system.add_plan(Plan("home-plan", "home", [
            PlanStep(
                "gather", "Gather timber", "gather_timber",
                "Timber gathered", "World confirms timber",
                resource_requirements={"energy": 2.5},
            ),
            PlanStep(
                "build", "Build the home", "build_home",
                "Home built", "World confirms construction",
                dependencies=("gather",),
            ),
        ]))
        system.start_step("home-plan", "gather", 3, {"energy": 3})
        system.record_step_outcome(
            "home-plan", "gather", True, "Timber gathered", 4
        )

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "planning.json"
            save_planning(system, path)
            restored = load_planning(path)

        goal = restored.goals["home"]
        plan = restored.plans["home-plan"]
        self.assertEqual(goal.description, "Build a home")
        self.assertEqual(plan.steps[0].status, StepStatus.COMPLETED)
        self.assertEqual(plan.steps[1].status, StepStatus.READY)
        self.assertEqual(plan.steps[0].resource_requirements, {"energy": 2.5})
        self.assertEqual(plan.steps[0].outcome_notes, ["Timber gathered"])


if __name__ == "__main__":
    unittest.main()
