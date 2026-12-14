"""Persistent biography, values, preferences and lived history for a citizen."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class CitizenBiography:
    birthplace: str = "The Vale of Alder"
    family: tuple[str, ...] = ()
    upbringing: str = "Raised among the people of the Vale."
    formative_events: tuple[str, ...] = ()

    def __post_init__(self):
        if not self.birthplace.strip() or not self.upbringing.strip():
            raise ValueError("Biography birthplace and upbringing are required.")
        if any(not item.strip() for item in self.family + self.formative_events):
            raise ValueError("Biography entries cannot be empty.")


@dataclass(frozen=True)
class LifeEvent:
    description: str
    tags: tuple[str, ...] = ()
    world_time: int = 0
    valence: float = 0.0
    importance: float = 0.5

    def __post_init__(self):
        if not self.description.strip():
            raise ValueError("Life event description cannot be empty.")
        if self.world_time < 0 or not -1 <= self.valence <= 1:
            raise ValueError("Invalid life event time or valence.")
        if not 0 <= self.importance <= 1:
            raise ValueError("Life event importance must be between 0 and 1.")


@dataclass
class IdentityProfile:
    """A citizen's authored background plus slowly changing personal tendencies."""
    biography: CitizenBiography = field(default_factory=CitizenBiography)
    values: dict[str, float] = field(default_factory=dict)
    preferences: dict[str, float] = field(default_factory=dict)
    interests: set[str] = field(default_factory=set)
    history: list[LifeEvent] = field(default_factory=list)
    history_limit: int = 100
    current_world_time: int = 0

    def __post_init__(self):
        if self.history_limit < 1 or self.current_world_time < 0:
            raise ValueError("History limit must be positive and world time non-negative.")
        for tag, value in self.values.items():
            if not tag.strip() or not 0 <= value <= 1:
                raise ValueError("Values need non-empty tags and scores from 0 to 1.")
        for tag, value in self.preferences.items():
            if not tag.strip() or not -1 <= value <= 1:
                raise ValueError("Preferences need non-empty tags and scores from -1 to 1.")
        if any(not item.strip() for item in self.interests):
            raise ValueError("Interests cannot be empty.")

    def record_event(self, event: LifeEvent) -> None:
        """Append an episode and gently update only the tags it concerns."""
        self.history.append(event)
        self.current_world_time = max(self.current_world_time, event.world_time)
        if len(self.history) > self.history_limit:
            del self.history[:-self.history_limit]
        adjustment = event.valence * event.importance * 0.08
        for tag in event.tags:
            current = self.preferences.get(tag, 0.0)
            self.preferences[tag] = max(-1.0, min(1.0, current + adjustment))
            if event.importance >= 0.65:
                self.interests.add(tag)
            if tag in self.values:
                self.values[tag] = max(0.0, min(1.0, self.values[tag] + adjustment * 0.2))

    def relevant_history(self, tags, world_time: int | None = None,
                         limit: int = 3) -> tuple[LifeEvent, ...]:
        """Recall matching past episodes, prioritising relevance, importance and recency.

        This is an associative retrieval rule, not proof that the past event
        explains the present one.
        """
        if limit < 0:
            raise ValueError("History limit cannot be negative.")
        now = self.current_world_time if world_time is None else world_time
        if now < 0:
            raise ValueError("World time cannot be negative.")
        requested = set(tags)
        if not requested or limit == 0:
            return ()
        ranked = []
        for index, event in enumerate(self.history):
            overlap = len(requested.intersection(event.tags))
            if overlap == 0 or event.world_time > now:
                continue
            age = now - event.world_time
            recency = 1.0 / (1.0 + age / 720.0)
            relevance = min(1.0, overlap / len(requested))
            strength = relevance * recency * (0.25 + 0.75 * event.importance)
            ranked.append((strength, index, event))
        ranked.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return tuple(item[2] for item in ranked[:limit])

    def history_influence(self, tags, world_time: int | None = None) -> float:
        """Return a bounded valence signal from relevant personal episodes."""
        events = self.relevant_history(tags, world_time, limit=5)
        if not events:
            return 0.0
        weighted = sum(
            event.valence * event.importance
            / (1.0 + max(0, (self.current_world_time if world_time is None else world_time)
                         - event.world_time) / 720.0)
            for event in events
        )
        return max(-1.0, min(1.0, weighted / max(1, len(events))))

    def preference(self, tag: str) -> float:
        return self.preferences.get(tag, 0.0)

    def value(self, tag: str) -> float:
        return self.values.get(tag, 0.5)

    def status(self) -> dict:
        return {
            "birthplace": self.biography.birthplace,
            "family": list(self.biography.family),
            "upbringing": self.biography.upbringing,
            "formative_events": list(self.biography.formative_events),
            "values": dict(self.values),
            "preferences": dict(self.preferences),
            "interests": sorted(self.interests),
            "history_count": len(self.history),
            "current_world_time": self.current_world_time,
            "recent_history": [event.description for event in self.history[-5:]],
        }
