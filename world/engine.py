"""Deterministic world clock, needs, harvest and settlement economy."""
from dataclasses import dataclass
import random

from ai.models import NeedType
from ai.needs import decay_needs
from world.models import MedievalWorld, Resource
from world.life import run_citizen_life_cycle
from world.movement import advance_autonomous_travel
from ai.communication import CommunicationSystem
from ai.language import Intent, MeaningFrame
from world.economy import clear_market
from world.governance import run_governance
from world.primitive import regenerate_natural_resources, run_primitive_development
from world.wildlife import advance_wildlife


@dataclass(frozen=True)
class WorldEvent:
    world_hour: int
    category: str
    description: str
    settlement_id: str | None = None


class WorldEngine:
    """Advances world time and applies simple, inspectable world rules."""
    def __init__(self, world: MedievalWorld, seed: int | None = None):
        self.world = world
        self.random = random.Random(seed)
        self.events: list[WorldEvent] = []
        self._last_day = world.calendar.day
        self._last_year = world.calendar.year
        self.communication = CommunicationSystem()
        for settlement_id in world.settlements:
            self.communication.register_community(settlement_id)
        for citizen in world.citizens.values():
            self.communication.register_citizen(citizen.citizen_id, citizen.settlement_id)

    def tick(self, hours: int = 1, *, minutes: int | None = None) -> tuple[WorldEvent, ...]:
        """Advance simulation time; browser play uses minute-sized increments.

        The hours argument remains for compatibility with existing tests/tools.
        Autonomous walking advances every five simulation minutes while running.
        """
        if minutes is None:
            if hours < 1:
                raise ValueError("Tick must advance at least one hour.")
            total_minutes = hours * 60
            movement_interval = 60  # Preserve hourly stepping for legacy callers.
        else:
            if minutes < 1:
                raise ValueError("Tick must advance at least one minute.")
            total_minutes = minutes
            movement_interval = 5

        new_events = []
        for _ in range(total_minutes):
            day_started = self.world.calendar.advance_minute()
            absolute_minute = self.world.calendar.absolute_minute
            absolute_hour = self.world.calendar.absolute_hour

            # Needs retain their former hourly decay rate.
            if self.world.calendar.minute == 0:
                for citizen in self.world.citizens.values():
                    decay_needs(citizen.agent.needs, 1.0)

            if day_started:
                if self.world.name == "The First Dawn":
                    regenerate_natural_resources(self.world)
                new_events.extend(self._update_weather(absolute_hour))
                new_events.extend(self._daily_settlement_cycle(absolute_hour))
                for citizen in self.world.citizens.values():
                    citizen.agent.consolidate_memories()

            # Citizens take gradual steps while Play is active. Pausing stops
            # requests to this method, so movement freezes with the world.
            if absolute_minute % movement_interval == 0:
                new_events.extend(advance_autonomous_travel(self.world, absolute_hour))

            if self.world.calendar.minute == 0 and absolute_hour % 4 == 0:
                new_events.extend(run_citizen_life_cycle(self.world, absolute_hour))
                new_events.extend(run_primitive_development(self.world, absolute_hour, self.random))
                new_events.extend(self._social_encounters(absolute_hour))
                for description in advance_wildlife(self.world, absolute_hour, self.random):
                    new_events.append(WorldEvent(absolute_hour, "wildlife", description))
            if self.world.calendar.minute == 0 and self.world.calendar.year != self._last_year:
                new_events.append(WorldEvent(
                    absolute_hour, "calendar",
                    f"Year {self.world.calendar.year} has begun."
                ))
                self._last_year = self.world.calendar.year
        self.events.extend(new_events)
        self.world.chronicles.extend(event.description for event in new_events)
        return tuple(new_events)

    def _update_weather(self, world_hour: int) -> list[WorldEvent]:
        """Change weather occasionally, with season-aware probabilities and seeded randomness."""
        if self.random.random() < 0.42:
            return []
        season = self.world.calendar.season
        choices = {
            "spring": [("fair", 4), ("cloudy", 3), ("rain", 3), ("storm", 1)],
            "summer": [("fair", 5), ("cloudy", 2), ("rain", 1), ("storm", 1), ("drought", 1)],
            "autumn": [("fair", 3), ("cloudy", 3), ("rain", 3), ("storm", 1)],
            "winter": [("fair", 3), ("cloudy", 3), ("rain", 1), ("snow", 3), ("storm", 1)],
        }
        options = choices.get(season, choices["spring"])
        roll = self.random.uniform(0, sum(weight for _, weight in options))
        selected = options[-1][0]
        for weather, weight in options:
            roll -= weight
            if roll <= 0:
                selected = weather
                break
        if selected == self.world.weather:
            return []
        previous = self.world.weather
        self.world.weather = selected
        return [WorldEvent(
            world_hour, "weather",
            f"The weather changed from {previous} to {selected}.",
        )]

    def _daily_settlement_cycle(self, world_hour: int) -> list[WorldEvent]:
        events = []
        day = self.world.calendar.day
        for settlement in self.world.settlements.values():
            # Food consumption is population-based. Primitive worlds use gathered food;
            # legacy scenarios continue to consume grain.
            daily_need = settlement.population * 0.1
            food_resource = Resource.FOOD if settlement.stock(Resource.FOOD) > 0 or Resource.FOOD in settlement.stores else Resource.GRAIN
            available = settlement.stock(food_resource)
            consumed = min(available, daily_need)
            settlement.change_stock(food_resource, -consumed)
            if consumed < daily_need:
                shortage = daily_need - consumed
                events.append(WorldEvent(
                    world_hour, "scarcity",
                    f"{settlement.name} lacks {shortage:.1f} food for its daily needs.",
                    settlement.settlement_id,
                ))
                for citizen in self.world.citizens.values():
                    if citizen.settlement_id == settlement.settlement_id:
                        citizen.agent.needs.change(NeedType.FOOD, -min(8.0, shortage * 2))
            # Harvest every seventh day; yield varies by season and field count.
            if day % 7 == 0 and settlement.fields:
                season_yield = {"spring": 0.4, "summer": 1.0, "autumn": 1.4, "winter": 0.1}
                harvested = settlement.fields * season_yield[self.world.calendar.season]
                settlement.change_stock(Resource.GRAIN, harvested)
                events.append(WorldEvent(
                    world_hour, "harvest",
                    f"{settlement.name} gathered {harvested:.1f} grain.",
                    settlement.settlement_id,
                ))
            # Workshop output is modest and consumes timber/ore only when available.
            if settlement.workshops and settlement.stock(Resource.TIMBER) >= 1:
                settlement.change_stock(Resource.TIMBER, -1)
                settlement.change_stock(Resource.COIN, 0.5)
                events.append(WorldEvent(
                    world_hour, "craft",
                    f"Workers in {settlement.name} completed goods for the market.",
                    settlement.settlement_id,
                ))
            if day in settlement.market_days:
                events.append(WorldEvent(
                    world_hour, "market",
                    f"The market opens in {settlement.name}.",
                    settlement.settlement_id,
                ))
        for event_hour, category, description, settlement_id in run_governance(
            self.world, world_hour
        ):
            events.append(WorldEvent(event_hour, category, description, settlement_id))
        if any(day in settlement.market_days for settlement in self.world.settlements.values()):
            for event_hour, category, description, settlement_id in clear_market(
                self.world, world_hour
            ):
                events.append(WorldEvent(event_hour, category, description, settlement_id))
        return events



    def _conversation_opening(self, first, second, settlement, grain):
        """Choose a grounded opening from the speaker's needs, emotions or memories."""
        needs = first.agent.needs
        urgent = [
            (needs.satisfaction(NeedType.FOOD), "food", "I am getting hungry. Do we have enough food for today?"),
            (needs.satisfaction(NeedType.THIRST), "water", "I am thirsty. Do you know where we can find clean water?"),
            (needs.satisfaction(NeedType.REST), "rest", "I am tired. I think I need somewhere safe to rest."),
            (needs.satisfaction(NeedType.SAFETY), "safety", "I do not feel safe right now. Have you noticed anything unusual?"),
            (needs.satisfaction(NeedType.SOCIAL), "companionship", "I have been feeling alone. How have you been?"),
        ]
        satisfaction, topic, detail = min(urgent, key=lambda item: item[0])
        if satisfaction < 48:
            return MeaningFrame(Intent.CLAIM, topic=topic, detail=detail)
        if first.agent.emotions.fear > 0.58 or first.agent.emotions.stress > 0.72:
            feeling = "afraid" if first.agent.emotions.fear > first.agent.emotions.stress else "worried"
            return MeaningFrame(Intent.FEELING, topic="what is happening nearby", emotion=feeling)
        remembered = next((
            entry for entry in first.agent.memory.recent(limit=30)
            if "communication" not in entry.tags and entry.description.strip()
        ), None)
        if remembered is not None and first.agent.personality.openness > 0.35:
            return MeaningFrame(Intent.CLAIM, topic="a memory",
                detail=f"I have been thinking about something that happened: {remembered.description}")
        if grain < settlement.population * 0.5:
            return MeaningFrame(Intent.CLAIM, topic="food stores",
                detail=f"I am concerned about our food stores in {settlement.name}. There are only {grain:.1f} grain left.")
        if first.agent.personality.openness + second.agent.personality.openness > 1.0:
            return MeaningFrame(Intent.QUESTION, topic="ideas about the world")
        return MeaningFrame(Intent.QUESTION, topic=f"how things are going in {settlement.name}")

    def _social_encounters(self, world_hour: int) -> list[WorldEvent]:
        """Choose neglected relationships and discuss locally relevant conditions."""
        from itertools import combinations

        groups = {}
        for citizen in self.world.citizens.values():
            groups.setdefault((citizen.x, citizen.y), []).append(citizen)
        # The order of encounters and equally suitable companions varies between
        # runs. A supplied seed keeps experiments reproducible.
        locations = list(groups.values())
        self.random.shuffle(locations)
        events = []
        for group in locations:
            if len(group) < 2:
                continue
            candidates = []
            for first, second in combinations(group, 2):
                rel_a = first.agent.social.relationship(second.citizen_id)
                rel_b = second.agent.social.relationship(first.citizen_id)
                neglect = max(rel_a.last_interaction, rel_b.last_interaction)
                interaction_count = rel_a.interactions + rel_b.interactions
                social_urgency = (
                    100 - first.agent.needs.satisfaction(NeedType.SOCIAL)
                    + 100 - second.agent.needs.satisfaction(NeedType.SOCIAL)
                ) / 2
                # Lower interaction history and longer neglect are preferred;
                # social need adds a citizen-specific reason to seek company.
                score = (social_urgency * 0.35) - (interaction_count * 8) - (neglect * 0.001)
                candidates.append((score, first, second))
            best_score = max(item[0] for item in candidates)
            best_pairs = [(first, second) for score, first, second in candidates
                          if abs(score - best_score) < 1e-9]
            first, second = self.random.choice(best_pairs)
            settlement = self.world.settlements[first.settlement_id]
            grain = settlement.stock(Resource.GRAIN)
            opening = self._conversation_opening(first, second, settlement, grain)
            topic = opening.topic or opening.intent.value
            transcript = self.communication.converse(
                first.agent, second.agent, opening, world_hour, turns=4,
            )
            empathy = (first.agent.personality.empathy + second.agent.personality.empathy) / 2
            stress = (first.agent.emotions.stress + second.agent.emotions.stress) / 2
            familiarity = (
                first.agent.social.relationship(second.citizen_id).familiarity
                + second.agent.social.relationship(first.citizen_id).familiarity
            ) / 2
            quality = max(-1.0, min(1.0, 0.2 + empathy * 0.35 + familiarity * 0.15 - stress * 0.25))
            first.agent.interact_with(second.agent, quality, topic, world_hour)
            # Keep the actual words observable in the world chronicle.
            for utterance in transcript:
                speaker = self.world.citizens[utterance.speaker_id].agent.name
                events.append(WorldEvent(
                    world_hour, "dialogue",
                    f'{speaker}: “{utterance.text}”',
                    first.settlement_id,
                ))
            events.append(WorldEvent(
                world_hour, "conversation",
                f"{first.agent.name} and {second.agent.name} discussed {topic} "
                f"({len(transcript)} turns; social quality {quality:.2f}).",
                first.settlement_id,
            ))
        return events

    def move_citizen(self, citizen_id: str, x: int, y: int) -> None:
        if citizen_id not in self.world.citizens:
            raise KeyError("Unknown citizen.")
        tile = self.world.map.tile_at(x, y)
        if not tile.passable:
            raise ValueError("That terrain cannot be crossed.")
        citizen = self.world.citizens[citizen_id]
        citizen.x, citizen.y = x, y
        citizen.agent.remember(
            f"Travelled to the lands near ({x}, {y}).",
            ("travel", "location"), 0.0,
            self.world.calendar.absolute_hour, "travel",
        )

    def transfer_goods(self, settlement_from: str, settlement_to: str,
                       resource: Resource, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Trade amount must be positive.")
        origin = self.world.settlements[settlement_from]
        destination = self.world.settlements[settlement_to]
        if origin.stock(resource) < amount:
            raise ValueError("The sending settlement lacks sufficient stock.")
        origin.change_stock(resource, -amount)
        destination.change_stock(resource, amount)
        self.events.append(WorldEvent(
            self.world.calendar.absolute_hour, "trade",
            f"{amount:.1f} {resource.value} moved from {origin.name} to {destination.name}.",
            destination.settlement_id,
        ))
