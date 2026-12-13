import unittest

from ai.knowledge import KnowledgeStore, SharedClaim


class KnowledgeStoreTests(unittest.TestCase):
    def test_claim_is_not_automatically_certain(self):
        store = KnowledgeStore()
        claim = store.add_claim("c1", "Rain may come tomorrow", 0.7, "A")
        self.assertEqual(claim.confidence, 0.7)
        self.assertEqual(claim.source_ids, ("A",))

    def test_trusted_speaker_moves_confidence_more_than_distrusted_speaker(self):
        incoming = SharedClaim("c1", "A proposition", 0.9, 1, ("A",), 1)
        trusted = KnowledgeStore().receive(incoming, "A", 1.0, 2)
        distrusted = KnowledgeStore().receive(incoming, "A", -1.0, 2)
        self.assertGreater(trusted.confidence, distrusted.confidence)

    def test_same_speaker_cannot_be_counted_twice(self):
        incoming = SharedClaim("c1", "A proposition", 0.9, 1, ("A",), 1)
        store = KnowledgeStore()
        first = store.receive(incoming, "A", 0.5, 2)
        confidence = first.confidence
        second = store.receive(incoming, "A", 1.0, 3)
        self.assertIs(first, second)
        self.assertEqual(second.confidence, confidence)
        self.assertEqual(second.evidence_count, 1)

    def test_independent_speakers_can_contribute_separately(self):
        incoming = SharedClaim("c1", "A proposition", 0.8, 1, ("A",), 1)
        store = KnowledgeStore()
        store.receive(incoming, "A", 0.5, 2)
        result = store.receive(incoming, "B", 0.5, 3)
        self.assertEqual(result.evidence_count, 2)
        self.assertEqual(result.source_ids, ("A", "B"))

    def test_conflicting_proposition_under_same_id_is_rejected(self):
        store = KnowledgeStore()
        store.add_claim("c1", "Original", 0.5, "A")
        incoming = SharedClaim("c1", "Different", 0.8, 1, ("B",), 1)
        with self.assertRaises(ValueError):
            store.receive(incoming, "B", 0.5, 2)

    def test_invalid_values_are_rejected(self):
        with self.assertRaises(ValueError):
            SharedClaim("c1", "Claim", float("nan"))
        with self.assertRaises(ValueError):
            KnowledgeStore().receive(
                SharedClaim("c1", "Claim", 0.5), "A", 2.0
            )


    def test_relay_preserves_original_provenance_and_prevents_double_counting(self):
        original = SharedClaim("c1", "A proposition", 0.9, 1, ("A",), 1)
        middle = KnowledgeStore()
        middle.receive(original, "A", 0.5, 2)
        relayed = middle.get("c1")
        destination = KnowledgeStore()
        destination.receive(relayed, "B", 0.5, 3)
        confidence = destination.get("c1").confidence
        result = destination.receive(original, "A", 1.0, 4)
        self.assertEqual(result.confidence, confidence)
        self.assertEqual(result.source_ids, ("A", "B"))
        self.assertEqual(result.evidence_count, 2)


if __name__ == "__main__":
    unittest.main()
