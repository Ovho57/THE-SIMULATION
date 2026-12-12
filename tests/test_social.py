import unittest
from ai import CitizenAgent, SocialMind


class SocialMindTests(unittest.TestCase):
    def test_new_relationship_starts_neutral(self):
        mind = SocialMind()
        relation = mind.relationship("C002")
        self.assertEqual(relation.trust, 0.0)
        self.assertEqual(relation.familiarity, 0.0)

    def test_positive_interaction_increases_trust_and_familiarity(self):
        mind = SocialMind()
        relation = mind.record_interaction("C002", 1.0, world_time=5)
        self.assertGreater(relation.trust, 0.0)
        self.assertGreater(relation.familiarity, 0.0)
        self.assertEqual(relation.interactions, 1)

    def test_negative_interaction_reduces_trust(self):
        mind = SocialMind()
        relation = mind.record_interaction("C002", -1.0)
        self.assertLess(relation.trust, 0.0)

    def test_testimony_is_weighted_by_trust(self):
        mind = SocialMind()
        mind.record_interaction("C002", 1.0)
        trusted_weight = mind.weigh_testimony("C002", 0.8)
        mind.record_interaction("C003", -1.0)
        distrusted_weight = mind.weigh_testimony("C003", 0.8)
        self.assertGreater(trusted_weight, distrusted_weight)

    def test_citizens_keep_separate_relationship_records(self):
        a = CitizenAgent("C001", "Ama", 25)
        b = CitizenAgent("C002", "Kojo", 26)
        a.interact_with(b, 1.0, "helping with work", world_time=4)
        self.assertIn("C002", a.social.relationships)
        self.assertIn("C001", b.social.relationships)
        self.assertEqual(len(a.memory), 1)
        self.assertEqual(len(b.memory), 1)

    def test_citizen_can_consider_another_citizens_hypothesis(self):
        a = CitizenAgent("C001", "Ama", 25)
        b = CitizenAgent("C002", "Kojo", 26)
        a.propose_hypothesis("A strange pattern repeats")
        b.interact_with(a, 1.0, "research", world_time=7)
        weighted = b.hear_hypothesis(a, "A strange pattern repeats", 0.8)
        self.assertGreater(weighted, 0.0)
        self.assertIn("A strange pattern repeats", b.discovery.hypotheses)
        self.assertGreater(
            b.discovery.hypotheses["A strange pattern repeats"].confidence, 0.5
        )

    def test_self_interaction_is_rejected(self):
        a = CitizenAgent("C001", "Ama", 25)
        with self.assertRaises(ValueError):
            a.interact_with(a, 1.0, "self")

    def test_invalid_interaction_quality_is_rejected(self):
        mind = SocialMind()
        with self.assertRaises(ValueError):
            mind.record_interaction("C002", 2.0)


if __name__ == "__main__":
    unittest.main()
