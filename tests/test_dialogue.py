import unittest

from ai.dialogue import DialogueManager
from ai.language import Intent, MeaningFrame


class DialogueManagerTests(unittest.TestCase):
    def test_greeting_receives_greeting(self):
        dialogue = DialogueManager()
        first = dialogue.speak("A", "B", MeaningFrame(Intent.GREETING), 1)
        reply = dialogue.receive("B", first, 2)
        self.assertEqual(reply.speaker_id, "B")
        self.assertEqual(reply.listener_id, "A")
        self.assertEqual(reply.meaning.intent, Intent.GREETING)
        self.assertEqual(len(dialogue.history), 2)

    def test_claim_prompts_for_reason(self):
        dialogue = DialogueManager()
        message = dialogue.speak(
            "A", "B", MeaningFrame(Intent.CLAIM, detail="I think the bridge is unsafe."), 1
        )
        reply = dialogue.receive("B", message, 2)
        self.assertEqual(reply.meaning.intent, Intent.QUESTION)
        self.assertIn("what makes you think", reply.text.lower())

    def test_history_is_bounded(self):
        dialogue = DialogueManager(max_history=2)
        for tick in range(4):
            dialogue.speak("A", "B", MeaningFrame(Intent.GREETING), tick)
        self.assertEqual(len(dialogue.history), 2)


if __name__ == "__main__":
    unittest.main()
