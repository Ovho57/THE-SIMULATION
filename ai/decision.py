"""Explainable action scoring; all candidate actions must be world-available."""
from ai.models import ActionOption, Decision, Goal, NeedState, Personality, EmotionState, MemoryEntry


def score_action(action: ActionOption, needs: NeedState, personality: Personality,
                 goals: tuple[Goal,...], emotions: EmotionState|None=None,
                 memories: tuple[MemoryEntry,...]=()) -> tuple[float,tuple[str,...]]:
    score=0.0
    reasons=[]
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
    risk_penalty=action.risk*(personality.caution*12.0+((emotions.fear if emotions else 0)*8.0))
    score-=risk_penalty
    if risk_penalty: reasons.append("risk and fear considered")
    energy_penalty=action.energy_cost*(needs.urgency(next(iter(action.need_relief), list(needs.values)[0]))*.04+5)
    score-=energy_penalty
    if action.energy_cost: reasons.append("energy cost considered")
    for memory in memories:
        if set(action.memory_tags).intersection(memory.tags):
            influence=memory.emotional_weight*3.0
            score+=influence
            reasons.append("relevant past experience influenced this choice")
            break
    if emotions:
        score+=emotions.confidence*2.0
        score-=emotions.stress*3.0
        score-=emotions.sadness*1.5
    return score,tuple(reasons)


def choose_action(actions: list[ActionOption], needs: NeedState, personality: Personality,
                  goals: tuple[Goal,...]=(), emotions: EmotionState|None=None,
                  memories: tuple[MemoryEntry,...]=()) -> Decision:
    if not actions: raise ValueError("At least one available action is required.")
    ranked=[]
    for index,action in enumerate(actions):
        result=score_action(action,needs,personality,goals,emotions,memories)
        ranked.append((result[0],index,action,result[1]))
    ranked.sort(key=lambda item:(item[0],-item[1]),reverse=True)
    best=ranked[0]
    alternatives=tuple((a.name,round(score,3)) for score,_,a,_ in ranked[1:])
    return Decision(best[2],best[0],best[3],alternatives)
