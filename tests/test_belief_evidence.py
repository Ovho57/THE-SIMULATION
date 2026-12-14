import unittest

from ai import Belief, BeliefEvidence, CitizenAgent


class BeliefEvidenceTests(unittest.TestCase):
    def test_reliable_evidence_changes_confidence_more_than_unreliable_evidence(self):
        reliable = Belief("The river is safe")
        unreliable = Belief("The river is safe")
        reliable.update(1.0, reliability=1.0, source="observation")
        unreliable.update(1.0, reliability=0.2, source="rumour")
        self.assertGreater(reliable.confidence, unreliable.confidence)

    def test_zero_reliability_records_but_does_not_change_confidence(self):
        belief = Belief("The path is clear")
        belief.update(1.0, reliability=0.0, source="unknown", description="Unverified report")
        self.assertEqual(belief.confidence, 0.5)
        self.assertEqual(belief.evidence_count, 1)
        self.assertEqual(belief.evidence_history[0].reliability, 0.0)

    def test_contradictory_evidence_can_reduce_confidence(self):
        belief = Belief("A neighbour keeps promises", 0.85)
        belief.update(-1.0, reliability=1.0, source="observation")
        self.assertLess(belief.confidence, 0.85)

    def test_evidence_records_source_description_and_time(self):
        evidence = BeliefEvidence(-0.8, 0.7, "witness:C2", "Witness contradicted the claim", 14)
        self.assertEqual(evidence.source, "witness:C2")
        self.assertEqual(evidence.world_time, 14)
        with self.assertRaises(ValueError):
            BeliefEvidence(0.2, 1.5, "source", "invalid reliability", 0)

    def test_agent_belief_revision_is_remembered_and_explained(self):
        citizen = CitizenAgent("B1", "Aren", 20)
        citizen.add_belief("The eastern path is safe", 0.7)
        revised = citizen.update_belief(
            "The eastern path is safe", -0.9, reliability=0.8,
            source="direct_observation", description="Found a blocked path", world_time=11,
        )
        self.assertLess(revised.confidence, 0.7)
        details = citizen.status()["belief_details"]["The eastern path is safe"]
        self.assertEqual(details["evidence_count"], 1)
        self.assertEqual(details["evidence"][0]["world_time"], 11)
        self.assertTrue(any(
            item.outcome == "belief_revision"
            for item in citizen.memory.recent(10)
        ))

    def test_social_testimony_is_discounted_by_relationship_trust(self):
        speaker = CitizenAgent("B2", "Ena", 20)
        listener_trusting = CitizenAgent("B3", "Aren", 20)
        listener_sceptical = CitizenAgent("B4", "Kofi", 20)
        speaker.add_belief("The spring is clean", 0.95)
        listener_trusting.social.record_interaction(speaker.citizen_id, 0.9)
        listener_sceptical.social.record_interaction(speaker.citizen_id, -0.9)
        trusting = listener_trusting.hear_belief(speaker, "The spring is clean", 4)
        sceptical = listener_sceptical.hear_belief(speaker, "The spring is clean", 4)
        self.assertGreater(trusting.confidence, sceptical.confidence)
        self.assertTrue(trusting.evidence_history[0].source.startswith("testimony:"))

    def test_confidence_is_not_forced_to_match_world_truth(self):
        citizen = CitizenAgent("B5", "Mina", 20)
        belief = citizen.add_belief("The mountain is hollow", 0.8)
        # No objective world-truth oracle is consulted by the belief system.
        self.assertEqual(belief.confidence, 0.8)
        self.assertEqual(belief.evidence_count, 0)


if __name__ == "__main__":
    unittest.main()
