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

    def test_citizen_cannot_message_self(self):
        citizen = CitizenAgent("A", "Ama", 25)
        with self.assertRaises(ValueError):
            CommunicationSystem().send(citizen, citizen, MeaningFrame(Intent.GREETING), 1)


if __name__ == "__main__":
    unittest.main()
