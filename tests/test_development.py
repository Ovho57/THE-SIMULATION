import unittest
from ai.development import (
    DevelopmentExperience, DevelopmentMind, LifeStage, stage_for_age,
)


class DevelopmentTests(unittest.TestCase):
    def test_stage_boundaries(self):
        self.assertEqual(stage_for_age(0), LifeStage.INFANCY)
        self.assertEqual(stage_for_age(3), LifeStage.CHILDHOOD)
        self.assertEqual(stage_for_age(12), LifeStage.ADOLESCENCE)
        self.assertEqual(stage_for_age(18), LifeStage.ADULTHOOD)
        self.assertEqual(stage_for_age(65), LifeStage.OLDER_ADULTHOOD)

    def test_age_advances_and_stage_changes(self):
        mind = DevelopmentMind(11.5)
        mind.advance(1.0)
        self.assertEqual(mind.life_stage, LifeStage.ADOLESCENCE)
        self.assertEqual(mind.age_years, 12.5)

    def test_age_alone_does_not_grant_skills(self):
        mind = DevelopmentMind(8)
        mind.advance(10)
        self.assertEqual(mind.skills, {})
        self.assertEqual(mind.interests, {})

    def test_experience_builds_domain_skill_and_interest(self):
        mind = DevelopmentMind(10)
        mind.learn(DevelopmentExperience("reading", 1.0, 1.0, "caregiver"))
        self.assertGreater(mind.skills["reading"], 0)
        self.assertGreater(mind.interests["reading"], 0.5)

    def test_different_experiences_create_different_profiles(self):
        first = DevelopmentMind(10)
        second = DevelopmentMind(10)
        first.learn(DevelopmentExperience("music", 1.0, 1.0, "caregiver"))
        second.learn(DevelopmentExperience("sports", 1.0, 1.0, "peer"))
        self.assertIn("music", first.skills)
        self.assertNotIn("music", second.skills)
        self.assertIn("sports", second.skills)

    def test_adults_can_still_learn(self):
        mind = DevelopmentMind(35)
        mind.learn(DevelopmentExperience("craft", 1.0, 1.0))
        self.assertGreater(mind.skills["craft"], 0)

    def test_repeated_positive_exposure_tracks_habit(self):
        mind = DevelopmentMind(14)
        experience = DevelopmentExperience("practice", 1.0, 1.0)
        for _ in range(8):
            mind.learn(experience)
        self.assertGreater(mind.habits["practice"], 0)
        self.assertEqual(mind.exposure_counts["practice"], 8)

    def test_invalid_experience_rejected(self):
        with self.assertRaises(ValueError):
            DevelopmentExperience("reading", 2.0)

    def test_negative_time_rejected(self):
        with self.assertRaises(ValueError):
            DevelopmentMind(10).advance(-1)


if __name__ == "__main__":
    unittest.main()
