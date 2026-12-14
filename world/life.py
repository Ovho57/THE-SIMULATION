"""Citizen decisions and occupation work grounded in settlement conditions."""
from __future__ import annotations

from ai.development import DevelopmentExperience
from ai.models import ActionOption, NeedType
from world.models import Resource, Terrain
from world.survival import is_near_water


def _choose_social_companion(citizen, companions):
    """Prefer the least-maintained relationship, breaking ties by oldest contact."""
    if not companions:
        return None
    def priority(other):
        relation = citizen.agent.social.relationship(other.citizen_id)
        return (
            relation.interactions,
            relation.last_interaction,
            relation.familiarity,
            other.citizen_id,
        )
    return min(companions, key=priority)


def _social_interaction_quality(first, second):
    """Estimate a two-sided encounter from empathy, stress and prior trust."""
    first_relation = first.agent.social.relationship(second.citizen_id)
    second_relation = second.agent.social.relationship(first.citizen_id)
    empathy = (first.agent.personality.empathy + second.agent.personality.empathy) / 2
    stress = (first.agent.emotions.stress + second.agent.emotions.stress) / 2
    trust = (first_relation.trust + second_relation.trust) / 2
    familiarity = (first_relation.familiarity + second_relation.familiarity) / 2
    quality = 0.15 + empathy * 0.35 + trust * 0.2 + familiarity * 0.1 - stress * 0.3
    return max(-1.0, min(1.0, quality))


def _work_context(world, citizen, settlement):
    """Return an occupation task and a context-sensitive success estimate."""
    occupation = citizen.occupation.lower()
    skill = citizen.agent.development.skills.get(occupation, 0.0)
    tile = world.map.tile_at(citizen.x, citizen.y)
    weather = world.weather.lower()
    weather_factor = 0.65 if weather in {"storm", "drought", "snow"} else 1.0

    if occupation in {"forager", "gatherer"}:
        resource = Resource.FOOD if occupation == "forager" else (
            Resource.STONE if occupation == "gatherer"
            and world.map.tile_at(citizen.x, citizen.y).terrain == Terrain.HILLS
            and settlement.stock(Resource.STONE) < 1.0 else Resource.TIMBER
        )
        available = world.map.resource_stock(citizen.x, citizen.y, resource) > 0.05
        capacity = max(0.0, 4.0 - sum(citizen.inventory.values()))
        available = available and capacity > 0.05
        return ("gather wild food" if occupation == "forager" else "collect fallen wood",
                available, max(0.0, min(1.0, 0.4 + skill * 0.5)) * weather_factor)
    if occupation == "farmer":
        season_factor = {"spring": 0.65, "summer": 1.0, "autumn": 1.1, "winter": 0.12}.get(
            world.calendar.season, 0.7
        )
        available = settlement.fields > 0
        return "tend fields", available, max(0.0, min(1.0, 0.35 + skill * 0.45 + season_factor * 0.2)) * weather_factor
    if occupation == "blacksmith":
        available = settlement.stock(Resource.IRON) >= 0.2 and settlement.stock(Resource.TIMBER) >= 0.1
        return "forge goods", available, max(0.0, min(1.0, 0.4 + skill * 0.6))
    if occupation == "weaver":
        available = settlement.stock(Resource.LIVESTOCK) >= 0.5
        return "shear and weave wool", available, max(0.0, min(1.0, 0.35 + skill * 0.6))
    if occupation == "herbalist":
        suitable_ground = any(
            item.terrain in {Terrain.FOREST, Terrain.MARSH, Terrain.HILLS}
            and abs(x - citizen.x) + abs(y - citizen.y) <= 2
            for (x, y), item in world.map.tiles.items()
        )
        available = suitable_ground or settlement.stock(Resource.HERBS) > 0
        terrain_factor = 1.0 if suitable_ground else 0.35
        return "gather herbs", available, max(0.0, min(1.0, 0.3 + skill * 0.55 + terrain_factor * 0.15)) * weather_factor
    if occupation == "healer":
        available = settlement.stock(Resource.HERBS) >= 0.1
        return "treat the sick", available, max(0.0, min(1.0, 0.4 + skill * 0.6))
    if occupation == "scout":
        return "survey nearby terrain", True, max(0.0, min(1.0, 0.35 + skill * 0.55 + (0.1 if tile.road else 0.0))) * weather_factor
    if occupation == "scribe":
        return "maintain settlement records", True, max(0.0, min(1.0, 0.4 + skill * 0.55))
    if occupation == "steward":
        return "inspect settlement stores", True, max(0.0, min(1.0, 0.4 + skill * 0.55))
    return "perform general labour", True, max(0.0, min(1.0, 0.35 + skill * 0.55))


