"""Tests for persistent identity, history and identity-sensitive choices."""
import unittest
import tempfile
from pathlib import Path

from ai.agent import CitizenAgent
from ai.identity import CitizenBiography, IdentityProfile, LifeEvent
from ai.models import ActionOption
from world.scenario import create_founders_world
from world.persistence import load_world, save_world


class CitizenIdentityTests(unittest.TestCase):
    def test_biography_and_formative_background_are_retained(self):
        profile = IdentityProfile(CitizenBiography(
            "Willowmere", ("Sella Fen",), "Raised among weavers.",
            ("Learned the craft from family.",)
        ))
        self.assertEqual(profile.biography.birthplace, "Willowmere")
        self.assertEqual(profile.biography.family, ("Sella Fen",))

    def test_life_events_change_only_relevant_preferences(self):
        profile = IdentityProfile()
        profile.record_event(LifeEvent(
            "A neighbour helped during a difficult harvest.",
            ("community",), 12, 1.0, 1.0
        ))
        self.assertGreater(profile.preference("community"), 0)
        self.assertEqual(profile.preference("craft"), 0)
        self.assertIn("community", profile.interests)

    def test_negative_experience_reduces_related_preference(self):
        profile = IdentityProfile(preferences={"exploration": .4})
        profile.record_event(LifeEvent(
            "A difficult journey discouraged travel.", ("exploration",), 20, -1, .9
        ))
        self.assertLess(profile.preference("exploration"), .4)

    def test_history_is_bounded(self):
        profile = IdentityProfile(history_limit=2)
        for hour in range(4):
            profile.record_event(LifeEvent(f"Event {hour}", ("work",), hour))
        self.assertEqual(len(profile.history), 2)
        self.assertEqual(profile.history[0].description, "Event 2")

    def test_identity_changes_comparable_action_choice(self):
        agent = CitizenAgent("identity-test", "Test Citizen", 30)
        agent.identity.preferences["craft"] = 1.0
        actions = [
            ActionOption("Craft", identity_tags=("craft",)),
            ActionOption("Explore", identity_tags=("exploration",)),
        ]
        self.assertEqual(agent.decide(actions).action.name, "Craft")
        agent.identity.preferences["craft"] = -1.0
        agent.identity.preferences["exploration"] = 1.0
        self.assertEqual(agent.decide(actions).action.name, "Explore")

    def test_founders_have_distinct_profiles(self):
        world, _ = create_founders_world(seed=12)
        bram = world.citizens["c05"].agent
        nerys = world.citizens["c08"].agent
        self.assertNotEqual(bram.identity.values, nerys.identity.values)
        self.assertIn("cultivation", bram.identity.values)
        self.assertIn("knowledge", nerys.identity.values)

    def test_outcomes_are_added_to_personal_history(self):
        agent = CitizenAgent("history-test", "Test Citizen", 30)
        agent.record_outcome("Work", "A useful day", 9, .8, ("work",))
        self.assertTrue(any("Attempted Work" in event.description
                            for event in agent.identity.history))

    def test_identity_survives_world_save_and_load(self):
        world, engine = create_founders_world(seed=44)
        citizen = world.citizens["c05"].agent
        citizen.lexicon.learn("harvest", "gathering ripe crops", "The harvest is ready.", "c08", .8)
        citizen.identity.record_event(LifeEvent(
            "A successful harvest strengthened confidence in cultivation.",
            ("cultivation",), 40, .9, .9
        ))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "identity-save.json"
            save_world(world, engine, path)
            loaded_world, loaded_engine = load_world(path)
        restored = loaded_world.citizens["c05"].agent.identity
        restored_lexicon = loaded_world.citizens["c05"].agent.lexicon
        self.assertEqual(restored.biography, citizen.identity.biography)
        self.assertEqual(restored.values, citizen.identity.values)
        self.assertEqual(restored.preferences, citizen.identity.preferences)
        self.assertEqual(restored.history, citizen.identity.history)
        self.assertEqual(restored_lexicon.meaning_of("harvest"), "gathering ripe crops")
        self.assertIn("willowmere", loaded_engine.communication.communities)
        self.assertEqual(loaded_engine.communication.citizen_communities["c05"], "willowmere")

    def test_identity_status_is_inspectable(self):
        status = IdentityProfile().status()
        self.assertEqual(status["history_count"], 0)
        self.assertIn("birthplace", status)


if __name__ == "__main__":
    unittest.main()
