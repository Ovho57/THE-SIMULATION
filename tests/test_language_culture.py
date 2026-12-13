import unittest

from ai.language_culture import LanguageCommunity, PersonalLexicon, Rumour


class LanguageCultureTests(unittest.TestCase):
    def test_citizen_learns_word_from_teacher(self):
        lexicon = PersonalLexicon("child-1")
        word = lexicon.learn("harvest", "the gathering of ripe crops",
                             "The harvest begins today.", "caregiver-1", .7)
        self.assertTrue(lexicon.understands("HARVEST"))
        self.assertEqual(lexicon.meaning_of("harvest"), "the gathering of ripe crops")
        self.assertEqual(word.teacher_id, "caregiver-1")

    def test_repeated_exposure_increases_exposure_count(self):
        lexicon = PersonalLexicon("citizen-1")
        lexicon.learn("market", "place to trade", "Go to the market.", "A", .6)
        learned = lexicon.learn("market", "place to trade", "Visit the market.", "B", .8)
        self.assertEqual(learned.exposures, 2)
        self.assertAlmostEqual(learned.confidence, .7)

    def test_personal_lexicon_expands_only_known_words(self):
        lexicon = PersonalLexicon("citizen-2")
        lexicon.learn("ember", "a glowing coal", "The ember is warm.", "teacher")
        self.assertEqual(lexicon.interpret_text("An ember remains."), "An a glowing coal remains.")
        self.assertEqual(lexicon.interpret_text("A river remains."), "A river remains.")

    def test_community_expression_can_be_translated_both_ways(self):
        community = LanguageCommunity("riverside")
        community.add_expression("good morning", "sunrise greeting")
        self.assertEqual(community.express("Good Morning"), "sunrise greeting")
        self.assertEqual(community.interpret("SUNRISE GREETING"), "good morning")

    def test_rumour_transmission_adjusts_confidence_without_claiming_truth(self):
        rumour = Rumour("r1", "A storm may arrive", "A", .9)
        trusted = rumour.transmit("B", "C", 1.0)
        wary = rumour.transmit("B", "D", -1.0)
        self.assertGreater(trusted.confidence, wary.confidence)
        self.assertLess(trusted.confidence, .9)
        self.assertEqual(trusted.origin_id, "A")

    def test_same_source_does_not_add_repeated_evidence(self):
        rumour = Rumour("r2", "The bridge is closed", "A", .8)
        first = rumour.transmit("B", "C", .5)
        repeated = first.transmit("B", "D", .5)
        self.assertEqual(first, repeated)


if __name__ == "__main__":
    unittest.main()