def _perform_occupation_work(world, citizen, settlement, world_hour):
    """Apply one occupation's actual effects; never spend unavailable inputs."""
    agent = citizen.agent
    occupation = citizen.occupation.lower()
    task, available, quality = _work_context(world, citizen, settlement)
    skill = agent.development.skills.get(occupation, 0.0)
    output = 0.0
    detail = "conditions prevented useful work"

    if available and occupation in {"forager", "gatherer"}:
        resource = Resource.FOOD if occupation == "forager" else (
            Resource.STONE if occupation == "gatherer"
            and world.map.tile_at(citizen.x, citizen.y).terrain == Terrain.HILLS
            and settlement.stock(Resource.STONE) < 1.0 else Resource.TIMBER
        )
        capacity = max(0.0, 4.0 - sum(citizen.inventory.values()))
        tool_bonus = 1.35 if resource == Resource.TIMBER and citizen.tools.get("stone_axe", 0) > 0 else 1.0
        output = min(0.6 * (0.5 + skill) * tool_bonus, capacity,
                     world.map.resource_stock(citizen.x, citizen.y, resource))
        world.map.change_resource(citizen.x, citizen.y, resource, -output)
        citizen.inventory[resource] = round(citizen.inventory.get(resource, 0.0) + output, 3)
        detail = f"collected {output:.3f} {resource.value}; carrying {citizen.inventory[resource]:.3f}"
    elif available and occupation == "farmer":
        season_factor = {"spring": 0.65, "summer": 1.0, "autumn": 1.1, "winter": 0.12}.get(
            world.calendar.season, 0.7
        )
        weather_factor = 0.5 if world.weather.lower() in {"storm", "drought", "snow"} else 1.0
        output = settlement.fields * 0.08 * season_factor * weather_factor * (0.5 + skill)
        settlement.change_stock(Resource.GRAIN, output)
        detail = f"harvested {output:.3f} grain"
    elif available and occupation == "blacksmith":
        settlement.change_stock(Resource.IRON, -0.2)
        settlement.change_stock(Resource.TIMBER, -0.1)
        output = 0.35 + skill * 0.65
        settlement.change_stock(Resource.COIN, output)
        detail = f"used 0.2 iron and 0.1 timber to make goods worth {output:.3f} coin"
    elif available and occupation == "weaver":
        output = min(0.4, settlement.stock(Resource.LIVESTOCK) * 0.08) * (0.5 + skill)
        settlement.change_stock(Resource.WOOL, output)
        detail = f"produced {output:.3f} wool from the settlement flock"
    elif available and occupation == "herbalist":
        tile = world.map.tile_at(citizen.x, citizen.y)
        suitable_ground = any(
            item.terrain in {Terrain.FOREST, Terrain.MARSH, Terrain.HILLS}
            and abs(x - citizen.x) + abs(y - citizen.y) <= 2
            for (x, y), item in world.map.tiles.items()
        )
        terrain_factor = 1.0 if suitable_ground else 0.25
        output = 0.18 * terrain_factor * (0.5 + skill)
        settlement.change_stock(Resource.HERBS, output)
        detail = f"gathered {output:.3f} herbs"
    elif available and occupation == "healer":
        settlement.change_stock(Resource.HERBS, -0.1)
        agent.needs.change(NeedType.SAFETY, 5.0 + skill * 5.0)
        output = 0.1
        detail = "used 0.1 herbs to treat a resident and improve community safety"
    elif available and occupation == "scout":
        tile = world.map.tile_at(citizen.x, citizen.y)
        agent.remember(
            f"Surveyed {tile.terrain.value} near ({citizen.x}, {citizen.y}).",
            ("scouting", "terrain", tile.terrain.value), 0.1 + skill * 0.2,
            world_hour, "survey",
        )
        output = quality
        detail = f"surveyed the {tile.terrain.value} around the settlement"
    elif available and occupation == "scribe":
        agent.remember(
            f"Reviewed the records of {settlement.name}.",
            ("records", "settlement", "administration"), 0.1 + skill * 0.2,
            world_hour, "work",
        )
        output = quality
        detail = f"updated records for {settlement.name}"
    elif available and occupation == "steward":
        stores = ", ".join(
            f"{resource.value} {settlement.stock(resource):.1f}" for resource in Resource
        )
        agent.remember(
            f"Inspected stores at {settlement.name}: {stores}.",
            ("stores", "administration", "stewardship"), 0.1 + skill * 0.2,
            world_hour, "inspection",
        )
        output = quality
        detail = f"inspected the stores at {settlement.name}"
    elif available:
        output = quality
        detail = f"completed {task}"

    # A failed or blocked attempt is still remembered, but it should not teach
    # the citizen that the method was successful.
    success = max(0.0, min(1.0, quality if available else 0.08))
    if agent.learning_enabled:
        agent.development.learn(DevelopmentExperience(
            domain=occupation, outcome=success, intensity=0.65, source_type="self",
            description=f"Practised {task}: {detail}.", world_time=world_hour,
        ))
    return task, detail, success, output



