import unittest

from ai.language import Intent, LanguageEngine, LanguageStyle, MeaningFrame


class LanguageEngineTests(unittest.TestCase):
    def setUp(self):
        self.engine = LanguageEngine()

    def test_generates_question(self):
        self.assertEqual(
            self.engine.generate(MeaningFrame(Intent.QUESTION, topic="the harvest")),
            "What do you think about the harvest?",
        )

    def test_style_changes_expression(self):
        text = self.engine.generate(
            MeaningFrame(Intent.GREETING),
            LanguageStyle(formality=0.9),
        )
        self.assertIn(text, ("Good day.", "Hello. It is good to see you."))

    def test_interprets_common_intents(self):
        cases = {
            "Hi there!": Intent.GREETING,
            "Thank you": Intent.THANKS,
            "Could you help me?": Intent.REQUEST,
            "What happened yesterday?": Intent.QUESTION,
            "I think the river is rising.": Intent.CLAIM,
            "I feel worried.": Intent.FEELING,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(self.engine.interpret(text).intent, expected)

    def test_unknown_text_is_not_forced_into_a_meaning(self):
        self.assertEqual(self.engine.interpret("Zorvani tal?").intent, Intent.QUESTION)


if __name__ == "__main__":
    unittest.main()
