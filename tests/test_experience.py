import unittest

from ai import (
    ActionOption,
    CitizenAgent,
    ExperienceHistory,
    ExperienceRecord,
    NeedState,
    NeedType,
)


class ExperienceHistoryTests(unittest.TestCase):
    def test_prediction_error_is_actual_minus_predicted(self):
        history = ExperienceHistory()
        record = history.record("Gather food", 0.6, -0.2, 12, "Found nothing")
        self.assertAlmostEqual(record.prediction_error, -0.8)
        self.assertIn("worse than expected", record.lesson)

    def test_better_than_expected_outcome_is_recorded(self):
        history = ExperienceHistory()
        record = history.record("Ask for help", -0.4, 0.7, 3, "A neighbour helped")
        self.assertGreater(record.prediction_error, 0)
        self.assertIn("better than expected", record.lesson)

    def test_history_is_bounded_and_recent_is_newest_first(self):
        history = ExperienceHistory(capacity=2)
        for day in range(4):
            history.record("Wait", 0.0, 0.1, day, f"Day {day}")
        self.assertEqual(len(history), 2)
        self.assertEqual([item.world_time for item in history.recent(2)], [3, 2])

    def test_record_rejects_inconsistent_prediction_error(self):
        with self.assertRaises(ValueError):
            ExperienceRecord("Wait", 0.2, 0.5, 0.1, 1, "Observed", "Lesson")

    def test_citizen_records_prediction_and_observation_after_action(self):
        citizen = CitizenAgent("EXP-1", "Ena", 20)
        citizen.needs.change(NeedType.FOOD, -50)
        decision = citizen.decide([
            ActionOption("Eat", need_relief={NeedType.FOOD: 30}),
            ActionOption("Wait"),
        ], world_context={"world_time": 8})
        citizen.record_outcome(
            decision.action.name, "The action helped", world_time=9,
            emotional_weight=0.8, tags=("food",),
        )
        status = citizen.status()
        self.assertEqual(status["experience_history"]["count"], 1)
        episode = status["experience_history"]["recent"][0]
        self.assertEqual(episode["world_time"], 9)
        self.assertEqual(episode["outcome"], "The action helped")
        self.assertTrue(any(
            entry.outcome == "prediction_review"
            for entry in citizen.memory.recent(10)
        ))


if __name__ == "__main__":
    unittest.main()
