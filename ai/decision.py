"""Deterministic, inspectable action selection for citizen agents."""

from ai.models import ActionOption, Decision, Goal, NeedState, Personality


def score_action(
    action: ActionOption,
    needs: NeedState,
    personality: Personality,
    goals: tuple[Goal, ...],
) -> tuple[float, tuple[str, ...]]:
    """Score an available action using needs, goals and personality.

    The score is deliberately explainable. It is a starting decision model,
    not a claim that human decisions can be reduced to this formula.
    """
    score = 0.0
    reasons: list[str] = []

    for need, relief in action.need_relief.items():
        contribution = needs.urgency(need) * (relief / 100.0)
        score += contribution
        if contribution > 0:
            reasons.append(f"helps with {need.value}")

    action_tags = set(action.goal_tags)
    for goal in goals:
        if action_tags.intersection(goal.tags):
            contribution = 20.0 * goal.priority
            score += contribution
            reasons.append(f"supports goal: {goal.description}")

    for trait_name, affinity in action.personality_affinity.items():
        trait_value = getattr(personality, trait_name)
        contribution = 10.0 * trait_value * affinity
        score += contribution
        if contribution > 1.0:
            reasons.append(f"fits personality trait: {trait_name}")

    risk_penalty = action.risk * personality.caution * 15.0
    energy_penalty = action.energy_cost * needs.urgency_from_energy if False else 0.0
    score -= risk_penalty
    score -= action.energy_cost * 5.0

    if risk_penalty:
        reasons.append("risk considered")
    if action.energy_cost:
        reasons.append("energy cost considered")

    return score, tuple(reasons)


def choose_action(
    actions: list[ActionOption],
    needs: NeedState,
    personality: Personality,
    goals: tuple[Goal, ...] = (),
) -> Decision:
    """Choose the highest-scoring available action deterministically."""
    if not actions:
        raise ValueError("At least one available action is required.")

    ranked = [
        (score_action(action, needs, personality, goals), index, action)
        for index, action in enumerate(actions)
    ]
    (score, reasons), _, action = max(
        ranked,
        key=lambda item: (item[0][0], -item[1]),
    )

    return Decision(action=action, score=score, reasoning=reasons)
