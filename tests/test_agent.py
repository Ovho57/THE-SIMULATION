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

    def test_relevant_memory_influences_decision(self):
        agent=CitizenAgent("C001","David",24)
        actions=[ActionOption("Ask friend",memory_tags=("friend_help",)),ActionOption("Search alone")]
        agent.remember("A friend helped me before",("friend_help",),1.0)
        decision=agent.decide(actions)
        self.assertTrue(any("past experience" in reason for reason in decision.reasoning))

    def test_goal_influences_choice(self):
        agent=CitizenAgent("C001","David",24)
        agent.add_goal(Goal("Find employment",("work",),1.0))
        decision=agent.decide([ActionOption("Rest"),ActionOption("Apply for work",goal_tags=("work",))])
        self.assertEqual(decision.action.name,"Apply for work")

    def test_unmet_need_generates_goal_and_satisfied_need_retires_it(self):
        agent=CitizenAgent("C001","David",24)
        agent.needs.change(NeedType.FOOD,-40)
        agent.refresh_need_goals()
        self.assertTrue(any(g.tags==("need:food",) for g in agent.goals))
        agent.needs.change(NeedType.FOOD,40)
        agent.refresh_need_goals()
        self.assertFalse(any(g.tags==("need:food",) for g in agent.goals))

    def test_successful_action_is_learned(self):
        agent=CitizenAgent("C001","David",24)
        actions=[ActionOption("Ask neighbour"),ActionOption("Wait")]
        agent.record_outcome("Wait","Nothing happened",emotional_weight=-1.0)
        agent.record_outcome("Ask neighbour","Received help",emotional_weight=1.0)
        decision=agent.decide(actions)
        self.assertEqual(decision.action.name,"Ask neighbour")
        self.assertTrue(any("learned outcomes" in reason for reason in decision.reasoning))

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


    def test_agent_forecasts_candidates_and_learns_prediction_error(self):
        agent = CitizenAgent("C002", "Aren", 20)
        agent.needs.change(NeedType.FOOD, -50)
        actions = [
            ActionOption("Eat", need_relief={NeedType.FOOD: 30}),
            ActionOption("Rest", need_relief={NeedType.REST: 10}),
        ]
        decision = agent.decide(actions)
        self.assertEqual(set(agent._last_action_forecasts), {"Eat", "Rest"})
        self.assertIn("forecasted outcome", " ".join(decision.reasoning))
        predicted = agent._last_action_forecasts[decision.action.name]["predicted_outcome"]
        agent.record_outcome(decision.action.name, "Observed result", emotional_weight=0.8)
        record = agent.forecaster.prediction_errors[decision.action.name]
        self.assertEqual(record[0], 1)
        self.assertAlmostEqual(record[1], 0.8 - predicted)

    def test_status_exposes_personal_world_model_learning_metrics(self):
        agent = CitizenAgent("C003", "Ena", 20)
        status = agent.status()
        self.assertIn("world_model", status)
        self.assertEqual(status["world_model"]["observations"], 0)

    def test_forecaster_updates_future_predictions_from_observed_outcomes(self):
        from ai.reasoning import ActionForecaster
        forecaster = ActionForecaster()
        action = ActionOption("Gather", need_relief={NeedType.FOOD: 30}, risk=0.2)
        first = forecaster.forecast(action, NeedState(), Personality())
        forecaster.learn("Gather", first["predicted_outcome"], -0.8)
        second = forecaster.forecast(action, NeedState(), Personality())
        self.assertNotEqual(first["predicted_outcome"], second["predicted_outcome"])


if __name__=="__main__":
    unittest.main()
