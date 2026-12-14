import unittest

from ai.models import NeedType
from ai.language import Intent
from world.scenario import create_origin_world


class CitizenDialogueIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.world, self.engine = create_origin_world(seed=19)
        self.citizens = list(self.world.citizens.values())
        # Put the founders together so the encounter is guaranteed to be local.
        for citizen in self.citizens:
            citizen.x, citizen.y = self.citizens[0].x, self.citizens[0].y

    def test_opening_reflects_the_speakers_unmet_need(self):
        speaker, listener = self.citizens[:2]
        speaker.agent.needs.change(NeedType.FOOD, -60)
        opening = self.engine._conversation_opening(
            speaker, listener,
            self.world.settlements[speaker.settlement_id],
            self.world.settlements[speaker.settlement_id].stock.__self__.stock
            if False else 0,
        )
        self.assertEqual(opening.intent, Intent.CLAIM)
        self.assertIn("hungry", opening.detail.lower())

    def test_social_encounter_records_actual_dialogue_lines(self):
        events = self.engine._social_encounters(self.world.calendar.absolute_hour)
        dialogue = [event for event in events if event.category == "dialogue"]
        self.assertEqual(len(dialogue), 4)
        self.assertTrue(all(": “" in event.description for event in dialogue))
        self.assertTrue(any(event.category == "conversation" for event in events))


if __name__ == "__main__":
    unittest.main()
