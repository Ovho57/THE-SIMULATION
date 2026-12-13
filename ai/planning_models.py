"""Validated data models for citizens' long-term planning.

These models describe intentions and plans only. The world engine remains
responsible for validating and executing actions and reporting outcomes.
"""
from dataclasses import dataclass, field
from enum import Enum
from math import isfinite


class GoalStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class StepStatus(str, Enum):
    BLOCKED = "blocked"
    READY = "ready"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class LongTermGoal:
    """A citizen's desired outcome over an extended period."""
    goal_id: str
    description: str
    desired_outcome: str
    priority: float = 0.5
    created_at: int = 0
    deadline: int | None = None
    status: GoalStatus = GoalStatus.ACTIVE
    parent_goal_id: str | None = None
    progress: float = 0.0

    def __post_init__(self):
        if not self.goal_id.strip():
            raise ValueError("Goal ID cannot be empty.")
        if not self.description.strip():
            raise ValueError("Goal description cannot be empty.")
        if not self.desired_outcome.strip():
            raise ValueError("Desired outcome cannot be empty.")
        if not 0.0 <= self.priority <= 1.0:
            raise ValueError("Goal priority must be between 0 and 1.")
        if self.created_at < 0:
            raise ValueError("Goal creation time cannot be negative.")
        if self.deadline is not None and self.deadline < self.created_at:
            raise ValueError("Goal deadline cannot precede its creation time.")
        if not 0.0 <= self.progress <= 1.0:
            raise ValueError("Goal progress must be between 0 and 1.")
        if self.parent_goal_id == self.goal_id:
            raise ValueError("A goal cannot be its own parent.")


@dataclass
class SubGoal:
    """A smaller objective belonging to a long-term goal."""
    goal_id: str
    parent_goal_id: str
    description: str
    desired_outcome: str
    priority: float = 0.5
    status: GoalStatus = GoalStatus.ACTIVE
    progress: float = 0.0

    def __post_init__(self):
        if not self.goal_id.strip() or not self.parent_goal_id.strip():
            raise ValueError("Subgoal and parent goal IDs cannot be empty.")
        if self.goal_id == self.parent_goal_id:
            raise ValueError("A subgoal cannot be its own parent.")
        if not self.description.strip() or not self.desired_outcome.strip():
            raise ValueError("Subgoal description and desired outcome cannot be empty.")
        if not 0.0 <= self.priority <= 1.0:
            raise ValueError("Subgoal priority must be between 0 and 1.")
        if not 0.0 <= self.progress <= 1.0:
            raise ValueError("Subgoal progress must be between 0 and 1.")


@dataclass
class PlanStep:
    """One proposed task; completion requires world-reported confirmation."""
    step_id: str
    description: str
    action_name: str
    expected_outcome: str
    completion_condition: str
    dependencies: tuple[str, ...] = ()
    status: StepStatus = StepStatus.BLOCKED
    attempts: int = 0
    outcome_notes: list[str] = field(default_factory=list)
    resource_requirements: dict[str, float] = field(default_factory=dict)

    def __post_init__(self):
        if not self.step_id.strip():
            raise ValueError("Step ID cannot be empty.")
        for field_name in ("description", "action_name", "expected_outcome",
                           "completion_condition"):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name.replace('_', ' ').capitalize()} cannot be empty.")
        if self.step_id in self.dependencies:
            raise ValueError("A step cannot depend on itself.")
        if len(set(self.dependencies)) != len(self.dependencies):
            raise ValueError("Step dependencies cannot contain duplicates.")
        if self.attempts < 0:
            raise ValueError("Attempt count cannot be negative.")
        for resource, amount in self.resource_requirements.items():
            if not resource.strip() or not isfinite(amount) or amount < 0:
                raise ValueError("Resource requirements need non-empty names and finite, non-negative amounts.")


@dataclass
class PlanRevision:
    """Auditable record of why a citizen's strategy changed."""
    world_time: int
    reason: str
    changed_step_ids: tuple[str, ...] = ()

    def __post_init__(self):
        if self.world_time < 0:
            raise ValueError("Revision time cannot be negative.")
        if not self.reason.strip():
            raise ValueError("Revision reason cannot be empty.")


@dataclass
class Plan:
    """A strategy made of dependent steps for one goal or subgoal."""
    plan_id: str
    goal_id: str
    steps: list[PlanStep] = field(default_factory=list)
    revisions: list[PlanRevision] = field(default_factory=list)
    created_at: int = 0
    updated_at: int = 0

    def __post_init__(self):
        if not self.plan_id.strip() or not self.goal_id.strip():
            raise ValueError("Plan ID and goal ID cannot be empty.")
        if self.created_at < 0 or self.updated_at < self.created_at:
            raise ValueError("Plan times are invalid.")
        self.validate_dependencies()

    def validate_dependencies(self):
        """Ensure dependencies exist and the step graph contains no cycles."""
        by_id = {step.step_id: step for step in self.steps}
        if len(by_id) != len(self.steps):
            raise ValueError("Plan step IDs must be unique.")
        for step in self.steps:
            missing = set(step.dependencies) - set(by_id)
            if missing:
                raise ValueError(f"Unknown dependencies for {step.step_id}: {sorted(missing)}")

        visiting = set()
        visited = set()

        def visit(step_id):
            if step_id in visiting:
                raise ValueError("Plan dependencies cannot contain cycles.")
            if step_id in visited:
                return
            visiting.add(step_id)
            for dependency in by_id[step_id].dependencies:
                visit(dependency)
            visiting.remove(step_id)
            visited.add(step_id)

        for step_id in by_id:
            visit(step_id)

    @property
    def progress(self) -> float:
        """Fraction of steps confirmed complete; empty plans have no progress."""
        if not self.steps:
            return 0.0
        return sum(step.status == StepStatus.COMPLETED for step in self.steps) / len(self.steps)

    def ready_steps(self) -> tuple[PlanStep, ...]:
        """Return non-completed steps whose prerequisites are all complete."""
        by_id = {step.step_id: step for step in self.steps}
        return tuple(
            step for step in self.steps
            if step.status in (StepStatus.BLOCKED, StepStatus.READY)
            and all(by_id[dep].status == StepStatus.COMPLETED
                    for dep in step.dependencies)
        )


@dataclass(frozen=True)
class PlanningAssessment:
    """A snapshot used to decide whether a plan needs attention."""
    progress: float
    blocked_step_ids: tuple[str, ...] = ()
    failed_step_ids: tuple[str, ...] = ()
    overdue: bool = False
    recommended_review: bool = False

    def __post_init__(self):
        if not 0.0 <= self.progress <= 1.0:
            raise ValueError("Assessment progress must be between 0 and 1.")
