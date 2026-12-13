import unittest

from ai.text_bubbles import TextBubbleManager


class TextBubbleTests(unittest.TestCase):
    def test_bubble_is_visible_until_expiry(self):
        manager = TextBubbleManager(default_duration=3)
        manager.show("b1", "citizen-a", "Hello there", 5)
        self.assertEqual(len(manager.active(5)), 1)
        self.assertEqual(len(manager.active(7)), 1)
        self.assertEqual(manager.active(8), ())

    def test_latest_message_replaces_previous_for_same_citizen(self):
        manager = TextBubbleManager()
        manager.show("b1", "A", "First", 1)
        manager.show("b2", "A", "Second", 2)
        self.assertEqual(manager.active(2)[0].text, "Second")

    def test_long_text_is_clamped_for_overhead_display(self):
        manager = TextBubbleManager(max_characters=12)
        bubble = manager.show("b1", "A", "This message is much too long", 1)
        self.assertLessEqual(len(bubble.text), 12)
        self.assertTrue(bubble.text.endswith("…"))


if __name__ == "__main__":
    unittest.main()
