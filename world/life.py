"""Citizen daily decisions driven by world conditions and personal needs."""
from __future__ import annotations
from ai.development import DevelopmentExperience
from ai.models import ActionOption, NeedType
from world.models import Resource


def run_citizen_life_cycle(world, world_hour: int) -> list[WorldEvent]:
    """Let each citizen choose and experience one action in the current world state."""
    from world.engine import WorldEvent
    events = []
    for citizen in sorted(world.citizens.values(), key=lambda item: item.citizen_id):
        agent = citizen.agent
        settlement = world.settlements[citizen.settlement_id]
        actions = [
            ActionOption("Rest", need_relief={NeedType.REST: 12},
                         energy_cost=0.0, memory_tags=("rest",)),
            ActionOption("Work", need_relief={NeedType.PURPOSE: 7},
                         energy_cost=0.08, memory_tags=("work",),
                         skill_requirements={citizen.occupation: 0.25}),
        ]
        if settlement.stock(Resource.GRAIN) >= 0.2:
            actions.append(ActionOption(
                "Eat", need_relief={NeedType.FOOD: 14},
                memory_tags=("food", "meal"),
            ))
        companions = [
            other for other in world.citizens.values()
            if other.citizen_id != citizen.citizen_id
            and other.x == citizen.x and other.y == citizen.y
        ]
        if companions:
            actions.append(ActionOption(
                "Socialise", need_relief={NeedType.SOCIAL: 10},
                social=True, memory_tags=("social", "interaction"),
            ))

        decision = agent.decide(actions)
        action = decision.action
        emotional_weight = 0.0
        outcome = ""
        if action.name == "Rest":
            before = agent.needs.satisfaction(NeedType.REST)
            agent.needs.change(NeedType.REST, 12)
            gain = agent.needs.satisfaction(NeedType.REST) - before
            emotional_weight = min(0.8, gain / 15.0)
            outcome = f"rest restored {gain:.1f} rest"
        elif action.name == "Eat":
            settlement.change_stock(Resource.GRAIN, -0.2)
            before = agent.needs.satisfaction(NeedType.FOOD)
            agent.needs.change(NeedType.FOOD, 14)
            gain = agent.needs.satisfaction(NeedType.FOOD) - before
            emotional_weight = min(0.8, gain / 17.5)
            outcome = f"meal restored {gain:.1f} food; settlement grain decreased by 0.2"
        elif action.name == "Work":
            before = agent.needs.satisfaction(NeedType.PURPOSE)
            agent.needs.change(NeedType.PURPOSE, 7)
            agent.needs.change(NeedType.REST, -4)
            gain = agent.needs.satisfaction(NeedType.PURPOSE) - before
            skill_before = agent.development.skills.get(citizen.occupation, 0.0)
            experience_outcome = max(0.0, min(1.0, 0.55 + skill_before * 0.35))
            agent.development.learn(DevelopmentExperience(
                domain=citizen.occupation, outcome=experience_outcome,
                intensity=0.65, source_type="self",
                description=f"Practised {citizen.occupation} work.",
                world_time=world_hour,
            ))
            emotional_weight = max(-0.2, min(0.65, gain / 20.0 - 0.12))
            outcome = (f"worked as a {citizen.occupation}; purpose changed by {gain:.1f}; "
                       f"skill is now {agent.development.skills[citizen.occupation]:.3f}")
        elif action.name == "Socialise":
            companion = companions[0]
            quality = 0.35
            agent.interact_with(companion.agent, quality, "daily life", world_hour)
            before = agent.needs.satisfaction(NeedType.SOCIAL)
            agent.needs.change(NeedType.SOCIAL, 10)
            gain = agent.needs.satisfaction(NeedType.SOCIAL) - before
            emotional_weight = min(0.65, gain / 20.0 + quality * 0.2)
            outcome = f"spent time with {companion.agent.name}; social need changed by {gain:.1f}"
        else:
            raise RuntimeError(f"Unhandled citizen action: {action.name}")

        agent.record_outcome(
            action.name, outcome, world_hour, emotional_weight,
            tags=("world_action", action.name.lower()),
        )
        events.append(WorldEvent(
            world_hour, "citizen_action",
            f"{agent.name} chose to {action.name.lower()}: {outcome}.",
            citizen.settlement_id,
        ))
    return events
