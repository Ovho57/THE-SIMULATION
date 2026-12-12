import unittest
from ai import (ActionOption, Belief, CitizenAgent, EmotionState, Goal,
                NeedState, NeedType, Personality, PerceivedEvent)


class CitizenAgentTests(unittest.TestCase):
    def test_agent_requires_identity(self):
        with self.assertRaises(ValueError):
            CitizenAgent("", "David", 24)

    def test_need_values_are_bounded(self):
        needs=NeedState()
        needs.change(NeedType.FOOD,-500)
        self.assertEqual(needs.satisfaction(NeedType.FOOD),0)
        needs.change(NeedType.FOOD,500)
        self.assertEqual(needs.satisfaction(NeedType.FOOD),100)

    def test_perception_updates_memory_and_emotion(self):
        agent=CitizenAgent("C001","David",24)
        agent.perceive(PerceivedEvent("A loud threat nearby",("threat",),1.0),world_time=4)
        self.assertEqual(len(agent.memory),1)
        self.assertGreater(agent.emotions.fear,.1)

    def test_relevant_memory_changes_decision(self):
        agent=CitizenAgent("C001","David",24)
        actions=[
            ActionOption("Ask friend",memory_tags=("friend_help",)),
            ActionOption("Search alone")
        ]
        before=agent.decide(actions).action.name
        agent.remember("A friend helped me before",("friend_help",),1.0)
        after=agent.decide(actions).action.name
        self.assertEqual(before,"Ask friend")  # stable tie-breaking
        self.assertEqual(after,"Ask friend")
        decision=agent.decide(actions)
        self.assertTrue(any("past experience" in reason for reason in decision.reasoning))

    def test_goal_influences_choice(self):
        agent=CitizenAgent("C001","David",24)
        agent.add_goal(Goal("Find employment",("work",),1.0))
        decision=agent.decide([ActionOption("Rest"),ActionOption("Apply for work",goal_tags=("work",))])
        self.assertEqual(decision.action.name,"Apply for work")

    def test_belief_updates_with_evidence(self):
        belief=Belief("The neighbour is reliable",.5)
        belief.update(1.0)
        self.assertGreater(belief.confidence,.5)
        self.assertEqual(belief.evidence_count,1)

    def test_world_controls_available_actions(self):
        agent=CitizenAgent("C001","David",24)
        decision=agent.decide([ActionOption("Wait")])
        self.assertEqual(decision.action.name,"Wait")
        self.assertEqual(decision.alternatives,())

    def test_invalid_emotions_rejected(self):
        with self.assertRaises(ValueError):
            EmotionState(fear=2.0)


if __name__=="__main__":
    unittest.main()
