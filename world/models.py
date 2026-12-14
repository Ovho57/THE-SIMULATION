"""World state models for an original medieval fantasy setting."""
from dataclasses import dataclass, field
from enum import Enum


class Terrain(str, Enum):
    PLAINS = "plains"
    FOREST = "forest"
    HILLS = "hills"
    MOUNTAIN = "mountain"
    RIVER = "river"
    LAKE = "lake"
    MARSH = "marsh"
    ROAD = "road"


class Climate(str, Enum):
    TEMPERATE = "temperate"
    COLD = "cold"
    DRY = "dry"


class Resource(str, Enum):
    FOOD = "food"
    GRAIN = "grain"
    TIMBER = "timber"
    STONE = "stone"
    IRON = "iron"
    LIVESTOCK = "livestock"
    WOOL = "wool"
    HERBS = "herbs"
    COIN = "coin"


@dataclass(frozen=True)
class MapTile:
    x: int
    y: int
    terrain: Terrain
    passable: bool = True
    settlement_id: str | None = None
    road: bool = False

    def __post_init__(self):
        if self.x < 0 or self.y < 0:
            raise ValueError("Map coordinates cannot be negative.")
        if self.terrain == Terrain.MOUNTAIN and self.passable:
            object.__setattr__(self, "passable", False)


@dataclass
class WorldMap:
    width: int
    height: int
    tiles: dict[tuple[int, int], MapTile] = field(default_factory=dict)
    resources: dict[tuple[int, int], dict[Resource, float]] = field(default_factory=dict)
    resource_capacity: dict[tuple[int, int], dict[Resource, float]] = field(default_factory=dict)
    elevations: dict[tuple[int, int], float] = field(default_factory=dict)

    def __post_init__(self):
        if self.width < 1 or self.height < 1:
            raise ValueError("Map dimensions must be positive.")
        for (x, y), tile in self.tiles.items():
            if (x, y) != (tile.x, tile.y) or not self.in_bounds(x, y):
                raise ValueError("Tile coordinates must match an in-bounds map position.")
        for position, elevation in self.elevations.items():
            if not self.in_bounds(*position) or not 0.0 <= elevation <= 1.0:
                raise ValueError("Elevation values must be between 0 and 1 inside the map.")
        for position, deposits in self.resources.items():
            if not self.in_bounds(*position):
                raise ValueError("Natural resource deposits must be inside the map.")
            for resource, amount in deposits.items():
                if not isinstance(resource, Resource) or amount < 0:
                    raise ValueError("Natural deposits require valid resources and non-negative amounts.")
        for position, capacities in self.resource_capacity.items():
            if not self.in_bounds(*position):
                raise ValueError("Natural resource capacity must be inside the map.")
            for resource, maximum in capacities.items():
                current = self.resource_stock(*position, resource)
                if not isinstance(resource, Resource) or maximum < current or maximum < 0:
                    raise ValueError("Natural resource capacity must be valid and at least the current stock.")

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def tile_at(self, x: int, y: int) -> MapTile:
        if not self.in_bounds(x, y):
            raise IndexError("Coordinates are outside the world map.")
        return self.tiles.get((x, y), MapTile(x, y, Terrain.PLAINS))

    def neighbors(self, x: int, y: int) -> tuple[MapTile, ...]:
        positions = ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y))
        return tuple(self.tile_at(nx, ny) for nx, ny in positions if self.in_bounds(nx, ny))

    def resource_stock(self, x: int, y: int, resource: Resource) -> float:
        """Return the remaining amount of a natural resource at a map tile."""
        return self.resources.get((x, y), {}).get(resource, 0.0)

    def change_resource(self, x: int, y: int, resource: Resource, amount: float) -> float:
        """Change a natural deposit without allowing its amount to become negative."""
        if not self.in_bounds(x, y):
            raise IndexError("Resource coordinates are outside the world map.")
        deposits = self.resources.setdefault((x, y), {})
        updated = max(0.0, self.resource_stock(x, y, resource) + amount)
        capacity = self.resource_capacity.get((x, y), {}).get(resource)
        if amount > 0 and capacity is not None:
            updated = min(updated, capacity)
        deposits[resource] = round(updated, 3)
        return deposits[resource]

    def render_ascii(self) -> str:
        symbols = {
            Terrain.PLAINS: ".", Terrain.FOREST: "♣", Terrain.HILLS: "^",
            Terrain.MOUNTAIN: "▲", Terrain.RIVER: "~", Terrain.LAKE: "O",
            Terrain.MARSH: "=", Terrain.ROAD: "#",
        }
        rows = []
        for y in range(self.height):
            row = []
            for x in range(self.width):
                tile = self.tile_at(x, y)
                row.append("C" if tile.settlement_id else ("#" if tile.road else symbols[tile.terrain]))
            rows.append(" ".join(row))
        return "\n".join(rows)


