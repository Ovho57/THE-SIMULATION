"""Explainable action scoring; all candidate actions must be world-available."""
from ai.models import ActionOption, Decision, Goal, NeedState, Personality, EmotionState, MemoryEntry
from ai.neural import NeuralActionModel, action_features
from ai.identity import IdentityProfile


def score_action(action: ActionOption, needs: NeedState, personality: Personality,
                 goals: tuple[Goal,...], emotions: EmotionState|None=None,
                 memories: tuple[MemoryEntry,...]=(),
                 action_experience: dict[str,float]|None=None,
                 skills: dict[str,float]|None=None,
                 planned_action_names: tuple[str,...]=(),
                 identity: IdentityProfile|None=None) -> tuple[float,tuple[str,...]]:
    score=0.0
    reasons=[]
    if identity is not None:
        for tag in action.identity_tags:
            preference = identity.preference(tag)
            value_alignment = identity.value(tag) - 0.5
            contribution = preference * 8.0 + value_alignment * 4.0
            score += contribution
            if abs(contribution) >= 0.5:
                reasons.append(f"personal history and values influenced {tag}")
        # Retrieve specific episodes as well as the slowly accumulated
        # preference summary. A citizen's history therefore remains relevant
        # even when several different experiences share the same topic.
        history_tags = set(action.identity_tags) | set(action.memory_tags)
        history_signal = identity.history_influence(history_tags)
        if abs(history_signal) >= 0.05:
            history_contribution = history_signal * 4.5
            score += history_contribution
            reasons.append(
                "autobiographical episodes supported this choice"
                if history_contribution > 0
                else "autobiographical episodes cautioned against this choice"
            )
    if action.name in planned_action_names:
        score += 10.0
        reasons.append("advances an active long-term plan")
    for need,relief in action.need_relief.items():
        contribution=needs.urgency(need)*(relief/100.0)
        score+=contribution
        if contribution>0: reasons.append(f"addresses {need.value} need")
    tags=set(action.goal_tags)
    for goal in goals:
        if tags.intersection(goal.tags):
            score+=20.0*goal.priority
            reasons.append(f"supports goal: {goal.description}")
    for trait,affinity in action.personality_affinity.items():
        contribution=10.0*getattr(personality,trait)*affinity
        score+=contribution
        if contribution>1: reasons.append(f"fits {trait} tendency")
    if action.social:
        contribution=personality.sociability*4.0
        score+=contribution
        if contribution>2: reasons.append("social interaction suits this citizen")
    if emotions:
        risk_sensitivity=personality.caution*12.0+emotions.fear*8.0+emotions.stress*4.0
        risk_penalty=action.risk*risk_sensitivity
        score-=risk_penalty
        if risk_penalty: reasons.append("risk considered alongside fear and stress")
        if action.social:
            score+=(emotions.confidence-emotions.sadness)*2.0
            reasons.append("current emotional state considered for social action")
    else:
        score-=action.risk*personality.caution*12.0
    if action.need_relief:
        most_urgent=max(action.need_relief,key=needs.urgency)
        energy_penalty=action.energy_cost*(needs.urgency(most_urgent)*.04+5)
    else:
        energy_penalty=action.energy_cost*5.0
    score-=energy_penalty
    if action.energy_cost: reasons.append("energy cost considered")
    # Use several relevant episodes instead of letting the first recalled
    # memory dominate. Recent experiences matter more, while repeated evidence
    # can strengthen a lesson. The bounded contribution prevents memory from
    # overwhelming urgent needs or world constraints.
    relevant_memories = [
        memory for memory in memories
        if set(action.memory_tags).intersection(memory.tags)
    ]
    if relevant_memories:
        latest_time = max(memory.world_time for memory in relevant_memories)
        memory_evidence = 0.0
        for memory in relevant_memories:
            age = max(0, latest_time - memory.world_time)
            recency = 1.0 / (1.0 + age / 168.0)  # world time is measured in hours
            overlap = len(set(action.memory_tags).intersection(memory.tags))
            relevance = min(1.0, overlap / max(1, len(action.memory_tags)))
            memory_evidence += memory.emotional_weight * 3.0 * recency * relevance
        contribution = max(-9.0, min(9.0, memory_evidence))
        score += contribution
        if contribution > 0.25:
            reasons.append("past experience: several relevant positive episodes support this action")
        elif contribution < -0.25:
            reasons.append("past experience: negative episodes make this action less attractive")
        else:
            reasons.append("past experience: relevant episodes were considered")
    if action.skill_requirements:
        learned_skills = skills or {}
        for domain, required_level in action.skill_requirements.items():
            proficiency = learned_skills.get(domain, 0.0)
            contribution = (proficiency - required_level) * 12.0
            score += contribution
            if proficiency >= required_level:
                reasons.append(f"experience in {domain} supports this action")
            else:
                reasons.append(f"limited experience in {domain} makes this action harder")
    if action_experience and action.name in action_experience:
        learned_value=action_experience[action.name]
        score+=learned_value*8.0
        reasons.append("learned outcomes of this action influenced this choice")
    return score,tuple(reasons)


