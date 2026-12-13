"""Deterministic world clock, needs, harvest and settlement economy."""
from dataclasses import dataclass

from ai.models import NeedType
from ai.needs import decay_needs
from world.models import MedievalWorld, Resource
from world.life import run_citizen_life_cycle
from world.movement import advance_autonomous_travel
from ai.communication import CommunicationSystem
from ai.language import Intent, MeaningFrame
from world.economy import clear_market
from world.governance import run_governance


@dataclass(frozen=True)
class WorldEvent:
    world_hour: int
    category: str
    description: str
    settlement_id: str | None = None


class WorldEngine:
    """Advances world time and applies simple, inspectable world rules."""
    def __init__(self, world: MedievalWorld):
        self.world = world
        self.events: list[WorldEvent] = []
        self._last_day = world.calendar.day
        self._last_year = world.calendar.year
        self.communication = CommunicationSystem()

    def tick(self, hours: int = 1) -> tuple[WorldEvent, ...]:
        if hours < 1:
            raise ValueError("Tick must advance at least one hour.")
        new_events = []
        for _ in range(hours):
            day_started = self.world.calendar.advance_hour()
            absolute_hour = self.world.calendar.absolute_hour
            for citizen in self.world.citizens.values():
                decay_needs(citizen.agent.needs, 1.0)
            if day_started:
                new_events.extend(self._daily_settlement_cycle(absolute_hour))
            new_events.extend(advance_autonomous_travel(self.world, absolute_hour))
            if absolute_hour % 4 == 0:
                new_events.extend(run_citizen_life_cycle(self.world, absolute_hour))
                new_events.extend(self._social_encounters(absolute_hour))
            if self.world.calendar.year != self._last_year:
                new_events.append(WorldEvent(
                    absolute_hour, "calendar",
                    f"Year {self.world.calendar.year} has begun."
                ))
                self._last_year = self.world.calendar.year
        self.events.extend(new_events)
        self.world.chronicles.extend(event.description for event in new_events)
        return tuple(new_events)

    def _daily_settlement_cycle(self, world_hour: int) -> list[WorldEvent]:
        events = []
        day = self.world.calendar.day
        for settlement in self.world.settlements.values():
            # Food consumption is population-based; grain is a shared store.
            daily_need = settlement.population * 0.1
            available = settlement.stock(Resource.GRAIN)
            consumed = min(available, daily_need)
            settlement.change_stock(Resource.GRAIN, -consumed)
            if consumed < daily_need:
                shortage = daily_need - consumed
                events.append(WorldEvent(
                    world_hour, "scarcity",
                    f"{settlement.name} lacks {shortage:.1f} grain for its daily food needs.",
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


    def _social_encounters(self, world_hour: int) -> list[WorldEvent]:
        """Hold a short multi-turn conversation between co-located citizens."""
        groups = {}
        for citizen in self.world.citizens.values():
            groups.setdefault((citizen.x, citizen.y), []).append(citizen)
        events = []
        for group in groups.values():
            group.sort(key=lambda item: item.citizen_id)
            if len(group) < 2:
                continue
            first, second = group[:2]
            settlement = self.world.settlements[first.settlement_id]
            if self.world.weather.lower() != "fair":
                detail = f"The weather is {self.world.weather} around {settlement.name}."
            else:
                detail = (
                    f"The stores at {settlement.name} hold "
                    f"{settlement.stock(Resource.GRAIN):.1f} grain and "
                    f"{settlement.stock(Resource.TIMBER):.1f} timber."
                )
            transcript = self.communication.converse(
                first.agent, second.agent, MeaningFrame(Intent.CLAIM, detail=detail),
                world_hour, turns=4,
            )
            events.append(WorldEvent(
                world_hour, "conversation",
                f"{first.agent.name} and {second.agent.name} spoke about {settlement.name} "
                f"({len(transcript)} turns).", first.settlement_id,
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
