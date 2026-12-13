import unittest

from ai import CitizenAgent


class CitizenKnowledgeIntegrationTests(unittest.TestCase):
    def test_claim_moves_between_citizens_using_listener_trust(self):
        speaker = CitizenAgent("A", "Ama", 25)
        listener = CitizenAgent("B", "Kojo", 26)
        speaker.add_shared_claim("weather-1", "Rain may arrive", 0.9, 1)
        listener.social.record_interaction("A", 1.0, 2)
        received = speaker.share_claim(listener, "weather-1", 3)
        self.assertGreater(received.confidence, 0.5)
        self.assertIn("A", received.source_ids)
        self.assertIn("weather-1", listener.status()["knowledge"])

    def test_repeating_same_claim_from_same_citizen_does_not_amplify_it(self):
        speaker = CitizenAgent("A", "Ama", 25)
        listener = CitizenAgent("B", "Kojo", 26)
        speaker.add_shared_claim("claim-1", "A report", 0.9)
        first = speaker.share_claim(listener, "claim-1", 1)
        confidence = first.confidence
        second = speaker.share_claim(listener, "claim-1", 2)
        self.assertEqual(second.confidence, confidence)
        self.assertEqual(second.evidence_count, 1)

    def test_listener_trust_is_personal_and_directional(self):
        speaker = CitizenAgent("A", "Ama", 25)
        trusted = CitizenAgent("B", "Kojo", 26)
        wary = CitizenAgent("C", "Esi", 27)
        speaker.add_shared_claim("claim-2", "A report", 0.9)
        trusted.social.record_interaction("A", 1.0)
        wary.social.record_interaction("A", -1.0)
        trusted_result = speaker.share_claim(trusted, "claim-2")
        wary_result = speaker.share_claim(wary, "claim-2")
        self.assertGreater(trusted_result.confidence, wary_result.confidence)


if __name__ == "__main__":
    unittest.main()
