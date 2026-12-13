import unittest

from ai import CitizenAgent, CommunicationSystem, Intent, MeaningFrame


class CommunicationSystemTests(unittest.TestCase):
    def test_message_creates_overhead_bubble_and_memories(self):
        sender = CitizenAgent("A", "Ama", 25)
        receiver = CitizenAgent("B", "Kojo", 26)
        communication = CommunicationSystem()
        message, bubble = communication.send(
            sender, receiver, MeaningFrame(Intent.GREETING), 1
        )
        self.assertEqual(bubble.citizen_id, "A")
        self.assertEqual(bubble.text, message.text)
        self.assertIn("sent_message", sender.memory.recent(1)[0].tags)
        self.assertIn("received_message", receiver.memory.recent(1)[0].tags)

    def test_reply_appears_above_listener(self):
        sender = CitizenAgent("A", "Ama", 25)
        listener = CitizenAgent("B", "Kojo", 26)
        communication = CommunicationSystem()
        original, _ = communication.send(
            sender, listener, MeaningFrame(Intent.GREETING), 1
        )
        reply, bubble = communication.reply(listener, original, sender, 2)
        self.assertEqual(reply.speaker_id, "B")
        self.assertEqual(bubble.citizen_id, "B")
        self.assertEqual(len(communication.dialogue.history), 2)

    def test_word_teaching_builds_a_private_lexicon_and_memory(self):
        teacher = CitizenAgent("teacher", "Ama", 25)
        learner = CitizenAgent("learner", "Kojo", 26)
        system = CommunicationSystem()
        learned = system.teach_word(
            teacher, learner, "hearth", "the central home fire",
            "We gather beside the hearth.", 8, confidence=.8
        )
        self.assertTrue(learner.lexicon.understands("hearth"))
        self.assertEqual(learned.teacher_id, "teacher")
        self.assertIn("learning", learner.memory.recent(1)[0].tags)

    def test_community_dialect_is_used_and_understood_in_conversation(self):
        speaker = CitizenAgent("A", "Ama", 25)
        listener = CitizenAgent("B", "Kojo", 26)
        system = CommunicationSystem()
        community = system.register_community("alderkeep")
        community.add_expression("Hi there.", "Well met.")
        system.register_citizen("A", "alderkeep")
        system.register_citizen("B", "alderkeep")
        opening, bubble = system.send(
            speaker, listener, MeaningFrame(Intent.GREETING), 1
        )
        self.assertEqual(opening.text, "Well met.")
        reply, _ = system.reply(listener, opening, speaker, 2)
        self.assertEqual(reply.meaning.intent, Intent.GREETING)
        self.assertEqual(len(system.dialogue.history), 2)

    def test_citizen_cannot_message_self(self):
        citizen = CitizenAgent("A", "Ama", 25)
        with self.assertRaises(ValueError):
            CommunicationSystem().send(citizen, citizen, MeaningFrame(Intent.GREETING), 1)


if __name__ == "__main__":
    unittest.main()
