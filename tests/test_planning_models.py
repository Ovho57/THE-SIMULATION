import unittest

from ai.planning_models import (
    GoalStatus,
    LongTermGoal,
    Plan,
    PlanRevision,
    PlanningAssessment,
    PlanStep,
    StepStatus,
    SubGoal,
)


class TestPlanningModels(unittest.TestCase):
    def make_step(self, step_id, dependencies=(), status=StepStatus.BLOCKED):
        return PlanStep(
            step_id=step_id,
            description=f"Do {step_id}",
            action_name=f"action_{step_id}",
            expected_outcome=f"{step_id} outcome",
            completion_condition=f"{step_id} confirmed",
            dependencies=dependencies,
            status=status,
        )

    def test_long_term_goal_validation_and_fields(self):
        goal = LongTermGoal("g1", "Build a farm", "A working farm",
                            priority=0.8, created_at=2, deadline=20)
        self.assertEqual(goal.status, GoalStatus.ACTIVE)
        self.assertEqual(goal.progress, 0.0)
        with self.assertRaises(ValueError):
            LongTermGoal("", "Goal", "Outcome")
        with self.assertRaises(ValueError):
            LongTermGoal("g2", "Goal", "Outcome", deadline=1, created_at=2)

    def test_subgoal_requires_parent(self):
        subgoal = SubGoal("s1", "g1", "Find land", "Suitable land secured")
        self.assertEqual(subgoal.parent_goal_id, "g1")
        with self.assertRaises(ValueError):
            SubGoal("g1", "g1", "Invalid", "Invalid")

    def test_plan_progress_uses_confirmed_completion(self):
        plan = Plan("p1", "g1", [
            self.make_step("a", status=StepStatus.COMPLETED),
            self.make_step("b"),
        ])
        self.assertEqual(plan.progress, 0.5)

    def test_ready_steps_require_completed_dependencies(self):
        plan = Plan("p1", "g1", [
            self.make_step("a"),
            self.make_step("b", dependencies=("a",)),
            self.make_step("c"),
        ])
        self.assertEqual([s.step_id for s in plan.ready_steps()], ["a", "c"])
        plan.steps[0].status = StepStatus.COMPLETED
        self.assertEqual([s.step_id for s in plan.ready_steps()], ["b", "c"])

    def test_unknown_dependency_is_rejected(self):
        with self.assertRaises(ValueError):
            Plan("p1", "g1", [self.make_step("a", dependencies=("missing",))])

    def test_duplicate_step_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            Plan("p1", "g1", [self.make_step("a"), self.make_step("a")])

    def test_circular_dependencies_are_rejected(self):
        with self.assertRaises(ValueError):
            Plan("p1", "g1", [
                self.make_step("a", dependencies=("b",)),
                self.make_step("b", dependencies=("a",)),
            ])

    def test_resource_requirements_must_be_valid(self):
        with self.assertRaises(ValueError):
            PlanStep("buy", "Buy", "buy", "Bought", "Confirmed",
                     resource_requirements={"coins": -1})
        with self.assertRaises(ValueError):
            PlanStep("buy", "Buy", "buy", "Bought", "Confirmed",
                     resource_requirements={"": 1})

    def test_revision_and_assessment_validation(self):
        revision = PlanRevision(4, "A resource became unavailable", ("step-2",))
        self.assertEqual(revision.world_time, 4)
        assessment = PlanningAssessment(
            progress=0.25, failed_step_ids=("step-2",), recommended_review=True
        )
        self.assertTrue(assessment.recommended_review)
        with self.assertRaises(ValueError):
            PlanningAssessment(progress=1.5)


if __name__ == "__main__":
    unittest.main()
