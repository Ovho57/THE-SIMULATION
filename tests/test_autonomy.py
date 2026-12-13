"""Tests for autonomous travel, conversations and long-run evaluation."""
import unittest

from world.movement import advance_autonomous_travel, shortest_path
from world.scenario import create_founders_world


class AutonomousTravelTests(unittest.TestCase):
    def test_pathfinder_routes_around_impassable_mountain(self):
        from world.models import MapTile, Terrain, WorldMap
        tiles = {
            (0, 0): MapTile(0, 0, Terrain.PLAINS),
            (1, 0): MapTile(1, 0, Terrain.MOUNTAIN),
            (2, 0): MapTile(2, 0, Terrain.PLAINS),
            (0, 1): MapTile(0, 1, Terrain.PLAINS),
            (1, 1): MapTile(1, 1, Terrain.PLAINS),
            (2, 1): MapTile(2, 1, Terrain.PLAINS),
        }
        route = shortest_path(WorldMap(3, 2, tiles), (0, 0), (2, 0))
        self.assertIsNotNone(route)
        self.assertNotIn((1, 0), route)
        self.assertEqual(route[0], (0, 0))
        self.assertEqual(route[-1], (2, 0))

    def test_scout_autonomously_visits_other_settlements(self):
        world, _ = create_founders_world()
        scout = world.citizens["c07"]
        original = scout.settlement_id
        events = []
        for hour in range(1, 30):
            events.extend(advance_autonomous_travel(world, hour))
        self.assertNotEqual(scout.settlement_id, original)
        self.assertTrue(any(event.category == "travel_arrival" for event in events))
        self.assertTrue(any(
            tag.startswith("visited_settlement:")
            for entry in scout.agent.memory.recent(limit=len(scout.agent.memory))
            for tag in entry.tags
        ))

    def test_herbalist_travels_toward_better_gathering_terrain(self):
        world, _ = create_founders_world()
        herbalist = world.citizens["c04"]
        for hour in range(1, 20):
            advance_autonomous_travel(world, hour)
        self.assertEqual(herbalist.settlement_id, "willowmere")


class ConversationAndEvaluationTests(unittest.TestCase):
    def test_daily_social_choice_prioritises_neglected_relationships(self):
        from world.life import _choose_social_companion
        world, _ = create_founders_world()
        citizen = world.citizens["c01"]
        familiar = world.citizens["c02"]
        neglected = world.citizens["c03"]
        for hour in range(5):
            citizen.agent.social.record_interaction(familiar.citizen_id, 0.5, hour)
        selected = _choose_social_companion(citizen, [familiar, neglected])
        self.assertEqual(selected.citizen_id, neglected.citizen_id)

    def test_social_quality_uses_both_citizens_and_is_bounded(self):
        from world.life import _social_interaction_quality
        world, _ = create_founders_world()
        first, second = world.citizens["c01"], world.citizens["c02"]
        first.agent.emotions.adjust(stress=0.7)
        second.agent.emotions.adjust(stress=0.5)
        first.agent.social.record_interaction(second.citizen_id, -0.8, 4)
        quality = _social_interaction_quality(first, second)
        self.assertGreaterEqual(quality, -1.0)
        self.assertLessEqual(quality, 1.0)
        self.assertLess(quality, 0.35)

    def test_world_tick_creates_multi_turn_conversation(self):
        world, engine = create_founders_world()
        events = engine.tick(2)
        self.assertTrue(any(event.category == "conversation" for event in events))
        conversation = next(event for event in events if event.category == "conversation")
        pair_text = conversation.description.split(" discussed ", 1)[0]
        first_name, second_name = pair_text.split(" and ", 1)
        by_name = {citizen.agent.name: citizen for citizen in world.citizens.values()}
        first, second = by_name[first_name], by_name[second_name]
        turns = engine.communication.dialogue.conversation_between(
            first.citizen_id, second.citizen_id
        )
        self.assertEqual(len(turns), 4)
        self.assertTrue(all(turn.text for turn in turns))
        self.assertTrue(any(
            "received_message" in entry.tags
            for entry in second.agent.memory.recent(limit=20)
        ))


    def test_relationship_aware_encounter_updates_private_trust(self):
        world, engine = create_founders_world()
        events = engine.tick(2)
        conversation = next(event for event in events if event.category == "conversation")
        pair_text = conversation.description.split(" discussed ", 1)[0]
        first_name, second_name = pair_text.split(" and ", 1)
        by_name = {citizen.agent.name: citizen for citizen in world.citizens.values()}
        first, second = by_name[first_name], by_name[second_name]
        self.assertEqual(first.agent.social.relationship(second.citizen_id).interactions, 1)
        self.assertEqual(second.agent.social.relationship(first.citizen_id).interactions, 1)
        self.assertGreater(first.agent.social.relationship(second.citizen_id).familiarity, 0)
        self.assertGreater(second.agent.social.relationship(first.citizen_id).familiarity, 0)

    def test_long_run_evaluation_returns_comparable_measurements(self):
        from experiments.learning_evaluation import run_evaluation
        report = run_evaluation(days=2)
        self.assertEqual(report["world_hours"], 48)
        self.assertIn("adaptive_learning", report)
        self.assertIn("learning_disabled_control", report)
        self.assertGreaterEqual(report["adaptive_learning"]["conversations"], 1)
        self.assertEqual(set(report["adaptive_learning"]["citizens"]),
                         set(report["learning_disabled_control"]["citizens"]))

    def test_relationship_stages_require_repeated_evidence(self):
        from ai.social import SocialMind
        mind = SocialMind()
        relation = mind.relationship("c02")
        self.assertEqual(relation.stage, "stranger")
        mind.record_interaction("c02", 0.9, 1)
        self.assertEqual(relation.stage, "acquaintance")
        self.assertEqual(relation.positive_interactions, 1)
        for hour in range(2, 5):
            mind.record_interaction("c02", 0.9, hour)
        self.assertEqual(relation.stage, "friend")
        self.assertEqual(relation.positive_interactions, 4)

    def test_rivalry_requires_repeated_negative_interactions(self):
        from ai.social import SocialMind
        mind = SocialMind()
        relation = mind.record_interaction("c02", -0.9, 1)
        self.assertEqual(relation.stage, "acquaintance")
        relation = mind.record_interaction("c02", -0.9, 2)
        self.assertEqual(relation.stage, "acquaintance")
        relation = mind.record_interaction("c02", -0.9, 3)
        self.assertEqual(relation.stage, "rival")
        self.assertEqual(relation.negative_interactions, 3)

    def test_mixed_encounters_update_separate_positive_and_negative_history(self):
        from ai.social import SocialMind
        mind = SocialMind()
        relation = mind.record_interaction("c02", 0.8, 1)
        mind.record_interaction("c02", -0.8, 2)
        self.assertEqual(relation.positive_interactions, 1)
        self.assertEqual(relation.negative_interactions, 1)
        self.assertEqual(relation.interactions, 2)
        self.assertEqual(mind.status()["c02"]["stage"], "acquaintance")


if __name__ == "__main__":
    unittest.main()
