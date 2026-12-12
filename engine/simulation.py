"""Core world clock and simulation lifecycle."""


class Simulation:
    """Coordinates the simulation lifecycle and world time."""

    def __init__(self):
        self.running = False
        self.world_time = 0
        self.population = []

    def start(self):
        """Start the simulation."""
        self.running = True
        print("Initializing world...")
        print("Simulation started.")

    def tick(self):
        """Advance simulated time by one tick."""
        if not self.running:
            raise RuntimeError("Cannot advance a stopped simulation.")

        self.world_time += 1
        print(f"World time: {self.world_time}")

    def stop(self):
        """Stop the simulation."""
        self.running = False
        print("Simulation stopped.")
