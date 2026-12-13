"""JSON persistence for an individual citizen's planning state.

The caller owns the save path and decides when saves occur. This module does
not persist world resources or execute any world actions.
"""
import json
from pathlib import Path

from ai.planning import PlanningSystem
from ai.planning_models import (
    GoalStatus, LongTermGoal, Plan, PlanRevision, PlanStep, StepStatus, SubGoal,
)


def planning_to_dict(system: PlanningSystem) -> dict:
    """Convert planning state into a JSON-compatible structure."""
    return {
        "version": 1,
        "goals": [
            {
                "goal_id": g.goal_id, "description": g.description,
                "desired_outcome": g.desired_outcome, "priority": g.priority,
                "created_at": g.created_at, "deadline": g.deadline,
                "status": g.status.value, "parent_goal_id": g.parent_goal_id,
                "progress": g.progress,
            } for g in system.goals.values()
        ],
        "subgoals": [
            {
                "goal_id": g.goal_id, "parent_goal_id": g.parent_goal_id,
                "description": g.description, "desired_outcome": g.desired_outcome,
                "priority": g.priority, "status": g.status.value,
                "progress": g.progress,
            } for g in system.subgoals.values()
        ],
        "plans": [
            {
                "plan_id": p.plan_id, "goal_id": p.goal_id,
                "created_at": p.created_at, "updated_at": p.updated_at,
                "steps": [
                    {
                        "step_id": s.step_id, "description": s.description,
                        "action_name": s.action_name,
                        "expected_outcome": s.expected_outcome,
                        "completion_condition": s.completion_condition,
                        "dependencies": list(s.dependencies),
                        "status": s.status.value, "attempts": s.attempts,
                        "outcome_notes": list(s.outcome_notes),
                        "resource_requirements": dict(s.resource_requirements),
                    } for s in p.steps
                ],
                "revisions": [
                    {
                        "world_time": rev.world_time, "reason": rev.reason,
                        "changed_step_ids": list(rev.changed_step_ids),
                    } for rev in p.revisions
                ],
            } for p in system.plans.values()
        ],
    }


def planning_from_dict(data: dict) -> PlanningSystem:
    """Restore and validate planning state from a decoded JSON object."""
    if data.get("version") != 1:
        raise ValueError("Unsupported planning save version.")
    system = PlanningSystem()
    for raw in data.get("goals", []):
        system.add_goal(LongTermGoal(
            goal_id=raw["goal_id"], description=raw["description"],
            desired_outcome=raw["desired_outcome"], priority=raw["priority"],
            created_at=raw["created_at"], deadline=raw["deadline"],
            status=GoalStatus(raw["status"]),
            parent_goal_id=raw["parent_goal_id"], progress=raw["progress"],
        ))
    for raw in data.get("subgoals", []):
        system.add_subgoal(SubGoal(
            goal_id=raw["goal_id"], parent_goal_id=raw["parent_goal_id"],
            description=raw["description"], desired_outcome=raw["desired_outcome"],
            priority=raw["priority"], status=GoalStatus(raw["status"]),
            progress=raw["progress"],
        ))
    for raw in data.get("plans", []):
        steps = [
            PlanStep(
                step_id=s["step_id"], description=s["description"],
                action_name=s["action_name"],
                expected_outcome=s["expected_outcome"],
                completion_condition=s["completion_condition"],
                dependencies=tuple(s["dependencies"]),
                status=StepStatus(s["status"]), attempts=s["attempts"],
                outcome_notes=list(s["outcome_notes"]),
                resource_requirements=dict(s["resource_requirements"]),
            ) for s in raw["steps"]
        ]
        revisions = [
            PlanRevision(
                world_time=rev["world_time"], reason=rev["reason"],
                changed_step_ids=tuple(rev["changed_step_ids"]),
            ) for rev in raw["revisions"]
        ]
        system.add_plan(Plan(
            plan_id=raw["plan_id"], goal_id=raw["goal_id"],
            steps=steps, revisions=revisions,
            created_at=raw["created_at"], updated_at=raw["updated_at"],
        ))
    return system


def save_planning(system: PlanningSystem, path: str | Path) -> None:
    """Write planning state as readable UTF-8 JSON."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(planning_to_dict(system), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_planning(path: str | Path) -> PlanningSystem:
    """Load planning state and validate all reconstructed models."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return planning_from_dict(data)