def choose_action(actions: list[ActionOption], needs: NeedState, personality: Personality,
                  goals: tuple[Goal,...]=(), emotions: EmotionState|None=None,
                  memories: tuple[MemoryEntry,...]=(),
                  action_experience: dict[str,float]|None=None,
                  skills: dict[str,float]|None=None,
                  planned_action_names: tuple[str,...]=(),
                  neural_model: NeuralActionModel|None=None,
                  identity: IdentityProfile|None=None,
                  forecasts: dict[str, dict[str, float]]|None=None,
                  future_scores: dict[str, float]|None=None) -> Decision:
    if not actions: raise ValueError("At least one available action is required.")
    ranked=[]
    for index,action in enumerate(actions):
        score,reasons=score_action(action,needs,personality,goals,emotions,memories,
                                   action_experience,skills,planned_action_names,identity)
        if neural_model is not None:
            previous = (action_experience or {}).get(action.name, 0.0)
            features = action_features(action, needs, personality, skills, previous)
            learned_quality = neural_model.predict(features)
            if neural_model.training_examples:
                # Synthetic pretraining is a useful prior, but each citizen's
                # own evidence should gradually become more influential.
                personal_examples = getattr(neural_model, "online_training_examples", 0)
                if getattr(neural_model, "pretraining_info", None):
                    confidence = 0.25 + 0.75 * min(1.0, personal_examples / 20.0)
                else:
                    confidence = min(1.0, personal_examples / 12.0)
                neural_adjustment = (learned_quality - 0.5) * 12.0 * confidence
                score += neural_adjustment
                reasons = reasons + (
                    f"neural outcome estimate {learned_quality:.2f} "
                    f"(citizen learning confidence {confidence:.2f})",
                )
        if forecasts and action.name in forecasts:
            forecast = forecasts[action.name]
            score += forecast["expected_utility"] * 8.0
            reasons = reasons + (
                f"forecasted outcome {forecast['predicted_outcome']:.2f}; expected benefit {forecast['expected_benefit']:.2f}; risk cost {forecast['risk_cost']:.2f}",
            )
        if future_scores and action.name in future_scores:
            future_score = future_scores[action.name]
            score += future_score * 2.0
            reasons = reasons + (
                f"three-step plan value {future_score:.2f} considered",
            )
        ranked.append((score,index,action,reasons))
    ranked.sort(key=lambda item:(item[0],-item[1]),reverse=True)
    best=ranked[0]
    alternatives=tuple((a.name,round(score,3)) for score,_,a,_ in ranked[1:])
    return Decision(best[2],best[0],best[3],alternatives)


def reliable_action_estimates(experience: dict[str, tuple[int, float]] | None,
                             prior_strength: float = 3.0) -> dict[str, float]:
    """Shrink sparse action-outcome averages toward neutral until evidence accumulates.

    A single unusually good or bad outcome should not dominate future choices.
    The prior is neutral (0.0); confidence grows smoothly with the number of
    independently observed outcomes for each action.
    """
    if prior_strength <= 0:
        raise ValueError("prior_strength must be positive")
    estimates = {}
    for name, (count, average) in (experience or {}).items():
        if count < 0 or not -1.0 <= average <= 1.0:
            raise ValueError("Action experience requires non-negative counts and averages in [-1, 1]")
        if count:
            confidence = count / (count + prior_strength)
            estimates[name] = average * confidence
    return estimates