def _forecast_weather_steps(season, current_weather, horizon=3):
    """Return four-hour weather forecasts using the engine's seasonal transition odds."""
    seasonal = {
        "spring": {"fair": 4, "cloudy": 3, "rain": 3, "storm": 1},
        "summer": {"fair": 5, "cloudy": 2, "rain": 1, "storm": 1, "drought": 1},
        "autumn": {"fair": 3, "cloudy": 3, "rain": 3, "storm": 1},
        "winter": {"fair": 3, "cloudy": 3, "rain": 1, "snow": 3, "storm": 1},
    }
    weights = seasonal.get(season, seasonal["spring"])
    total = float(sum(weights.values()))
    changed = {weather: weight / total for weather, weight in weights.items()}
    probabilities = {current_weather: 1.0}
    results = []
    disruptive = {"storm", "drought", "snow"}

    for _ in range(horizon):
        for _hour in range(4):
            next_probabilities = {}
            for weather, probability in probabilities.items():
                next_probabilities[weather] = next_probabilities.get(weather, 0.0) + probability * 0.42
                for candidate, chance in changed.items():
                    next_probabilities[candidate] = (
                        next_probabilities.get(candidate, 0.0) + probability * 0.58 * chance
                    )
            probabilities = next_probabilities
        expected_factor = sum(
            probability * (0.65 if weather in disruptive else 1.0)
            for weather, probability in probabilities.items()
        )
        most_likely = max(probabilities, key=probabilities.get)
        results.append({
            "most_likely_weather": most_likely,
            "expected_work_factor": round(expected_factor, 4),
            "probabilities": {key: round(value, 4) for key, value in probabilities.items()},
        })
    return results


