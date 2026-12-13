"""Goal and plan management for individual citizens.

Planning proposes and tracks work. It never executes world actions or assumes
that an intended action succeeded; only explicit world feedback changes outcomes.
"""
from ai.planning_models import (
    GoalStatus, LongTermGoal, Plan, PlanningAssessment, PlanRevision,
    StepStatus, SubGoal,
)


class PlanningSystem:
    """Maintain one citizen's goals, subgoals and plans."""

    def __init__(self):
        self.goals: dict[str, LongTermGoal] = {}
        self.subgoals: dict[str, SubGoal] = {}
        self.plans: dict[str, Plan] = {}

    def add_goal(self, goal: LongTermGoal) -> None:
        if goal.goal_id in self.goals or goal.goal_id in self.subgoals:
            raise ValueError(f"Duplicate goal ID: {goal.goal_id}")
        self.goals[goal.goal_id] = goal

    def add_subgoal(self, subgoal: SubGoal) -> None:
        if subgoal.parent_goal_id not in self.goals:
            raise ValueError("A subgoal must reference an existing long-term goal.")
        if subgoal.goal_id in self.goals or subgoal.goal_id in self.subgoals:
            raise ValueError(f"Duplicate goal ID: {subgoal.goal_id}")
        self.subgoals[subgoal.goal_id] = subgoal

    def add_plan(self, plan: Plan) -> None:
        if plan.plan_id in self.plans:
            raise ValueError(f"Duplicate plan ID: {plan.plan_id}")
        if plan.goal_id not in self.goals and plan.goal_id not in self.subgoals:
            raise ValueError("A plan must reference an existing goal or subgoal.")
        plan.validate_dependencies()
        self.plans[plan.plan_id] = plan
        self.refresh_plan(plan.plan_id)

    def refresh_plan(self, plan_id: str) -> tuple[str, ...]:
        """Update blocked/ready states from prerequisite completion."""
        plan = self._get_plan(plan_id)
        by_id = {step.step_id: step for step in plan.steps}
        ready = []
        for step in plan.steps:
            if step.status in (StepStatus.COMPLETED, StepStatus.IN_PROGRESS,
                               StepStatus.FAILED):
                continue
            prerequisites_met = all(
                by_id[dependency].status == StepStatus.COMPLETED
                for dependency in step.dependencies
            )
            step.status = StepStatus.READY if prerequisites_met else StepStatus.BLOCKED
            if prerequisites_met:
                ready.append(step.step_id)
        return tuple(ready)

    def ready_action_names(self) -> tuple[str, ...]:
        """Return world action names that advance currently ready plan steps."""
        names = []
        for plan_id, plan in self.plans.items():
            goal = self._get_goal(plan.goal_id)
            if goal.status != GoalStatus.ACTIVE:
                continue
            self.refresh_plan(plan_id)
            names.extend(
                step.action_name for step in plan.steps
                if step.status == StepStatus.READY
            )
        return tuple(dict.fromkeys(names))

    def can_start_step(self, plan_id: str, step_id: str,
                       available_resources: dict[str, float] | None = None) -> bool:
        """Check readiness and affordability without reserving or consuming resources."""
        plan = self._get_plan(plan_id)
        step = self._get_step(plan, step_id)
        self.refresh_plan(plan_id)
        if step.status != StepStatus.READY:
            return False
        requirements = step.resource_requirements
        if not requirements:
            return True
        if available_resources is None:
            return False
        return all(available_resources.get(name, 0.0) >= amount
                   for name, amount in requirements.items())

    def start_step(self, plan_id: str, step_id: str, world_time: int,
                   available_resources: dict[str, float] | None = None) -> None:
        """Mark a ready, affordable step in progress; the world handles consumption."""
        if world_time < 0:
            raise ValueError("World time cannot be negative.")
        plan = self._get_plan(plan_id)
        step = self._get_step(plan, step_id)
        if self._get_goal(plan.goal_id).status != GoalStatus.ACTIVE:
            raise ValueError("Only plans for active goals can be started.")
        self.refresh_plan(plan_id)
        if step.status != StepStatus.READY:
            raise ValueError("Only a ready step can be started.")
        if not self.can_start_step(plan_id, step_id, available_resources):
            raise ValueError("Step is not affordable with the resources currently available.")
        step.status = StepStatus.IN_PROGRESS
        plan.updated_at = max(plan.updated_at, world_time)

    def record_step_outcome(self, plan_id: str, step_id: str, success: bool,
                            outcome: str, world_time: int) -> float:
        """Record an actual world result and return updated goal progress."""
        if not isinstance(success, bool):
            raise TypeError("Success must be a boolean world result.")
        if not outcome.strip():
            raise ValueError("Outcome description cannot be empty.")
        if world_time < 0:
            raise ValueError("World time cannot be negative.")
        plan = self._get_plan(plan_id)
        step = self._get_step(plan, step_id)
        if step.status != StepStatus.IN_PROGRESS:
            raise ValueError("An outcome can only be recorded for an in-progress step.")
        step.attempts += 1
        step.outcome_notes.append(outcome)
        step.status = StepStatus.COMPLETED if success else StepStatus.FAILED
        plan.updated_at = max(plan.updated_at, world_time)
        self.refresh_plan(plan_id)
        self._refresh_goal_progress(plan.goal_id)
        parent_id = (self.subgoals[plan.goal_id].parent_goal_id
                     if plan.goal_id in self.subgoals else plan.goal_id)
        self._refresh_parent_goal(parent_id)
        return self._get_goal(plan.goal_id).progress

    def retry_failed_step(self, plan_id: str, step_id: str) -> None:
        """Allow a failed task to be reconsidered after its plan is reviewed."""
        plan = self._get_plan(plan_id)
        step = self._get_step(plan, step_id)
        if step.status != StepStatus.FAILED:
            raise ValueError("Only a failed step can be retried.")
        step.status = StepStatus.READY
        self.refresh_plan(plan_id)

    def revise_plan(self, plan_id: str, revision: PlanRevision) -> None:
        """Record a strategy review; callers must separately update its steps."""
        plan = self._get_plan(plan_id)
        known_ids = {step.step_id for step in plan.steps}
        if set(revision.changed_step_ids) - known_ids:
            raise ValueError("A revision cannot reference unknown plan steps.")
        if plan.revisions and revision.world_time < plan.revisions[-1].world_time:
            raise ValueError("Plan revisions must be chronological.")
        plan.revisions.append(revision)
        plan.updated_at = max(plan.updated_at, revision.world_time)


    def replan(self, plan_id: str, replacement_steps: list,
               reason: str, world_time: int) -> PlanRevision:
        """Replace unfinished work while preserving completed history.

        An in-progress step must first receive a world outcome; the planner
        never silently cancels an action that may already be executing.
        """
        if world_time < 0:
            raise ValueError("World time cannot be negative.")
        if not reason.strip():
            raise ValueError("A replan reason cannot be empty.")
        plan = self._get_plan(plan_id)
        if any(step.status == StepStatus.IN_PROGRESS for step in plan.steps):
            raise ValueError("Resolve in-progress steps before replanning.")
        completed = [step for step in plan.steps
                     if step.status == StepStatus.COMPLETED]
        replacement_ids = {step.step_id for step in replacement_steps}
        completed_ids = {step.step_id for step in completed}
        if replacement_ids.intersection(completed_ids):
            raise ValueError("Replacement steps cannot reuse completed step IDs.")
        candidate_steps = completed + list(replacement_steps)
        candidate = Plan(
            plan.plan_id, plan.goal_id, candidate_steps,
            list(plan.revisions), plan.created_at, max(plan.updated_at, world_time)
        )
        changed = tuple(sorted(
            {step.step_id for step in plan.steps if step.status != StepStatus.COMPLETED}
            | replacement_ids
        ))
        revision = PlanRevision(world_time, reason, changed)
        if plan.revisions and world_time < plan.revisions[-1].world_time:
            raise ValueError("Plan revisions must be chronological.")
        plan.steps = candidate.steps
        plan.revisions.append(revision)
        plan.updated_at = max(plan.updated_at, world_time)
        self.refresh_plan(plan_id)
        self._refresh_goal_progress(plan.goal_id)
        parent_id = (self.subgoals[plan.goal_id].parent_goal_id
                     if plan.goal_id in self.subgoals else plan.goal_id)
        self._refresh_parent_goal(parent_id)
        return revision

    def goal_conflicts(self) -> tuple[tuple[str, str], ...]:
        """Report pairs of active goals competing for identically named resources.

        This is a transparent warning, not a claim that goals are mutually
        exclusive; the world must decide whether their resource demands overlap.
        """
        demands: dict[str, set[str]] = {}
        for plan in self.plans.values():
            goal = self._get_goal(plan.goal_id)
            if goal.status != GoalStatus.ACTIVE:
                continue
            for step in plan.steps:
                if step.status in (StepStatus.COMPLETED, StepStatus.FAILED):
                    continue
                for resource, amount in step.resource_requirements.items():
                    if amount > 0:
                        demands.setdefault(resource, set()).add(plan.goal_id)
        pairs = set()
        for goal_ids in demands.values():
            ordered = sorted(goal_ids)
            for index, first in enumerate(ordered):
                for second in ordered[index + 1:]:
                    pairs.add((first, second))
        return tuple(sorted(pairs))

    def assess_plan(self, plan_id: str, world_time: int) -> PlanningAssessment:
        if world_time < 0:
            raise ValueError("World time cannot be negative.")
        plan = self._get_plan(plan_id)
        goal = self._get_goal(plan.goal_id)
        blocked = tuple(s.step_id for s in plan.steps if s.status == StepStatus.BLOCKED)
        failed = tuple(s.step_id for s in plan.steps if s.status == StepStatus.FAILED)
        overdue = (goal.deadline is not None and world_time > goal.deadline
                   and goal.status != GoalStatus.COMPLETED)
        unfinished = any(s.status != StepStatus.COMPLETED for s in plan.steps)
        in_progress = any(s.status == StepStatus.IN_PROGRESS for s in plan.steps)
        no_work_ready = unfinished and not in_progress and not plan.ready_steps()
        review = bool(failed or overdue or no_work_ready)
        return PlanningAssessment(plan.progress, blocked, failed, overdue, review)

    def ranked_active_goals(self) -> tuple[LongTermGoal, ...]:
        """Rank active goals by stated priority, then earlier deadline, then age."""
        active = [goal for goal in self.goals.values()
                  if goal.status == GoalStatus.ACTIVE]
        return tuple(sorted(
            active,
            key=lambda goal: (
                goal.priority,
                -(goal.deadline if goal.deadline is not None else float("inf")),
                -goal.created_at,
            ),
            reverse=True,
        ))

    def highest_priority_active_goal(self) -> LongTermGoal | None:
        ranked = self.ranked_active_goals()
        return ranked[0] if ranked else None

    def _refresh_goal_progress(self, goal_id: str) -> None:
        """Aggregate every plan attached to one goal or subgoal."""
        goal = self._get_goal(goal_id)
        plans = [plan for plan in self.plans.values()
                 if plan.goal_id == goal_id and plan.steps]
        if not plans:
            return
        goal.progress = sum(plan.progress for plan in plans) / len(plans)
        if all(plan.progress == 1.0 for plan in plans):
            goal.status = GoalStatus.COMPLETED
        elif goal.status == GoalStatus.COMPLETED:
            goal.status = GoalStatus.ACTIVE

    def _refresh_parent_goal(self, parent_goal_id: str) -> None:
        """Aggregate child subgoals and direct plans into their parent goal."""
        parent = self.goals[parent_goal_id]
        children = [goal for goal in self.subgoals.values()
                    if goal.parent_goal_id == parent_goal_id]
        direct_plans = [plan for plan in self.plans.values()
                        if plan.goal_id == parent_goal_id and plan.steps]
        progress_values = [child.progress for child in children]
        progress_values.extend(plan.progress for plan in direct_plans)
        if progress_values:
            parent.progress = sum(progress_values) / len(progress_values)
        all_children_complete = all(
            child.status == GoalStatus.COMPLETED for child in children
        )
        all_direct_plans_complete = all(
            plan.progress == 1.0 for plan in direct_plans
        )
        if (children or direct_plans) and all_children_complete and all_direct_plans_complete:
            parent.status = GoalStatus.COMPLETED
        elif parent.status == GoalStatus.COMPLETED:
            parent.status = GoalStatus.ACTIVE

    def _get_plan(self, plan_id: str) -> Plan:
        if plan_id not in self.plans:
            raise KeyError(f"Unknown plan: {plan_id}")
        return self.plans[plan_id]

    def _get_step(self, plan: Plan, step_id: str):
        for step in plan.steps:
            if step.step_id == step_id:
                return step
        raise KeyError(f"Unknown step: {step_id}")

    def _get_goal(self, goal_id: str):
        if goal_id in self.goals:
            return self.goals[goal_id]
        if goal_id in self.subgoals:
            return self.subgoals[goal_id]
        raise KeyError(f"Unknown goal: {goal_id}")
