import unittest

from ai import ActionOption, AttentionSystem, CitizenAgent, Goal, NeedState, NeedType, PerceivedEvent


class AttentionSystemTests(unittest.TestCase):
    def test_attention_prefers_events_related_to_active_goals(self):
        attention = AttentionSystem()
        goals = (Goal("Find food", ("food",), 0.9),)
        unrelated = attention.attend(
            PerceivedEvent("A distant sound", ("sound",), 0.7), goals, world_time=1
        )
        relevant = attention.attend(
            PerceivedEvent("Food found nearby", ("food",), 0.7), goals, world_time=1
        )
        self.assertGreater(relevant.salience, unrelated.salience)

    def test_unmet_need_increases_relevant_attention(self):
        attention = AttentionSystem()
        needs = NeedState()
        needs.change(NeedType.FOOD, -60)
        urgent = attention.attend(
            PerceivedEvent("Food is available", ("food",), 0.5), needs=needs, world_time=2
        )
        satisfied = AttentionSystem().attend(
            PerceivedEvent("Food is available", ("food",), 0.5), needs=NeedState(), world_time=2
        )
        self.assertGreater(urgent.salience, satisfied.salience)

    def test_attention_decays_with_time(self):
        attention = AttentionSystem(decay_hours=10)
        attention.attend(PerceivedEvent("A loud sound", ("sound",), 1.0), world_time=0)
        fresh = attention.status(0)["focus"][0]["salience"]
        old = attention.status(20)["focus"][0]["salience"]
        self.assertLess(old, fresh)

    def test_attention_capacity_is_bounded(self):
        attention = AttentionSystem(capacity=2)
        for index in range(5):
            attention.attend(
                PerceivedEvent(f"Event {index}", (f"tag{index}",), 0.5),
                world_time=index,
            )
        self.assertEqual(len(attention._focus), 2)

    def test_perceived_focus_guides_personal_memory_retrieval(self):
        citizen = CitizenAgent("ATT-1", "Aren", 20)
        citizen.perceive(
            PerceivedEvent("A neighbour offered help", ("friend_help",), 1.0),
            world_time=5,
        )
        decision = citizen.decide([
            ActionOption("Ask neighbour", memory_tags=("friend_help",)),
            ActionOption("Search alone"),
        ])
        self.assertTrue(any("past experience" in reason for reason in decision.reasoning))
        self.assertEqual(citizen.status()["attention"]["active_count"], 1)


if __name__ == "__main__":
    unittest.main()
