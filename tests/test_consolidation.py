import unittest
from ai import ActionOption, CitizenAgent, MemoryEntry, MemoryConsolidator


class MemoryConsolidationTests(unittest.TestCase):
    def test_repeated_tag_becomes_theme(self):
        consolidator = MemoryConsolidator()
        entries = [
            MemoryEntry("A neighbour helped me", ("social", "help"), 0.4, 1),
            MemoryEntry("Another neighbour helped", ("social", "help"), 0.2, 4),
        ]
        themes = consolidator.consolidate(entries)
        self.assertIn("help", themes)
        self.assertEqual(themes["help"].episode_count, 2)
        self.assertEqual(themes["help"].last_world_time, 4)

    def test_single_low_salience_episode_is_not_consolidated(self):
        consolidator = MemoryConsolidator()
        themes = consolidator.consolidate([
            MemoryEntry("I saw a bird", ("observation",), 0.1, 1)
        ])
        self.assertNotIn("observation", themes)

    def test_single_high_salience_episode_is_retained(self):
        consolidator = MemoryConsolidator()
        themes = consolidator.consolidate([
            MemoryEntry("A major life event", ("important",), -0.9, 3)
        ])
        self.assertIn("important", themes)
        self.assertEqual(themes["important"].episode_count, 1)

    def test_theme_storage_is_bounded(self):
        consolidator = MemoryConsolidator(max_themes=2)
        entries = [
            MemoryEntry(f"Episode {i}", (f"tag{i}",), 0.2, i)
            for i in range(5)
        ]
        themes = consolidator.consolidate(entries)
        self.assertLessEqual(len(themes), 2)

    def test_consolidated_theme_can_influence_matching_action(self):
        citizen = CitizenAgent("C302", "Esi", 28)
        citizen.remember("A neighbour helped me", ("help",), 0.8, 1)
        citizen.remember("Another neighbour helped", ("help",), 0.6, 2)
        citizen.consolidate_memories()
        decision = citizen.decide([
            ActionOption("Ask neighbour", memory_tags=("help",)),
            __import__("ai").ActionOption("Wait"),
        ])
        self.assertEqual(decision.action.name, "Ask neighbour")
        self.assertTrue(any("past experience" in reason for reason in decision.reasoning))

    def test_consolidation_does_not_modify_episodic_memory(self):
        citizen = CitizenAgent("C301", "Kofi", 30)
        citizen.remember("A friend helped", ("help",), 0.5, 1)
        before = citizen.memory.recent(limit=10)
        citizen.consolidate_memories()
        self.assertEqual(citizen.memory.recent(limit=10), before)
        self.assertIn("memory_themes", citizen.status())


if __name__ == "__main__":
    unittest.main()
