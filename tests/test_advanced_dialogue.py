import unittest

from ai import CitizenAgent, CommunicationSystem, Intent, MeaningFrame
from ai.language import LanguageStyle
from ai.models import MemoryEntry, Personality


class AdvancedCommunicationTests(unittest.TestCase):
    def test_personality_changes_automatic_speaking_style(self):
        warm = CitizenAgent("warm", "Warm", 30,
                            personality=Personality(empathy=.95, sociability=.95))
        reserved = CitizenAgent("reserved", "Reserved", 30,
                                personality=Personality(empathy=.1, sociability=.1))
        listener = CitizenAgent("listener", "Listener", 30)
        system = CommunicationSystem()
        warm_style = system._style_for(warm, listener)
        reserved_style = system._style_for(reserved, listener)
        self.assertGreater(warm_style.warmth, reserved_style.warmth)

    def test_relationship_trust_influences_warmth(self):
        speaker = CitizenAgent("A", "Ama", 25)
        listener = CitizenAgent("B", "Kojo", 26)
        system = CommunicationSystem()
        before = system._style_for(speaker, listener).warmth
        speaker.social.record_interaction("B", 1.0, 1)
        after = system._style_for(speaker, listener).warmth
        self.assertGreater(after, before)

    def test_question_can_be_answered_from_relevant_personal_memory(self):
        speaker = CitizenAgent("A", "Ama", 25)
        listener = CitizenAgent("B", "Kojo", 26)
        listener.remember(MemoryEntry(
            "I travelled to Thornford and saw the old bridge.",
            ("travel", "bridge"), .3, 12, "travel"
        ))
        system = CommunicationSystem()
        question, _ = system.send(
            speaker, listener, MeaningFrame(Intent.QUESTION, topic="the bridge"), 13
        )
        reply, _ = system.reply(listener, question, speaker, 14)
        self.assertEqual(reply.meaning.intent, Intent.CLAIM)
        self.assertIn("Thornford", reply.text)

    def test_unrelated_question_does_not_invent_a_memory_answer(self):
        speaker = CitizenAgent("A", "Ama", 25)
        listener = CitizenAgent("B", "Kojo", 26)
        listener.remember(MemoryEntry("I visited the old bridge.", ("bridge",), .2, 2))
        system = CommunicationSystem()
        question, _ = system.send(
            speaker, listener, MeaningFrame(Intent.QUESTION, topic="the harvest"), 3
        )
        reply, _ = system.reply(listener, question, speaker, 4)
        self.assertNotIn("I remember this:", reply.text)

    def test_explicit_style_is_respected(self):
        speaker = CitizenAgent("A", "Ama", 25)
        listener = CitizenAgent("B", "Kojo", 26)
        system = CommunicationSystem()
        utterance, _ = system.send(
            speaker, listener, MeaningFrame(Intent.QUESTION, topic="the harvest"), 1,
            LanguageStyle(directness=.1),
        )
        self.assertIn("Would you tell me", utterance.text)


if __name__ == "__main__":
    unittest.main()
