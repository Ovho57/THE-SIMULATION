"""Initial hand-authored setting and founding population."""
from ai.agent import CitizenAgent
from ai.models import Personality
from ai.identity import CitizenBiography, IdentityProfile
from world.engine import WorldEngine
from world.models import (
    MapTile, MedievalWorld, NobleHouse, Resource, Settlement, Terrain,
    WorldCalendar, WorldCitizen, WorldMap,
)


def create_founders_world(seed: int | None = None) -> tuple[MedievalWorld, WorldEngine]:
    """Create the first playable region: the Vale of Alder, year 1."""
    width, height = 15, 11
    tiles = {}
    for y in range(height):
        for x in range(width):
            if x in (0, 14) or y in (0, 10):
                terrain = Terrain.FOREST
            elif x in (7, 8) and y not in (4, 5, 6):
                terrain = Terrain.RIVER
            elif (x, y) in {(3, 2), (4, 2), (10, 2), (11, 3), (2, 8), (12, 8)}:
                terrain = Terrain.HILLS
            elif (x, y) in {(12, 1), (13, 1), (12, 2)}:
                terrain = Terrain.MOUNTAIN
            elif (x, y) in {(5, 7), (6, 7), (5, 8)}:
                terrain = Terrain.MARSH
            else:
                terrain = Terrain.PLAINS
            tiles[(x, y)] = MapTile(x, y, terrain, terrain != Terrain.MOUNTAIN)
    world_map = WorldMap(width, height, tiles)
    world = MedievalWorld(
        "The Vale of Alder", world_map,
        WorldCalendar(year=1, day=1, hour=6, season="spring"),
    )

    settlements = (
        Settlement("alderkeep", "Alderkeep", "capital", 6, 4, 18,
                   {Resource.GRAIN: 35, Resource.TIMBER: 22,
                    Resource.STONE: 18, Resource.IRON: 5, Resource.COIN: 60},
                   fields=4, workshops=2),
        Settlement("willowmere", "Willowmere", "village", 3, 7, 9,
                   {Resource.GRAIN: 20, Resource.TIMBER: 12,
                    Resource.LIVESTOCK: 5, Resource.COIN: 8}, fields=5),
        Settlement("thornford", "Thornford", "town", 11, 6, 14,
                   {Resource.GRAIN: 24, Resource.TIMBER: 7,
                    Resource.IRON: 9, Resource.COIN: 25}, fields=2, workshops=1),
    )
    for settlement in settlements:
        world.add_settlement(settlement)

    # Mark a simple trade road between the three settlements.
    road_points = [(6, 5), (5, 6), (4, 6), (3, 6), (7, 4), (8, 4),
                   (9, 4), (10, 5), (11, 5)]
    for x, y in road_points:
        tile = world.map.tile_at(x, y)
        world.map.tiles[(x, y)] = MapTile(
            x, y, tile.terrain, tile.passable, tile.settlement_id, True
        )

    world.add_house(NobleHouse(
        "house_ashford", "House Ashford", "By root and river",
        "alderkeep", treasury=180, influence=.78, loyalty=.72,
    ))
    world.add_house(NobleHouse(
        "house_mere", "House Mere", "The marsh remembers",
        "willowmere", treasury=45, influence=.42, loyalty=.61,
    ))

    founders = (
        ("c01", "Edric Vale", 34, "steward", "alderkeep", "household_1",
         Personality(diligence=.8, caution=.65, ambition=.6)),
        ("c02", "Mara Vale", 31, "healer", "alderkeep", "household_1",
         Personality(empathy=.85, openness=.65, sociability=.6)),
        ("c03", "Tomas Reed", 29, "blacksmith", "thornford", "household_2",
         Personality(diligence=.85, patience=.7, ambition=.55)),
        ("c04", "Ellyn Reed", 27, "herbalist", "thornford", "household_2",
         Personality(openness=.8, empathy=.7, caution=.55)),
        ("c05", "Bram Fen", 38, "farmer", "willowmere", "household_3",
         Personality(diligence=.8, patience=.75, caution=.6)),
        ("c06", "Sella Fen", 35, "weaver", "willowmere", "household_3",
         Personality(empathy=.7, sociability=.7, patience=.8)),
        ("c07", "Rowan Pike", 24, "scout", "alderkeep", "household_4",
         Personality(openness=.75, caution=.8, ambition=.65)),
        ("c08", "Nerys Pike", 23, "scribe", "alderkeep", "household_4",
         Personality(openness=.85, diligence=.75, patience=.65)),
    )
    for citizen_id, name, age, occupation, settlement_id, household, personality in founders:
        biographies = {
            "c01": ("Alderkeep", ("Mara Vale",), "Learned household responsibility and careful administration."),
            "c02": ("Alderkeep", ("Edric Vale",), "Grew up valuing care, patience and the health of neighbours."),
            "c03": ("Thornford", ("Ellyn Reed",), "Raised around metalwork, tools and practical craft."),
            "c04": ("Thornford", ("Tomas Reed",), "Raised among herb gatherers and local healers."),
            "c05": ("Willowmere", ("Sella Fen",), "Learned the rhythms of fields, seasons and shared labour."),
            "c06": ("Willowmere", ("Bram Fen",), "Learned weaving, cooperation and household craft."),
            "c07": ("Alderkeep", ("Nerys Pike",), "Spent youth exploring roads and observing distant places."),
            "c08": ("Alderkeep", ("Rowan Pike",), "Grew up preserving records and seeking reliable knowledge."),
        }
        profiles = {
            "c01": ({"stewardship": .9, "order": .8}, {"stewardship": .25, "community": .1}),
            "c02": ({"care": .95, "community": .8}, {"care": .3, "friendship": .2}),
            "c03": ({"craft": .9, "work": .7}, {"craft": .3, "work": .15}),
            "c04": ({"care": .75, "knowledge": .8}, {"care": .2, "knowledge": .25}),
            "c05": ({"cultivation": .95, "survival": .7}, {"cultivation": .3, "work": .1}),
            "c06": ({"community": .85, "craft": .8}, {"community": .2, "craft": .25}),
            "c07": ({"exploration": .9, "knowledge": .75}, {"exploration": .3, "knowledge": .2}),
            "c08": ({"knowledge": .95, "order": .7}, {"knowledge": .3, "stewardship": .1}),
        }
        birthplace, family, upbringing = biographies[citizen_id]
        values, preferences = profiles[citizen_id]
        identity = IdentityProfile(
            biography=CitizenBiography(birthplace, family, upbringing),
            values=values, preferences=preferences, interests=set(preferences),
        )
        agent = CitizenAgent(citizen_id, name, age, personality=personality, identity=identity)
        world.add_citizen(WorldCitizen(agent, settlement_id, occupation, household))
    world.chronicles.append(
        "The first spring of Year 1 dawns in the Vale of Alder."
    )
    return world, WorldEngine(world, seed=seed)