def _forecast_other_agent_resource_deltas(observer, companions, current_hour, season, fields, settlement, horizon=3):
    """Forecast companion actions using this citizen's learned causal model."""
    forecasts = []
    model = observer.agent.world_model
    for depth in range(horizon):
        future_hour = (current_hour + (depth + 1) * 4) % 24
        deltas = {}
        projected_food = settlement.stock(Resource.FOOD)
        projected_grain = settlement.stock(Resource.GRAIN)
        for other in companions:
            needs = other.agent.needs
            food_satisfaction = needs.satisfaction(NeedType.FOOD)
            purpose = needs.satisfaction(NeedType.PURPOSE)
            meal_pressure = max(0.0, min(0.85, (48.0 - food_satisfaction) / 48.0))
            work_probability = max(0.05, min(0.75, (75.0 - purpose) / 100.0 + 0.2))
            if future_hour >= 22 or future_hour < 6:
                prior = {"Sleep": 0.82, "Rest": 0.18}
            elif future_hour in {6, 12, 18}:
                prior = {"Eat": 0.65 + meal_pressure * 0.25, "Rest": 0.35 - meal_pressure * 0.25}
            elif 7 <= future_hour < 16:
                prior = {"Work": work_probability, "Rest": 1.0 - work_probability}
            elif 17 <= future_hour < 22:
                prior = {"Socialise": 0.45, "Rest": 0.55}
            else:
                prior = {"Rest": 1.0}
            probabilities = model.predict_action(other.citizen_id, other.occupation, future_hour, prior)
            occupation = other.occupation.lower()
            skill = other.agent.development.skills.get(occupation, 0.0)
            fallback = {"Eat": {}, "Work": {}, "Rest": {}, "Sleep": {}, "Socialise": {}, "Drink": {}}
            if projected_food >= 0.2:
                fallback["Eat"] = {"food": -0.2}
            elif projected_grain >= 0.2:
                fallback["Eat"] = {"grain": -0.2}
            if occupation == "blacksmith":
                fallback["Work"] = {"iron": -0.2, "timber": -0.1, "coin": 0.35 + skill * 0.65}
            elif occupation == "farmer":
                season_factor = {"spring": 0.65, "summer": 1.0, "autumn": 1.1, "winter": 0.12}.get(season, 0.7)
                fallback["Work"] = {"grain": fields * 0.08 * season_factor * (0.5 + skill)}
            elif occupation == "weaver":
                fallback["Work"] = {"wool": 0.2 * (0.5 + skill)}
            elif occupation == "healer":
                fallback["Work"] = {"herbs": -0.1}
            elif occupation == "herbalist":
                fallback["Work"] = {"herbs": 0.12 * (0.5 + skill)}
            elif occupation == "forager":
                fallback["Work"] = {"food": 0.25 * (0.5 + skill)}
            elif occupation == "gatherer":
                fallback["Work"] = {"timber": 0.25 * (0.5 + skill)}
            for action, probability in probabilities.items():
                if probability <= 0:
                    continue
                learned = model.expected_effects(occupation, action)
                resources = set(fallback.get(action, {})) | set(learned)
                for resource in resources:
                    prior_effect = fallback.get(action, {}).get(resource, 0.0)
                    learned_effect = learned.get(resource, prior_effect)
                    confidence = model.effect_confidence(occupation, action, resource)
                    effect = prior_effect * (1.0 - confidence) + learned_effect * confidence
                    deltas[resource] = deltas.get(resource, 0.0) + probability * effect
            expected_eat = probabilities.get("Eat", 0.0) * 0.2
            if projected_food >= 0.2:
                projected_food = max(0.0, projected_food - expected_eat)
            else:
                projected_grain = max(0.0, projected_grain - expected_eat)
        forecasts.append(deltas)
    return forecasts


def _future_world_context(world, citizen, settlement, companions, work_available, work_quality):
    """Build a compact forecast from facts this citizen can currently observe."""
    resources = {
        resource.value: settlement.stock(resource)
        for resource in Resource
    }
    resources["carried_food"] = citizen.inventory.get(Resource.FOOD, 0.0)
    resources["inventory_capacity_remaining"] = max(0.0, 4.0 - sum(citizen.inventory.values()))
    local_effects = {}
    action_effects = {}
    action_requirements = {}

    # Eating consumes an actual available source in the same priority order
    # used by the world action implementation.
    if resources["carried_food"] >= 0.2:
        action_requirements["Eat"] = {"carried_food": 0.2}
        action_effects["Eat"] = {"carried_food": -0.2}
    elif resources["food"] >= 0.2:
        action_requirements["Eat"] = {"food": 0.2}
        action_effects["Eat"] = {"food": -0.2}
    elif resources["grain"] >= 0.2:
        action_requirements["Eat"] = {"grain": 0.2}
        action_effects["Eat"] = {"grain": -0.2}

    occupation = citizen.occupation.lower()
    skill = citizen.agent.development.skills.get(occupation, 0.0)
    if work_available:
        if occupation in {"forager", "gatherer"}:
            resource = Resource.FOOD if occupation == "forager" else (
                Resource.STONE if world.map.tile_at(citizen.x, citizen.y).terrain == Terrain.HILLS
                and settlement.stock(Resource.STONE) < 1.0 else Resource.TIMBER
            )
            local_key = "local_" + resource.value
            local_stock = world.map.resource_stock(citizen.x, citizen.y, resource)
            carried = sum(citizen.inventory.values())
            capacity = max(0.0, 4.0 - carried)
            tool_bonus = 1.35 if resource == Resource.TIMBER and citizen.tools.get("stone_axe", 0) > 0 else 1.0
            predicted = min(0.6 * (0.5 + skill) * tool_bonus, capacity, local_stock)
            resources[local_key] = local_stock
            if predicted > 0:
                action_requirements["Work"] = {local_key: predicted, "inventory_capacity_remaining": predicted}
                carried_key = "carried_food" if resource == Resource.FOOD else "carried_" + resource.value
                action_effects["Work"] = {local_key: -predicted, "inventory_capacity_remaining": -predicted, carried_key: predicted}
        elif occupation == "blacksmith":
            action_requirements["Work"] = {"iron": 0.2, "timber": 0.1}
            action_effects["Work"] = {"iron": -0.2, "timber": -0.1, "coin": 0.35 + skill * 0.65}
        elif occupation == "healer":
            action_requirements["Work"] = {"herbs": 0.1}
            action_effects["Work"] = {"herbs": -0.1}
        elif occupation == "farmer":
            season_factor = {"spring": 0.65, "summer": 1.0, "autumn": 1.1, "winter": 0.12}.get(world.calendar.season, 0.7)
            weather_factor = 0.5 if world.weather.lower() in {"storm", "drought", "snow"} else 1.0
            predicted = settlement.fields * 0.08 * season_factor * weather_factor * (0.5 + skill)
            action_effects["Work"] = {"grain": predicted}
        elif occupation == "weaver":
            predicted = min(0.4, settlement.stock(Resource.LIVESTOCK) * 0.08) * (0.5 + skill)
            action_effects["Work"] = {"wool": predicted}
        elif occupation == "herbalist":
            tile = world.map.tile_at(citizen.x, citizen.y)
            suitable = tile.terrain in {Terrain.FOREST, Terrain.MARSH, Terrain.HILLS}
            terrain_factor = 1.0 if suitable else 0.25
            action_effects["Work"] = {"herbs": 0.18 * terrain_factor * (0.5 + skill)}

    social_quality = 0.0
    partner_name = None
    if companions:
        companion = _choose_social_companion(citizen, companions)
        if companion is not None:
            social_quality = _social_interaction_quality(citizen, companion)
            partner_name = companion.agent.name

    weather = world.weather.lower()
    weather_factor = 0.65 if weather in {"storm", "drought", "snow"} else 1.0
    return {
        "resources": resources,
        "action_effects": action_effects,
        "action_requirements": action_requirements,
        "weather": weather,
        "season": world.calendar.season,
        "weather_work_factor": weather_factor,
        "weather_base_factor": weather_factor,
        "weather_forecast": _forecast_weather_steps(
            world.calendar.season, weather, 3
        ),
        "other_agent_resource_deltas": _forecast_other_agent_resource_deltas(
            citizen, companions, world.calendar.hour, world.calendar.season, settlement.fields, settlement, 3
        ),
        "world_model_status": citizen.agent.world_model.status(),
        "social_quality": social_quality,
        "social_partner": partner_name,
        "local_deposits": local_effects,
    }


