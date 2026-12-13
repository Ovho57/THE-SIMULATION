import unittest

from ai.planning import PlanningSystem
from ai.planning_models import (
    GoalStatus, LongTermGoal, Plan, PlanRevision, PlanStep, StepStatus, SubGoal
)


class TestPlanningSystem(unittest.TestCase):
    def setUp(self):
        self.system = PlanningSystem()
        self.system.add_goal(LongTermGoal(
            "farm", "Establish a farm", "A productive operating farm",
            priority=0.8, created_at=0, deadline=20
        ))
        self.system.add_plan(Plan("farm-plan", "farm", [
            PlanStep("learn", "Learn farming", "study", "Knowledge gained",
                     "World confirms learning"),
            PlanStep("land", "Secure land", "acquire_land", "Land secured",
                     "World confirms land", dependencies=("learn",)),
        ]))

    def test_plan_initially_exposes_only_prerequisite_free_step(self):
        plan = self.system.plans["farm-plan"]
        self.assertEqual([s.step_id for s in plan.ready_steps()], ["learn"])
        self.assertEqual(plan.steps[0].status, StepStatus.READY)
        self.assertEqual(plan.steps[1].status, StepStatus.BLOCKED)

    def test_only_world_confirmed_outcome_advances_progress(self):
        plan = self.system.plans["farm-plan"]
        self.assertEqual(plan.progress, 0.0)
        self.system.start_step("farm-plan", "learn", 1)
        self.assertEqual(plan.progress, 0.0)
        progress = self.system.record_step_outcome(
            "farm-plan", "learn", True, "Learning activity completed", 2
        )
        self.assertEqual(progress, 0.5)
        self.assertEqual(plan.steps[1].status, StepStatus.READY)

    def test_failed_step_requests_review_and_can_be_retried(self):
        self.system.start_step("farm-plan", "learn", 1)
        self.system.record_step_outcome(
            "farm-plan", "learn", False, "Learning opportunity unavailable", 2
        )
        assessment = self.system.assess_plan("farm-plan", 2)
        self.assertEqual(assessment.failed_step_ids, ("learn",))
        self.assertTrue(assessment.recommended_review)
        self.system.retry_failed_step("farm-plan", "learn")
        self.assertEqual(self.system.plans["farm-plan"].steps[0].status,
                         StepStatus.READY)

    def test_cannot_start_blocked_step(self):
        with self.assertRaises(ValueError):
            self.system.start_step("farm-plan", "land", 1)

    def test_cannot_record_outcome_before_execution(self):
        with self.assertRaises(ValueError):
            self.system.record_step_outcome(
                "farm-plan", "learn", True, "Not actually attempted", 1
            )

    def test_completed_plan_completes_goal(self):
        self.system.start_step("farm-plan", "learn", 1)
        self.system.record_step_outcome("farm-plan", "learn", True, "Done", 2)
        self.system.start_step("farm-plan", "land", 3)
        self.system.record_step_outcome("farm-plan", "land", True, "Done", 4)
        goal = self.system.goals["farm"]
        self.assertEqual(goal.progress, 1.0)
        self.assertEqual(goal.status, GoalStatus.COMPLETED)

    def test_deadline_assessment(self):
        assessment = self.system.assess_plan("farm-plan", 21)
        self.assertTrue(assessment.overdue)
        self.assertTrue(assessment.recommended_review)

    def test_resource_requirements_block_unaffordable_steps(self):
        plan = Plan("resource-plan", "farm", [
            PlanStep("buy-seeds", "Buy seeds", "buy_seeds", "Seeds acquired",
                     "World confirms purchase",
                     resource_requirements={"coins": 5, "food": 1})
        ])
        self.system.add_plan(plan)
        self.assertFalse(self.system.can_start_step("resource-plan", "buy-seeds"))
        self.assertFalse(self.system.can_start_step(
            "resource-plan", "buy-seeds", {"coins": 4, "food": 1}
        ))
        self.assertTrue(self.system.can_start_step(
            "resource-plan", "buy-seeds", {"coins": 5, "food": 1}
        ))
        with self.assertRaises(ValueError):
            self.system.start_step("resource-plan", "buy-seeds", 1,
                                   {"coins": 4, "food": 1})
        self.system.start_step("resource-plan", "buy-seeds", 1,
                               {"coins": 5, "food": 1})

    def test_active_goals_are_ranked_by_priority(self):
        self.system.add_goal(LongTermGoal(
            "health", "Stay healthy", "Maintain good health", priority=0.9
        ))
        self.assertEqual(self.system.ranked_active_goals()[0].goal_id, "health")

    def test_replanning_preserves_completed_work_and_replaces_remaining_steps(self):
        self.system.start_step("farm-plan", "learn", 1)
        self.system.record_step_outcome("farm-plan", "learn", True, "Learned", 2)
        revision = self.system.replan("farm-plan", [
            PlanStep("rent-land", "Rent suitable land", "rent_land",
                     "Land rented", "World confirms rental",
                     dependencies=("learn",))
        ], "Original land purchase became impossible", 3)
        plan = self.system.plans["farm-plan"]
        self.assertEqual(plan.steps[0].status, StepStatus.COMPLETED)
        self.assertEqual([s.step_id for s in plan.steps], ["learn", "rent-land"])
        self.assertEqual(plan.steps[1].status, StepStatus.READY)
        self.assertEqual(revision.reason, "Original land purchase became impossible")

    def test_replanning_refuses_to_discard_in_progress_action(self):
        self.system.start_step("farm-plan", "learn", 1)
        with self.assertRaises(ValueError):
            self.system.replan("farm-plan", [], "Change strategy", 2)

    def test_goal_conflicts_detect_shared_resource_demands(self):
        self.system.plans["farm-plan"].steps[0].resource_requirements["coins"] = 4
        self.system.add_goal(LongTermGoal("house", "Build a house", "House built"))
        self.system.add_plan(Plan("house-plan", "house", [
            PlanStep("bricks", "Acquire bricks", "buy_bricks", "Bricks",
                     "World confirms", resource_requirements={"coins": 10})
        ]))
        self.assertEqual(self.system.goal_conflicts(), (("farm", "house"),))

    def test_subgoal_completion_rolls_up_to_parent_goal(self):
        self.system.add_goal(LongTermGoal(
            "home", "Establish a home", "A secure home"
        ))
        self.system.add_subgoal(SubGoal(
            "food", "home", "Secure food production", "Reliable food supply"
        ))
        self.system.add_plan(Plan("food-plan", "food", [
            PlanStep("plant", "Plant crops", "plant_crops", "Crops planted",
                     "World confirms planting")
        ]))
        self.system.start_step("food-plan", "plant", 1)
        self.system.record_step_outcome(
            "food-plan", "plant", True, "Crops planted", 2
        )
        self.assertEqual(self.system.goals["home"].progress, 1.0)
        self.assertEqual(self.system.goals["home"].status, GoalStatus.COMPLETED)

    def test_subgoal_must_have_existing_parent(self):
        with self.assertRaises(ValueError):
            self.system.add_subgoal(
                SubGoal("seed", "missing", "Get seeds", "Seeds secured")
            )

    def test_plan_revision_is_recorded(self):
        revision = PlanRevision(5, "A new opportunity appeared", ("land",))
        self.system.revise_plan("farm-plan", revision)
        self.assertEqual(self.system.plans["farm-plan"].revisions, [revision])


    def test_multiple_plans_for_one_goal_are_aggregated(self):
        self.system.add_plan(Plan("equipment-plan", "farm", [
            PlanStep("tools", "Acquire tools", "buy_tools", "Tools acquired",
                     "World confirms tools")
        ]))
        self.system.start_step("farm-plan", "learn", 1)
        self.system.record_step_outcome("farm-plan", "learn", True, "Learned", 2)
        self.system.start_step("farm-plan", "land", 3)
        self.system.record_step_outcome("farm-plan", "land", True, "Land secured", 4)
        goal = self.system.goals["farm"]
        self.assertEqual(goal.progress, 0.5)
        self.assertEqual(goal.status, GoalStatus.ACTIVE)
        self.system.start_step("equipment-plan", "tools", 5)
        self.system.record_step_outcome(
            "equipment-plan", "tools", True, "Tools acquired", 6
        )
        self.assertEqual(goal.progress, 1.0)
        self.assertEqual(goal.status, GoalStatus.COMPLETED)

    def test_replanning_reopens_a_previously_completed_goal(self):
        self.system.start_step("farm-plan", "learn", 1)
        self.system.record_step_outcome("farm-plan", "learn", True, "Learned", 2)
        self.system.start_step("farm-plan", "land", 3)
        self.system.record_step_outcome("farm-plan", "land", True, "Land secured", 4)
        self.assertEqual(self.system.goals["farm"].status, GoalStatus.COMPLETED)
        self.system.replan("farm-plan", [
            PlanStep("maintain", "Maintain the farm", "maintain_farm",
                     "Farm maintained", "World confirms maintenance")
        ], "A new maintenance task is required", 5)
        self.assertEqual(self.system.goals["farm"].status, GoalStatus.ACTIVE)
        self.assertLess(self.system.goals["farm"].progress, 1.0)


if __name__ == "__main__":
    unittest.main()