def create_origin_world(seed: int | None = None) -> tuple[MedievalWorld, WorldEngine]:
    """Create the first-human-era wilderness with two founding people."""
    width, height = 15, 11
    tiles = {}
    for y in range(height):
        for x in range(width):
            # A winding freshwater river, broad woodland and open gathering ground.
            if (x in (0, 1, 13, 14)
                    or (x in (3, 4) and y in (1, 2, 8, 9))
                    or (x, y) in {(4, 4), (4, 5), (5, 4), (9, 4), (9, 5), (10, 5)}):
                terrain = Terrain.FOREST
            elif (x, y) in {(7, 0), (7, 1), (7, 2), (6, 3), (6, 4),
                            (7, 5), (8, 6), (8, 7), (9, 8), (9, 9), (9, 10)}:
                terrain = Terrain.RIVER
            elif (x, y) in {(2, 4), (3, 4), (11, 2), (12, 2), (11, 3),
                            (2, 8), (3, 8), (12, 8)}:
                terrain = Terrain.HILLS
            elif (x, y) in {(12, 0), (13, 0), (12, 1), (13, 1)}:
                terrain = Terrain.MOUNTAIN
            elif (x, y) in {(4, 6), (5, 6), (4, 7)}:
                terrain = Terrain.MARSH
            else:
                terrain = Terrain.PLAINS
            tiles[(x, y)] = MapTile(x, y, terrain, terrain != Terrain.MOUNTAIN)
    world = MedievalWorld(
        "The First Dawn", WorldMap(width, height, tiles),
        WorldCalendar(year=1, day=1, hour=6, season="spring"),
    )
    camp = Settlement(
        "first_camp", "First Camp", "village", 7, 5, 2,
        {Resource.FOOD: 14, Resource.TIMBER: 3, Resource.HERBS: 2},
        market_days=(),
    )
    world.add_settlement(camp)

    founders = (
        ("c01", "Aren", 22, "forager", "male",
         Personality(openness=.78, caution=.58, diligence=.62)),
        ("c02", "Ena", 21, "gatherer", "female",
         Personality(empathy=.82, openness=.72, sociability=.65, patience=.7)),
    )
    profiles = {
        "c01": ({"survival": .95, "exploration": .85, "craft": .55},
                {"exploration": .3, "survival": .3}),
        "c02": ({"survival": .9, "care": .8, "community": .7},
                {"care": .3, "community": .25}),
    }
    for citizen_id, name, age, occupation, gender, personality in founders:
        values, preferences = profiles[citizen_id]
        identity = IdentityProfile(
            biography=CitizenBiography(
                "The river valley", (), "Learned to survive by observing the land."
            ),
            values=values, preferences=preferences, interests=set(preferences),
        )
        agent = CitizenAgent(
            citizen_id, name, age, personality=personality, identity=identity
        )
        world.add_citizen(WorldCitizen(
            agent, "first_camp", occupation, "first_household",
            gender=gender,
        ))
    world.citizens["c01"].x, world.citizens["c01"].y = 6, 5
    world.citizens["c02"].x, world.citizens["c02"].y = 8, 5
    world.chronicles = [
        "Two people awaken beside a river in a vast, untamed land.",
        "There are no kingdoms or towns here. Every shelter, tool and meal must be made or found.",
    ]
    return world, WorldEngine(world, seed=seed)
