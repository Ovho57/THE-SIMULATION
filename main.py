"""Entry point for THE SIMULATION."""

import time

from config import MAX_STARTER_TICKS, PROJECT_NAME, TICK_DURATION_SECONDS
from engine.simulation import Simulation


def main():
    simulation = Simulation()

    print(PROJECT_NAME)
    print("=" * len(PROJECT_NAME))

    simulation.start()

    try:
        for _ in range(MAX_STARTER_TICKS):
            simulation.tick()
            time.sleep(TICK_DURATION_SECONDS)
    except KeyboardInterrupt:
        print("\nStopping simulation...")
    finally:
        simulation.stop()


if __name__ == "__main__":
    main()
