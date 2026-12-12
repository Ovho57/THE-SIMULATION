import unittest
from ai import CitizenAgent, DiscoveryMind


class DiscoveryMindTests(unittest.TestCase):
    def test_normal_variation_is_not_an_anomaly(self):
        mind = DiscoveryMind()
        result = mind.observe("Daily temperature", 21.0, 20.0, 2.0)
        self.assertIsNone(result)
        self.assertEqual(len(mind.observations), 0)

    def test_large_deviation_is_recorded(self):
        mind = DiscoveryMind()
        result = mind.observe("Unexpected signal", 35.0, 20.0, 2.0, world_time=8)
        self.assertIsNotNone(result)
        self.assertEqual(result.world_time, 8)
        self.assertEqual(len(mind.observations), 1)

    def test_observation_capacity_is_bounded(self):
        mind = DiscoveryMind(max_observations=2)
        for value in (10.0, 20.0, 30.0):
            mind.observe("Repeated test", value, 0.0, 1.0)
        self.assertEqual(len(mind.observations), 2)

    def test_hypothesis_changes_with_evidence(self):
        mind = DiscoveryMind()
        hypothesis = mind.add_hypothesis("Events follow a hidden pattern")
        mind.evaluate_hypothesis("Events follow a hidden pattern", 1.0)
        self.assertGreater(hypothesis.confidence, 0.5)
        self.assertEqual(hypothesis.supporting_evidence, 1)

    def test_contradictory_evidence_is_counted(self):
        mind = DiscoveryMind()
        mind.evaluate_hypothesis("A pattern exists", -1.0)
        item = mind.hypotheses["A pattern exists"]
        self.assertEqual(item.contradicting_evidence, 1)
        self.assertLess(item.confidence, 0.5)

    def test_agent_remembers_anomaly_and_can_form_hypothesis(self):
        agent = CitizenAgent("C001", "David", 24)
        event = agent.observe_anomaly("A clock repeated the same minute",
                                      60.0, 0.0, 1.0, world_time=12)
        self.assertIsNotNone(event)
        self.assertEqual(len(agent.memory), 1)
        agent.propose_hypothesis("Time may not be consistent")
        agent.evaluate_hypothesis("Time may not be consistent", 0.8)
        self.assertGreater(agent.discovery.hypotheses[
            "Time may not be consistent"].confidence, 0.5)


if __name__ == "__main__":
    unittest.main()
