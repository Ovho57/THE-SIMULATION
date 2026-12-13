"""Run a live console preview of the medieval world."""
import argparse
import time

from world.models import Resource
from world.scenario import create_founders_world


def run_live_preview(engine, hours: int = 24, delay: float = 0.15):
    """Advance one hour at a time and print events as soon as they occur."""
    if hours < 1:
        raise ValueError("Preview must run for at least one hour.")
    if delay < 0:
        raise ValueError("Delay cannot be negative.")

    observed_events = []
    for _ in range(hours):
        events = engine.tick(1)
        observed_events.extend(events)
        calendar = engine.world.calendar
        print(
            f"\n[Y{calendar.year} · Day {calendar.day} · {calendar.hour:02d}:00]",
            flush=True,
        )
        if events:
            for event in events:
                print(f"  [{event.category.upper()}] {event.description}", flush=True)
        else:
            print("  The hour passes quietly.", flush=True)
        if delay:
            time.sleep(delay)
    return tuple(observed_events)


def main():
    parser = argparse.ArgumentParser(description="Live preview of The Vale of Alder")
    parser.add_argument("--hours", type=int, default=24, help="Simulation hours to run (default: 24)")
    parser.add_argument("--delay", type=float, default=0.15, help="Seconds between hours (default: 0.15; use 0 for fastest)")
    args = parser.parse_args()

    world, engine = create_founders_world()
    print(f"{world.name} — Year {world.calendar.year}, {world.calendar.season}")
    print("\nMAP LEGEND: C settlement | . plains | ♣ forest | ^ hills | ▲ mountain | ~ river | = marsh | # road")
    print(world.map.render_ascii())
    print("\nSETTLEMENTS")
    for settlement in world.settlements.values():
        print(
            f"- {settlement.name} ({settlement.kind}): "
            f"population {settlement.population}, "
            f"grain {settlement.stock(Resource.GRAIN):.1f}"
        )
    print("\nFOUNDING CITIZENS")
    for citizen in world.citizens.values():
        settlement = world.settlements[citizen.settlement_id]
        print(f"- {citizen.agent.name}, {citizen.occupation} of {settlement.name}")

    print(f"\nLIVE CHRONICLE — advancing {args.hours} hours (Ctrl+C to stop)", flush=True)
    try:
        events = run_live_preview(engine, args.hours, args.delay)
    except KeyboardInterrupt:
        print("\nPreview stopped by observer.", flush=True)
        return
    print(f"\nPreview complete. {len(events)} events recorded.")


if __name__ == "__main__":
    main()
