"""Turn repeated or highly significant episodes into compact memory themes.

Themes are retrieval aids, not objective facts or guaranteed conclusions.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class MemoryTheme:
    tag: str
    episode_count: int
    average_emotional_weight: float
    last_world_time: int
    representative_memories: tuple[str, ...]


class MemoryConsolidator:
    """Build bounded, explainable themes from a citizen's episodic memories."""

    def __init__(self, minimum_repetitions: int = 2,
                 high_salience_threshold: float = 0.75,
                 max_themes: int = 40,
                 examples_per_theme: int = 3):
        if minimum_repetitions < 2:
            raise ValueError("Minimum repetitions must be at least 2.")
        if not 0 <= high_salience_threshold <= 1:
            raise ValueError("Salience threshold must be between 0 and 1.")
        if max_themes < 1 or examples_per_theme < 1:
            raise ValueError("Theme and example limits must be positive.")
        self.minimum_repetitions = minimum_repetitions
        self.high_salience_threshold = high_salience_threshold
        self.max_themes = max_themes
        self.examples_per_theme = examples_per_theme
        self.themes: dict[str, MemoryTheme] = {}

    def consolidate(self, entries) -> dict[str, MemoryTheme]:
        """Rebuild themes from current episodic memory without inventing meaning."""
        grouped: dict[str, list] = {}
        for entry in entries:
            for tag in set(entry.tags):
                if tag.strip():
                    grouped.setdefault(tag, []).append(entry)

        ranked = []
        for tag, episodes in grouped.items():
            episodes.sort(key=lambda item: item.world_time)
            average_emotion = sum(item.emotional_weight for item in episodes) / len(episodes)
            salient = max((abs(item.emotional_weight) for item in episodes), default=0.0)
            if len(episodes) < self.minimum_repetitions and salient < self.high_salience_threshold:
                continue
            theme = MemoryTheme(
                tag=tag,
                episode_count=len(episodes),
                average_emotional_weight=average_emotion,
                last_world_time=max(item.world_time for item in episodes),
                representative_memories=tuple(
                    item.description for item in episodes[-self.examples_per_theme:]
                ),
            )
            ranked.append((len(episodes), salient, theme.last_world_time, tag, theme))

        ranked.sort(key=lambda item: (item[0], item[1], item[2], item[3]), reverse=True)
        self.themes = {item[3]: item[4] for item in ranked[:self.max_themes]}
        return dict(self.themes)

    def status(self) -> dict:
        return {
            tag: {
                "episode_count": theme.episode_count,
                "average_emotional_weight": round(theme.average_emotional_weight, 3),
                "last_world_time": theme.last_world_time,
                "representative_memories": list(theme.representative_memories),
            }
            for tag, theme in self.themes.items()
        }
