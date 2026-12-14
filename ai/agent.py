"""A citizen's private cognitive state and decision cycle."""
from dataclasses import dataclass, field
from pathlib import Path
from ai.decision import choose_action, reliable_action_estimates
from ai.attention import AttentionSystem
from ai.experience import ExperienceHistory
from ai.discovery import DiscoveryMind
from ai.development import DevelopmentExperience, DevelopmentMind
from ai.memory import MemoryStore
from ai.consolidation import MemoryConsolidator
from ai.social import SocialMind
from ai.knowledge import KnowledgeStore
from ai.self_model import Metacognition, SelfModel
from ai.models import (ActionOption, Belief, Decision, EmotionState, Goal,
                       MemoryEntry, NeedState, NeedType, PerceivedEvent, Personality)
from ai.planning import PlanningSystem
from ai.planning_models import LongTermGoal, Plan, SubGoal
from ai.neural import NeuralActionModel, action_features
from ai.learning import ExperienceReplay
from ai.identity import IdentityProfile, LifeEvent
from ai.language_culture import PersonalLexicon
from ai.reasoning import ActionForecaster
from ai.future import FuturePlanner
from ai.world_model import CitizenWorldModel


@dataclass
class CitizenAgent:
    citizen_id: str
    name: str
    age: int
    personality: Personality=field(default_factory=Personality)
    needs: NeedState=field(default_factory=NeedState)
    emotions: EmotionState=field(default_factory=EmotionState)
    goals: list[Goal]=field(default_factory=list)
    beliefs: dict[str,Belief]=field(default_factory=dict)
    memory: MemoryStore=field(default_factory=MemoryStore)
    memory_consolidator: MemoryConsolidator=field(default_factory=MemoryConsolidator)
    action_experience: dict[str,tuple[int,float]]=field(default_factory=dict)
    forecaster: ActionForecaster=field(default_factory=ActionForecaster)
    future_planner: FuturePlanner=field(default_factory=FuturePlanner)
    world_model: CitizenWorldModel=field(default_factory=CitizenWorldModel)
    _last_action_forecasts: dict[str, dict[str, float]]=field(default_factory=dict, init=False, repr=False)
    last_decision: Decision|None=None
    discovery: DiscoveryMind=field(default_factory=DiscoveryMind)
    social: SocialMind=field(default_factory=SocialMind)
    self_model: SelfModel=field(default_factory=SelfModel)
    metacognition: Metacognition=field(default_factory=Metacognition)
    development: DevelopmentMind|None=None
    planning: PlanningSystem=field(default_factory=PlanningSystem)
    knowledge: KnowledgeStore=field(default_factory=KnowledgeStore)
    neural_model: NeuralActionModel=field(default_factory=NeuralActionModel, repr=False)
    _last_decision_features: tuple[float, ...] | None = field(default=None, init=False, repr=False)
    experience_replay: ExperienceReplay = field(default_factory=ExperienceReplay, repr=False)
    learning_enabled: bool = True
    identity: IdentityProfile = field(default_factory=IdentityProfile)
    lexicon: PersonalLexicon | None = None
    attention: AttentionSystem = field(default_factory=AttentionSystem)
    experience_history: ExperienceHistory = field(default_factory=ExperienceHistory)
    current_world_time: int = field(default=0, init=False)

    def __post_init__(self):
        if not self.citizen_id.strip(): raise ValueError("Citizen ID cannot be empty.")
        if not self.name.strip(): raise ValueError("Citizen name cannot be empty.")
        if self.lexicon is None:
            self.lexicon = PersonalLexicon(self.citizen_id)
        elif self.lexicon.citizen_id != self.citizen_id:
            raise ValueError("A citizen's lexicon must belong to that citizen.")
        if self.age<0: raise ValueError("Age cannot be negative.")
        checkpoint = Path(__file__).with_name("neural_checkpoint.json")
        self.neural_model = (
            NeuralActionModel.from_checkpoint(checkpoint, seed=sum(ord(ch) for ch in self.citizen_id))
            if checkpoint.exists()
            else NeuralActionModel(seed=sum(ord(ch) for ch in self.citizen_id))
        )
        self.experience_replay = ExperienceReplay(seed=sum(ord(ch) for ch in self.citizen_id))
        if self.development is None:
            self.development = DevelopmentMind(float(self.age))
        elif self.development.age_years < 0:
            raise ValueError("Development age cannot be negative.")
        if self.self_model.identity_statement == "I am a person learning about the world.":
            self.self_model.identity_statement = f"I am {self.name}, a person learning about the world."

    def perceive(self,event: PerceivedEvent,world_time: int=0):
        """Encode an event into this citizen's subjective memory and affect."""
        self.current_world_time = max(self.current_world_time, world_time)
        # Associative recall: a new event can bring up similar episodes from
        # this citizen's own history. The link is recorded as a reminder, not
        # as proof that the old event explains the new one.
        recalled = self.identity.relevant_history(event.tags, world_time, limit=2)
        self.remember(event.description,event.tags,event.importance*.2,world_time)
        for episode in recalled:
            self.remember(
                f"This reminds me of an earlier experience: {episode.description}",
                ("autobiographical_association",) + tuple(
                    tag for tag in episode.tags if tag in event.tags
                ),
                episode.valence * episode.importance * 0.15,
                world_time,
                "autobiographical_association",
            )
        self.attention.attend(event, tuple(self.goals), self.needs, world_time)
        self.identity.record_event(LifeEvent(event.description, event.tags, world_time, 0.0, event.importance))
        if "threat" in event.tags or "danger" in event.tags:
            self.emotions.adjust(fear=.08*event.importance,stress=.05*event.importance)
        if "success" in event.tags:
            self.emotions.adjust(happiness=.08*event.importance,confidence=.06*event.importance)
        if "rejection" in event.tags or "loss" in event.tags:
            self.emotions.adjust(sadness=.06*event.importance,stress=.05*event.importance)

    def observe_anomaly(self, description: str, actual_value: float,
                        expected_value: float, tolerance: float,
                        world_time: int = 0):
        """Notice a deviation using only expectations supplied by the world."""
        observation = self.discovery.observe(
            description, actual_value, expected_value, tolerance, world_time
        )
        if observation is not None:
            self.remember(
                description,
                ("anomaly", "unusual_event"),
                observation.strength * 0.5,
                world_time,
                "anomaly",
            )
        return observation

    def remember(self,description: str,tags: tuple[str,...]=(),
                 emotional_weight: float=0.0,world_time: int=0,outcome: str="observed"):
        self.memory.remember(MemoryEntry(description,tags,emotional_weight,world_time,outcome))

    def advance_development(self, years_elapsed: float,
                            experiences: tuple[DevelopmentExperience, ...] = ()):
        """Advance age and learning explicitly; the world controls elapsed time."""
        records = self.development.advance(years_elapsed, experiences)
        self.age = int(self.development.age_years)
        return records

    def consolidate_memories(self):
        """Compress recurring or highly significant episodes into personal themes."""
        return self.memory_consolidator.consolidate(self.memory.recent(limit=len(self.memory)))

    def refresh_need_goals(self):
        """Create/update short-term goals for neglected needs; retire them when satisfied."""
        for need in NeedType:
            description=f"Improve {need.value} satisfaction"
            tag=f"need:{need.value}"
            satisfaction=self.needs.satisfaction(need)
            existing=next((g for g in self.goals if g.description==description),None)
            if satisfaction <= 45:
                priority=max(.1,min(1.0,(100-satisfaction)/100))
                replacement=Goal(description,(tag,),priority)
                if existing is None:
                    self.goals.append(replacement)
                else:
                    self.goals[self.goals.index(existing)]=replacement
            elif satisfaction >= 70 and existing is not None:
                self.goals.remove(existing)

    def decide(self,available_actions: list[ActionOption], world_context: dict | None = None) -> Decision:
        """Choose among world-supplied actions using needs, goals, memory and learned outcomes."""
        self.refresh_need_goals()
        if world_context and isinstance(world_context.get("world_time"), int):
            self.current_world_time = max(self.current_world_time, world_context["world_time"])
        relevant_tags=self.attention.tags_for_decision(self.current_world_time)
        for action in available_actions: relevant_tags.update(action.memory_tags)
        memories=list(self.memory.relevant(relevant_tags,limit=5))
        # Consolidated themes can influence choices only when an available
        # action explicitly declares a matching memory tag.
        for tag, theme in self.memory_consolidator.themes.items():
            if tag in relevant_tags:
                memories.append(MemoryEntry(
                    f"Repeated experience theme: {tag} ({theme.episode_count} episodes)",
                    (tag,), theme.average_emotional_weight,
                    theme.last_world_time, "consolidated_theme"
                ))
        memories=tuple(memories)
        learned=reliable_action_estimates(self.action_experience)
        self._last_action_forecasts = {
            action.name: self.forecaster.forecast(action, self.needs, self.personality, self.emotions)
            for action in available_actions
        }
        future_scores = self.future_planner.evaluate(
            available_actions, self.needs, self.personality, self.forecaster, self.emotions,
            world_context
        )
        self.last_decision=choose_action(available_actions,self.needs,self.personality,
                                         tuple(self.goals),self.emotions,memories,learned,
                                         self.development.skills,
                                         self.planning.ready_action_names(),
                                         self.neural_model,self.identity,
                                         self._last_action_forecasts,
                                         future_scores)
        selected = self.last_decision.action
        previous = learned.get(selected.name, 0.0)
        self._last_decision_features = action_features(
            selected, self.needs, self.personality, self.development.skills, previous
        )
        return self.last_decision

    def record_outcome(self,action_name: str,outcome: str,world_time: int=0,
                       emotional_weight: float=0.0,tags: tuple[str,...]=()):
        """Store consequences and update a bounded running estimate for this action."""
        self.current_world_time = max(self.current_world_time, world_time)
        if self.last_decision is not None and self.last_decision.action.name == action_name:
            forecast = self._last_action_forecasts.get(action_name)
            if forecast is not None:
                episode = self.experience_history.record(
                    action_name, forecast["predicted_outcome"], emotional_weight,
                    self.current_world_time, outcome,
                )
                self.remember(
                    f"I expected {forecast['predicted_outcome']:.2f} from {action_name}, "
                    f"but observed {emotional_weight:.2f}: {outcome}. {episode.lesson}",
                    ("experience", "prediction_error", action_name.lower().replace(" ", "_")),
                    emotional_weight, self.current_world_time, "prediction_review",
                )
            if self.learning_enabled and forecast is not None:
                self.forecaster.learn(action_name, forecast['predicted_outcome'], emotional_weight)
            if self.learning_enabled and self._last_decision_features is not None:
                target = max(0.0, min(1.0, (emotional_weight + 1.0) / 2.0))
                self.experience_replay.learn(self.neural_model, self._last_decision_features, target)
            self._last_decision_features = None
        self.identity.record_event(LifeEvent(
            f"Attempted {action_name}: {outcome}",
            tags + (action_name.lower().replace(" ", "_"),), world_time,
            emotional_weight, min(1.0, 0.35 + abs(emotional_weight) * 0.5),
        ))
        self.remember(f"Attempted {action_name}: {outcome}",
                      tuple(set(tags)|{"action",action_name.lower().replace(" ","_")}),
                      emotional_weight,world_time,"outcome")
        if self.learning_enabled:
            count,average=self.action_experience.get(action_name,(0,0.0))
            new_count=count+1
            self.action_experience[action_name]=(new_count,average+(emotional_weight-average)/new_count)
        outcome_score=(emotional_weight+1.0)/2.0
        if self.learning_enabled:
            self.self_model.update_competence(action_name, outcome_score)
        confidence=self._decision_confidence()
        lesson=f"The outcome of {action_name} was {outcome}; consider this when choosing next time."
        self.metacognition.reflect(action_name, outcome, lesson, confidence, outcome_score)
        self.self_model.add_note(f"I tried {action_name}: {outcome}")
        if emotional_weight>0:
            self.emotions.adjust(happiness=.04*emotional_weight,confidence=.03*emotional_weight)
        elif emotional_weight<0:
            self.emotions.adjust(stress=.04*abs(emotional_weight),confidence=-.02*abs(emotional_weight))

    def interact_with(self, other: "CitizenAgent", quality: float,
                      topic: str, world_time: int = 0):
        """Record one interaction in both citizens' separate relationship models."""
        if other.citizen_id == self.citizen_id:
            raise ValueError("A citizen cannot form a relationship with itself.")
        if not topic.strip():
            raise ValueError("Interaction topic cannot be empty.")
        self.social.record_interaction(other.citizen_id, quality, world_time)
        other.social.record_interaction(self.citizen_id, quality, world_time)
        self.identity.record_event(LifeEvent(
            f"Spoke with {other.name} about {topic}", ("community", "friendship", "conversation"),
            world_time, quality, 0.55,
        ))
        other.identity.record_event(LifeEvent(
            f"Spoke with {self.name} about {topic}", ("community", "friendship", "conversation"),
            world_time, quality, 0.55,
        ))
        self.remember(
            f"Interacted with {other.name} about {topic}",
            ("social", "interaction"),
            quality * 0.25,
            world_time,
        )
        other.remember(
            f"Interacted with {self.name} about {topic}",
            ("social", "interaction"),
            quality * 0.25,
            world_time,
        )

    def hear_hypothesis(self, speaker: "CitizenAgent", proposition: str,
                        evidence_strength: float):
        """Consider another citizen's claim through the listener's trust estimate."""
        if speaker.citizen_id == self.citizen_id:
            raise ValueError("A citizen cannot hear testimony from itself.")
        if proposition not in speaker.discovery.hypotheses:
            raise ValueError("The speaker has not proposed this hypothesis.")
        weighted = self.social.weigh_testimony(
            speaker.citizen_id, evidence_strength
        )
        self.evaluate_hypothesis(proposition, weighted)
        self.remember(
            f"Heard {speaker.name}'s view: {proposition}",
            ("social", "testimony", "hypothesis"),
            weighted * 0.25,
            outcome="testimony",
        )
        return weighted

    def add_shared_claim(self, claim_id: str, proposition: str,
                         confidence: float = 0.5, world_time: int = 0):
        """Add a claim to this citizen's private knowledge store."""
        claim = self.knowledge.add_claim(
            claim_id, proposition, confidence, self.citizen_id, world_time
        )
        self.remember(
            f"I formed the claim: {proposition}",
            ("knowledge", "claim"),
            (confidence - 0.5) * 0.5,
            world_time,
            "claim",
        )
        return claim

    def share_claim(self, other: "CitizenAgent", claim_id: str,
                    world_time: int = 0):
        """Transmit a claim; the listener applies its own trust estimate."""
        if other.citizen_id == self.citizen_id:
            raise ValueError("A citizen cannot share a claim with itself.")
        claim = self.knowledge.get(claim_id)
        trust = other.social.relationship(self.citizen_id).trust
        received = other.knowledge.receive(
            claim, self.citizen_id, trust, world_time
        )
        other.remember(
            f"Heard {self.name}'s claim: {claim.proposition}",
            ("knowledge", "testimony", "social"),
            (received.confidence - 0.5) * 0.25,
            world_time,
            "shared_claim",
        )
        return received

    def propose_hypothesis(self, proposition: str, confidence: float = 0.5):
        return self.discovery.add_hypothesis(proposition, confidence)

    def evaluate_hypothesis(self, proposition: str, evidence_strength: float):
        self.discovery.evaluate_hypothesis(proposition, evidence_strength)

    def add_belief(self, proposition: str, confidence: float = .5):
        """Create a private belief; confidence is not a statement of objective truth."""
        if proposition in self.beliefs:
            raise ValueError("Belief already exists.")
        self.beliefs[proposition] = Belief(proposition, confidence)
        self.remember(
            f"I currently believe: {proposition}",
            ("belief", "personal_view"),
            (confidence - .5) * .2,
            self.current_world_time,
            "belief_formed",
        )
        return self.beliefs[proposition]

    def update_belief(self, proposition: str, evidence_strength: float,
                      reliability: float = 1.0, source: str = "observation",
                      description: str = "Evidence received",
                      world_time: int | None = None):
        """Revise confidence using evidence strength discounted by source reliability."""
        if proposition not in self.beliefs:
            self.add_belief(proposition, .5)
        observed_at = self.current_world_time if world_time is None else world_time
        self.current_world_time = max(self.current_world_time, observed_at)
        belief = self.beliefs[proposition]
        before = belief.confidence
        belief.update(
            evidence_strength, reliability=reliability, source=source,
            description=description, world_time=observed_at,
        )
        self.remember(
            f"My view of '{proposition}' changed from {before:.2f} to "
            f"{belief.confidence:.2f} after {description}.",
            ("belief", "evidence", source.lower().replace(" ", "_")),
            (belief.confidence - before),
            observed_at,
            "belief_revision",
        )
        return belief

    def hear_belief(self, speaker: "CitizenAgent", proposition: str,
                    world_time: int = 0):
        """Consider another citizen's belief without treating testimony as fact."""
        if speaker.citizen_id == self.citizen_id:
            raise ValueError("A citizen cannot hear its own testimony.")
        if proposition not in speaker.beliefs:
            raise KeyError(f"{speaker.name} has no belief about: {proposition}")
        relation = self.social.relationship(speaker.citizen_id)
        claimed_confidence = speaker.beliefs[proposition].confidence
        testimony_strength = (claimed_confidence - .5) * 2.0
        result = self.update_belief(
            proposition, testimony_strength, reliability=relation.credibility,
            source=f"testimony:{speaker.citizen_id}",
            description=f"{speaker.name} expressed confidence {claimed_confidence:.2f}",
            world_time=world_time,
        )
        self.remember(
            f"Heard {speaker.name}'s belief about '{proposition}'.",
            ("social", "testimony", "belief"),
            (result.confidence - .5) * .15,
            world_time,
            "belief_testimony",
        )
        return result

    def add_goal(self,goal: Goal):
        if goal not in self.goals: self.goals.append(goal)

    def add_long_term_goal(self, goal: LongTermGoal):
        """Register a long-term objective in this citizen's planning system."""
        self.planning.add_goal(goal)

    def add_subgoal(self, subgoal: SubGoal):
        """Register a subgoal under an existing long-term objective."""
        self.planning.add_subgoal(subgoal)

    def add_plan(self, plan: Plan):
        """Attach a strategy to one of this citizen's registered goals."""
        self.planning.add_plan(plan)

    def _decision_confidence(self) -> float:
        """Heuristic confidence from the gap between the best two action scores."""
        if self.last_decision is None:
            return 0.5
        if not self.last_decision.alternatives:
            return 0.6
        best = self.last_decision.score
        second = self.last_decision.alternatives[0][1]
        return max(0.0, min(1.0, 0.5 + (best - second) / 20.0))

    def reflect_on_experience(self, lesson: str):
        """Explicitly record a lesson about the citizen's own past experience."""
        if self.last_decision is None:
            raise ValueError("The citizen must make a decision before reflecting.")
        reflection = self.metacognition.reflect(
            self.last_decision.action.name, "reviewed experience", lesson,
            self._decision_confidence(),
        )
        self.self_model.add_note(f"I reflected: {lesson}")
        return reflection

    def status(self) -> dict:
        return {"id":self.citizen_id,"name":self.name,"age":self.age,
                "needs":{n.value:round(v,2) for n,v in self.needs.values.items()},
                "emotions":{k:round(getattr(self.emotions,k),2) for k in
                            ("happiness","stress","fear","sadness","confidence")},
                "goals":[g.description for g in self.goals],
                "beliefs":{k:round(v.confidence,3) for k,v in self.beliefs.items()},
                "belief_details":{k:{
                    "confidence":round(v.confidence,3),
                    "evidence_count":v.evidence_count,
                    "evidence":[
                        {"strength":round(e.strength,3),"reliability":round(e.reliability,3),
                         "source":e.source,"description":e.description,"world_time":e.world_time}
                        for e in v.evidence_history[-10:]
                    ],
                } for k,v in self.beliefs.items()},
                "learned_actions":{k:{"attempts":v[0],"average_outcome":round(v[1],3)}
                                   for k,v in self.action_experience.items()},
                "reasoning": self.forecaster.status(),
                "future_planning": self.future_planner.status(),
                "world_model": self.world_model.status(),
                "memory_count":len(self.memory),
                "attention":self.attention.status(self.current_world_time),
                "experience_history":self.experience_history.status(),
                "memory_themes":self.memory_consolidator.status(),
                "discovery":self.discovery.status(),
                "relationships":self.social.status(),
                "knowledge":self.knowledge.status(),
                "self_model":self.self_model.status(),
                "identity":self.identity.status(),
                "lexicon":{word:{"meaning":entry.meaning,"confidence":entry.confidence,"exposures":entry.exposures}
                           for word,entry in self.lexicon.words.items()},
                "metacognition":self.metacognition.status(),
                "development":self.development.status(),
                "neural_model":self.neural_model.status(),
                "experience_replay":self.experience_replay.status(),
                "planning":{
                    "active_goals":[g.goal_id for g in self.planning.ranked_active_goals()],
                    "plan_count":len(self.planning.plans),
                    "ready_actions":self.planning.ready_action_names(),
                    "resource_conflicts":self.planning.goal_conflicts(),
                }}
