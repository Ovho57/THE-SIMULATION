import unittest
from ai import ActionOption, CitizenAgent, Metacognition, SelfModel


class SelfModelTests(unittest.TestCase):
    def test_competence_updates_from_experience(self):
        model = SelfModel()
        first = model.update_competence("helping", 1.0)
        self.assertGreater(first, 0.5)
        self.assertLessEqual(first, 1.0)

    def test_autobiographical_memory_is_bounded(self):
        model = SelfModel()
        for i in range(60):
            model.add_note(f"Experience {i}")
        self.assertEqual(len(model.autobiographical_notes), 50)
        self.assertEqual(model.autobiographical_notes[-1], "Experience 59")

    def test_metacognition_tracks_reflections(self):
        mind = Metacognition()
        mind.reflect("Ask for help", "Helped me", "Asking can be useful", 0.7)
        self.assertEqual(len(mind.reflections), 1)
        self.assertLess(mind.uncertainty, 0.5)

    def test_negative_outcome_increases_uncertainty(self):
        mind = Metacognition()
        mind.reflect("Take a risk", "The plan failed", "Check assumptions", 0.6)
        self.assertGreater(mind.uncertainty, 0.5)

    def test_agent_integrates_reflection_and_self_model(self):
        citizen = CitizenAgent("C101", "Ama", 25)
        citizen.decide([ActionOption("Wait")])
        citizen.record_outcome("Wait", "Nothing improved", emotional_weight=-0.5)
        self.assertIn("Wait", citizen.self_model.competence)
        self.assertEqual(len(citizen.metacognition.reflections), 1)
        self.assertIn("self_model", citizen.status())
        self.assertIn("metacognition", citizen.status())


if __name__ == "__main__":
    unittest.main()