def run_citizen_life_cycle(world, world_hour: int) -> list[WorldEvent]:
    """Let each citizen choose and experience one action in the current world state."""
    from world.engine import WorldEvent

    events = []
    for citizen in sorted(world.citizens.values(), key=lambda item: item.citizen_id):
        agent = citizen.agent
        settlement = world.settlements[citizen.settlement_id]
        task, work_available, _ = _work_context(world, citizen, settlement)
        hour = world.calendar.hour
        sleeping_hours = hour >= 22 or hour < 6
        work_hours = 7 <= hour < 16
        meal_hours = hour in {6, 12, 18}
        social_hours = 17 <= hour < 22
        actions = [
            ActionOption("Rest", need_relief={NeedType.REST: 12},
                         memory_tags=("rest",), identity_tags=("rest", "recovery")),
        ]
        if sleeping_hours:
            actions.append(ActionOption(
                "Sleep", need_relief={NeedType.REST: 28},
                memory_tags=("sleep", "recovery"), identity_tags=("rest", "recovery"),
            ))
        if (agent.needs.satisfaction(NeedType.THIRST) < 92
                and is_near_water(world.map, citizen.x, citizen.y)):
            actions.append(ActionOption(
                "Drink", need_relief={NeedType.THIRST: 42},
                memory_tags=("water", "drinking", "survival"),
                identity_tags=("survival",),
            ))
        if work_available and work_hours:
            actions.append(ActionOption(
                "Work", need_relief={
                    NeedType.PURPOSE: 20, NeedType.FINANCIAL: 10,
                },
                energy_cost=0.08, memory_tags=("work", task.replace(" ", "_")),
                identity_tags=("work", citizen.occupation, "craft" if citizen.occupation in {"blacksmith", "weaver"} else "care" if citizen.occupation in {"healer", "herbalist"} else "knowledge" if citizen.occupation in {"scribe", "scout"} else "stewardship" if citizen.occupation == "steward" else "cultivation"),
            ))
        carried_food = citizen.inventory.get(Resource.FOOD, 0.0)
        if (carried_food >= 0.2 or settlement.stock(Resource.FOOD) >= 0.2 or settlement.stock(Resource.GRAIN) >= 0.2) and (meal_hours or agent.needs.satisfaction(NeedType.FOOD) < 35):
            actions.append(ActionOption(
                "Eat", need_relief={NeedType.FOOD: 14},
                memory_tags=("food", "meal"), identity_tags=("survival",),
            ))
        companions = [
            other for other in world.citizens.values()
            if other.citizen_id != citizen.citizen_id
            and other.settlement_id == citizen.settlement_id
        ]
        if companions and social_hours:
            actions.append(ActionOption(
                "Socialise", need_relief={NeedType.SOCIAL: 10},
                social=True, memory_tags=("social", "interaction"), identity_tags=("community", "friendship"),
            ))

        world_context = _future_world_context(
            world, citizen, settlement, companions, work_available, _work_context(world, citizen, settlement)[2]
        )
        decision = agent.decide(actions, world_context)
        action = decision.action
        resource_stocks_before = {
            resource.value: settlement.stock(resource) for resource in Resource
        }
        emotional_weight = 0.0
        outcome = ""
        if action.name in {"Rest", "Sleep"}:
            before = agent.needs.satisfaction(NeedType.REST)
            recovery = 28 if action.name == "Sleep" else 12
            agent.needs.change(NeedType.REST, recovery)
            gain = agent.needs.satisfaction(NeedType.REST) - before
            emotional_weight = min(0.8, gain / 15.0)
            outcome = f"{action.name.lower()} restored {gain:.1f} rest"
        elif action.name == "Eat":
            if citizen.inventory.get(Resource.FOOD, 0.0) >= 0.2:
                citizen.inventory[Resource.FOOD] = round(citizen.inventory[Resource.FOOD] - 0.2, 3)
                food_source = "carried food"
            else:
                food_resource = Resource.FOOD if settlement.stock(Resource.FOOD) >= 0.2 else Resource.GRAIN
                settlement.change_stock(food_resource, -0.2)
                food_source = f"settlement {food_resource.value}"
            before = agent.needs.satisfaction(NeedType.FOOD)
            agent.needs.change(NeedType.FOOD, 14)
            gain = agent.needs.satisfaction(NeedType.FOOD) - before
            emotional_weight = min(0.8, gain / 17.5)
            outcome = f"meal from {food_source} restored {gain:.1f} food"
        elif action.name == "Drink":
            before = agent.needs.satisfaction(NeedType.THIRST)
            agent.needs.change(NeedType.THIRST, 42)
            gain = agent.needs.satisfaction(NeedType.THIRST) - before
            emotional_weight = min(0.85, gain / 30.0)
            agent.remember(
                f"Drank from a nearby natural water source at ({citizen.x}, {citizen.y}).",
                ("water", "drinking", "survival", "location"),
                emotional_weight, world_hour, "successful_drinking",
            )
            outcome = f"drank from nearby water and restored {gain:.1f} thirst"
        elif action.name == "Work":
            task, detail, success, output = _perform_occupation_work(
                world, citizen, settlement, world_hour
            )
            before = agent.needs.satisfaction(NeedType.PURPOSE)
            agent.needs.change(NeedType.PURPOSE, 7)
            agent.needs.change(NeedType.REST, -4)
            gain = agent.needs.satisfaction(NeedType.PURPOSE) - before
            emotional_weight = max(-0.35, min(0.65, (success - 0.5) * 0.8 + gain / 40.0))
            outcome = (f"{task}: {detail}; success {success:.2f}; "
                       f"{citizen.occupation} skill now {agent.development.skills.get(citizen.occupation, 0.0):.3f}")
        elif action.name == "Socialise":
            companion = _choose_social_companion(citizen, companions)
            quality = _social_interaction_quality(citizen, companion)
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
            tags=("world_action", action.name.lower(), citizen.occupation),
        )
        observed_resource_deltas = {
            resource.value: round(settlement.stock(resource) - resource_stocks_before[resource.value], 4)
            for resource in Resource
            if abs(settlement.stock(resource) - resource_stocks_before[resource.value]) > 1e-9
        }
        for observer in companions:
            observer.agent.world_model.observe_action(
                citizen.citizen_id, citizen.occupation, hour, action.name,
                observed_resource_deltas,
            )
        events.append(WorldEvent(
            world_hour, "citizen_action",
            f"{agent.name} chose to {action.name.lower()}: {outcome}.",
            citizen.settlement_id,
        ))
    return events
