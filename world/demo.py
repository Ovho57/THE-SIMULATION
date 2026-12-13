"""Run a small console preview of the medieval world."""
from world.scenario import create_founders_world


def main():
    world, engine = create_founders_world()
    print(f"{world.name} — Year {world.calendar.year}, {world.calendar.season}")
    print("\nMAP LEGEND: C settlement | . plains | ♣ forest | ^ hills | ▲ mountain | ~ river | = marsh | # road")
    print(world.map.render_ascii())
    print("\nSETTLEMENTS")
    for settlement in world.settlements.values():
        print(
            f"- {settlement.name} ({settlement.kind}): "
            f"population {settlement.population}, grain {settlement.stock(__import__('world.models', fromlist=['Resource']).Resource.GRAIN):.1f}"
        )
    print("\nFOUNDING CITIZENS")
    for citizen in world.citizens.values():
        print(f"- {citizen.agent.name}, {citizen.occupation} of {world.settlements[citizen.settlement_id].name}")
    print("\nAdvancing the world by 24 hours...")
    events = engine.tick(24)
    print(f"Date: Year {world.calendar.year}, Day {world.calendar.day}, {world.calendar.hour:02d}:00")
    for event in events:
        print(f"[{event.category}] {event.description}")


if __name__ == "__main__":
    main()