@dataclass
class Settlement:
    settlement_id: str
    name: str
    kind: str
    x: int
    y: int
    population: int
    stores: dict[Resource, float] = field(default_factory=dict)
    fields: int = 0
    workshops: int = 0
    market_days: tuple[int, ...] = (2, 5)
    storage_capacity: float | None = None
    buildings: dict[str, int] = field(default_factory=dict)
    farm_plots: list[dict] = field(default_factory=list)

    def __post_init__(self):
        if not self.settlement_id.strip() or not self.name.strip():
            raise ValueError("Settlement ID and name are required.")
        if self.kind not in {"capital", "town", "village", "fort"}:
            raise ValueError("Unknown settlement kind.")
        if min(self.x, self.y, self.population, self.fields, self.workshops) < 0:
            raise ValueError("Settlement counts and coordinates cannot be negative.")
        if self.storage_capacity is not None and self.storage_capacity < 0:
            raise ValueError("Storage capacity cannot be negative.")
        for resource, amount in self.stores.items():
            if not isinstance(resource, Resource) or amount < 0:
                raise ValueError("Stores require valid resources and non-negative amounts.")

    def stock(self, resource: Resource) -> float:
        return self.stores.get(resource, 0.0)

    def change_stock(self, resource: Resource, amount: float) -> float:
        updated = max(0.0, self.stock(resource) + amount)
        if amount > 0 and self.storage_capacity is not None:
            used = sum(self.stores.values())
            room = max(0.0, self.storage_capacity - used)
            updated = self.stock(resource) + min(amount, room)
        self.stores[resource] = round(updated, 3)
        return self.stores[resource]


@dataclass
class NobleHouse:
    house_id: str
    name: str
    words: str
    seat_settlement_id: str
    treasury: float = 100.0
    influence: float = 0.5
    loyalty: float = 0.7
    allies: set[str] = field(default_factory=set)
    rivals: set[str] = field(default_factory=set)

    def __post_init__(self):
        if not all(value.strip() for value in (self.house_id, self.name, self.words, self.seat_settlement_id)):
            raise ValueError("House identity, words and seat are required.")
        if self.treasury < 0 or not 0 <= self.influence <= 1 or not 0 <= self.loyalty <= 1:
            raise ValueError("Invalid house treasury, influence or loyalty.")


