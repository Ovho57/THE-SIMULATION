import unittest

from ai import ActionOption, CitizenAgent, IdentityProfile, LifeEvent, NeedState, Personality
from ai.decision import score_action
from ai.models import EmotionState


class AutobiographicalContinuityTests(unittest.TestCase):
    def test_recall_prefers_relevant_and_recent_episodes(self):
        identity = IdentityProfile()
        identity.record_event(LifeEvent(
            "A trusted companion helped during a storm",
            ("friendship", "storm"), 10, 0.9, 0.5,
        ))
        identity.record_event(LifeEvent(
            "A stranger mentioned a market",
            ("market",), 19, 0.1, 0.5,
        ))
        identity.record_event(LifeEvent(
            "A friend ignored an earlier request",
            ("friendship",), 18, -0.4, 0.7,
        ))
        recalled = identity.relevant_history(("friendship",), world_time=20, limit=2)
        self.assertEqual(len(recalled), 2)
        self.assertEqual(recalled[0].description, "A friend ignored an earlier request")

    def test_future_events_are_not_recalled_before_their_time(self):
        identity = IdentityProfile()
        identity.record_event(LifeEvent("Future event", ("work",), 30, 1.0, 1.0))
        self.assertEqual(identity.relevant_history(("work",), world_time=20), ())

    def test_autobiographical_valence_changes_action_score(self):
        action = ActionOption(
            "Visit neighbour", memory_tags=("social",),
            identity_tags=("friendship",),
        )
        positive = IdentityProfile()
        negative = IdentityProfile()
        positive.record_event(LifeEvent(
            "A neighbour helped me", ("friendship", "social"), 10, 1.0, 1.0
        ))
        negative.record_event(LifeEvent(
            "A neighbour betrayed my trust", ("friendship", "social"), 10, -1.0, 1.0
        ))
        args = (action, NeedState(), Personality(), (), EmotionState())
        positive_score = score_action(*args, identity=positive)[0]
        negative_score = score_action(*args, identity=negative)[0]
        self.assertGreater(positive_score, negative_score)

    def test_new_perception_retrieves_matching_personal_episode(self):
        citizen = CitizenAgent("CONT1", "Aren", 20)
        citizen.identity.record_event(LifeEvent(
            "A friend shared food during a difficult day",
            ("friendship", "food"), 5, 0.8, 0.9,
        ))
        citizen.perceive(
            __import__("ai").PerceivedEvent(
                "A neighbour offers food", ("friendship", "food"), 0.8
            ),
            world_time=8,
        )
        associations = [
            entry for entry in citizen.memory.recent(5)
            if entry.outcome == "autobiographical_association"
        ]
        self.assertEqual(len(associations), 1)
        self.assertIn("shared food", associations[0].description)

    def test_social_history_changes_future_testimony_weight(self):
        speaker = CitizenAgent("CONT2", "Ena", 20)
        trusted_listener = CitizenAgent("CONT3", "Aren", 20)
        cautious_listener = CitizenAgent("CONT4", "Mina", 20)
        speaker.add_belief("The northern path is safe", 0.9)
        trusted_listener.social.record_interaction(speaker.citizen_id, 0.9)
        cautious_listener.social.record_interaction(speaker.citizen_id, -0.9)
        trusted = trusted_listener.hear_belief(speaker, "The northern path is safe")
        cautious = cautious_listener.hear_belief(speaker, "The northern path is safe")
        self.assertGreater(trusted.confidence, cautious.confidence)


if __name__ == "__main__":
    unittest.main()
