import unittest
from ai import ActionOption, CitizenAgent, DevelopmentExperience


class AgentDevelopmentIntegrationTests(unittest.TestCase):
    def test_world_time_advances_citizen_age(self):
        citizen = CitizenAgent("C101", "Ama", 11)
        citizen.advance_development(1.5)
        self.assertEqual(citizen.age, 12)
        self.assertEqual(citizen.status()["development"]["life_stage"], "adolescence")

    def test_developmental_experience_changes_skills(self):
        citizen = CitizenAgent("C102", "Kojo", 16)
        citizen.advance_development(0, (
            DevelopmentExperience("carpentry", 1.0, 1.0, "community"),
        ))
        self.assertGreater(citizen.development.skills["carpentry"], 0)

    def test_learned_skill_affects_eligible_action_choice(self):
        citizen = CitizenAgent("C103", "Esi", 20)
        options = [
            ActionOption("Build a table", skill_requirements={"carpentry": 0.5}),
            ActionOption("Do a basic task"),
        ]
        before = citizen.decide(options)
        citizen.advance_development(0, tuple(
            DevelopmentExperience("carpentry", 1.0, 1.0, "community")
            for _ in range(30)
        ))
        after = citizen.decide(options)
        self.assertEqual(before.action.name, "Do a basic task")
        self.assertEqual(after.action.name, "Build a table")

    def test_age_does_not_automatically_create_skills(self):
        citizen = CitizenAgent("C104", "Yaw", 8)
        citizen.advance_development(10)
        self.assertEqual(citizen.development.skills, {})


if __name__ == "__main__":
    unittest.main()