@dataclass
class WorldCalendar:
    year: int = 1
    day: int = 1
    hour: int = 6
    minute: int = 0
    season: str = "spring"
    hours_per_day: int = 24
    days_per_year: int = 360

    def __post_init__(self):
        if (self.year < 1 or not 1 <= self.day <= self.days_per_year
                or not 0 <= self.hour < self.hours_per_day
                or not 0 <= self.minute < 60):
            raise ValueError("Invalid calendar date.")

    def advance_minute(self) -> bool:
        """Advance one simulation minute; return True when a new day begins."""
        self.minute += 1
        if self.minute < 60:
            return False
        self.minute = 0
        self.hour += 1
        if self.hour < self.hours_per_day:
            return False
        self.hour = 0
        self.day += 1
        if self.day > self.days_per_year:
            self.day = 1
            self.year += 1
        season_index = min(3, ((self.day - 1) * 4) // self.days_per_year)
        self.season = ("spring", "summer", "autumn", "winter")[season_index]
        return True

    def advance_hour(self) -> bool:
        """Compatibility helper: advance one full hour."""
        day_started = False
        for _ in range(60):
            day_started = self.advance_minute() or day_started
        return day_started

    @property
    def absolute_hour(self) -> int:
        return ((self.year - 1) * self.days_per_year + self.day - 1) * self.hours_per_day + self.hour

    @property
    def absolute_minute(self) -> int:
        return self.absolute_hour * 60 + self.minute


@dataclass
class WorldCitizen:
    agent: object
    settlement_id: str
    occupation: str = "labourer"
    household_id: str | None = None
    x: int | None = None
    y: int | None = None
    destination_settlement_id: str | None = None
    travel_route: list[tuple[int, int]] = field(default_factory=list)
    activity_target: tuple[int, int] | None = None
    gender: str = "unspecified"
    inventory: dict[Resource, float] = field(default_factory=dict)
    tools: dict[str, int] = field(default_factory=dict)

    @property
    def citizen_id(self) -> str:
        return self.agent.citizen_id

    def __post_init__(self):
        if not self.settlement_id.strip() or not self.occupation.strip():
            raise ValueError("Citizen settlement and occupation are required.")
        if self.gender not in {"male", "female", "unspecified"}:
            raise ValueError("Gender must be male, female or unspecified.")
        for resource, amount in self.inventory.items():
            if not isinstance(resource, Resource) or amount < 0:
                raise ValueError("Inventory requires valid resources and non-negative amounts.")


@dataclass
class MedievalWorld:
    name: str
    map: WorldMap
    calendar: WorldCalendar = field(default_factory=WorldCalendar)
    settlements: dict[str, Settlement] = field(default_factory=dict)
    houses: dict[str, NobleHouse] = field(default_factory=dict)
    citizens: dict[str, WorldCitizen] = field(default_factory=dict)
    chronicles: list[str] = field(default_factory=list)
    weather: str = "fair"
    wildlife: list[object] = field(default_factory=list)

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("World name cannot be empty.")

    def add_settlement(self, settlement: Settlement) -> None:
        if settlement.settlement_id in self.settlements:
            raise ValueError("Settlement already exists.")
        if not self.map.in_bounds(settlement.x, settlement.y):
            raise ValueError("Settlement lies outside the map.")
        self.settlements[settlement.settlement_id] = settlement
        tile = self.map.tile_at(settlement.x, settlement.y)
        self.map.tiles[(settlement.x, settlement.y)] = MapTile(
            tile.x, tile.y, tile.terrain, tile.passable,
            settlement.settlement_id, tile.road,
        )

    def add_house(self, house: NobleHouse) -> None:
        if house.house_id in self.houses:
            raise ValueError("Noble house already exists.")
        if house.seat_settlement_id not in self.settlements:
            raise ValueError("House seat must be an existing settlement.")
        self.houses[house.house_id] = house

    def add_citizen(self, citizen: WorldCitizen) -> None:
        if citizen.citizen_id in self.citizens:
            raise ValueError("Citizen already exists.")
        if citizen.settlement_id not in self.settlements:
            raise ValueError("Citizen must belong to an existing settlement.")
        if citizen.x is None:
            citizen.x = self.settlements[citizen.settlement_id].x
        if citizen.y is None:
            citizen.y = self.settlements[citizen.settlement_id].y
        if not self.map.in_bounds(citizen.x, citizen.y):
            raise ValueError("Citizen position is outside the map.")
        self.citizens[citizen.citizen_id] = citizen
