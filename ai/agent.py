"""A citizen's private cognitive state and decision cycle."""
from dataclasses import dataclass, field
from ai.decision import choose_action
from ai.discovery import DiscoveryMind
from ai.memory import MemoryStore
from ai.social import SocialMind
from ai.models import (ActionOption, Belief, Decision, EmotionState, Goal,
                       MemoryEntry, NeedState, NeedType, PerceivedEvent, Personality)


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
    action_experience: dict[str,tuple[int,float]]=field(default_factory=dict)
    last_decision: Decision|None=None
    discovery: DiscoveryMind=field(default_factory=DiscoveryMind)
    social: SocialMind=field(default_factory=SocialMind)

    def __post_init__(self):
        if not self.citizen_id.strip(): raise ValueError("Citizen ID cannot be empty.")
        if not self.name.strip(): raise ValueError("Citizen name cannot be empty.")
        if self.age<0: raise ValueError("Age cannot be negative.")

    def perceive(self,event: PerceivedEvent,world_time: int=0):
        """Encode an event into this citizen's subjective memory and affect."""
        self.remember(event.description,event.tags,event.importance*.2,world_time)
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

    def decide(self,available_actions: list[ActionOption]) -> Decision:
        """Choose among world-supplied actions using needs, goals, memory and learned outcomes."""
        self.refresh_need_goals()
        relevant_tags=set()
        for action in available_actions: relevant_tags.update(action.memory_tags)
        memories=tuple(self.memory.relevant(relevant_tags,limit=5))
        learned={name:average for name,(count,average) in self.action_experience.items() if count}
        self.last_decision=choose_action(available_actions,self.needs,self.personality,
                                         tuple(self.goals),self.emotions,memories,learned)
        return self.last_decision

    def record_outcome(self,action_name: str,outcome: str,world_time: int=0,
                       emotional_weight: float=0.0,tags: tuple[str,...]=()):
        """Store consequences and update a bounded running estimate for this action."""
        self.remember(f"Attempted {action_name}: {outcome}",
                      tuple(set(tags)|{"action",action_name.lower().replace(" ","_")}),
                      emotional_weight,world_time,"outcome")
        count,average=self.action_experience.get(action_name,(0,0.0))
        new_count=count+1
        self.action_experience[action_name]=(new_count,average+(emotional_weight-average)/new_count)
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

    def propose_hypothesis(self, proposition: str, confidence: float = 0.5):
        return self.discovery.add_hypothesis(proposition, confidence)

    def evaluate_hypothesis(self, proposition: str, evidence_strength: float):
        self.discovery.evaluate_hypothesis(proposition, evidence_strength)

    def add_belief(self,proposition: str,confidence: float=.5):
        if proposition in self.beliefs: raise ValueError("Belief already exists.")
        self.beliefs[proposition]=Belief(proposition,confidence)

    def update_belief(self,proposition: str,evidence_strength: float):
        if proposition not in self.beliefs: self.add_belief(proposition,.5)
        self.beliefs[proposition].update(evidence_strength)

    def add_goal(self,goal: Goal):
        if goal not in self.goals: self.goals.append(goal)

    def status(self) -> dict:
        return {"id":self.citizen_id,"name":self.name,"age":self.age,
                "needs":{n.value:round(v,2) for n,v in self.needs.values.items()},
                "emotions":{k:round(getattr(self.emotions,k),2) for k in
                            ("happiness","stress","fear","sadness","confidence")},
                "goals":[g.description for g in self.goals],
                "beliefs":{k:round(v.confidence,3) for k,v in self.beliefs.items()},
                "learned_actions":{k:{"attempts":v[0],"average_outcome":round(v[1],3)}
                                   for k,v in self.action_experience.items()},
                "memory_count":len(self.memory),
                "discovery":self.discovery.status(),
                "relationships":self.social.status()}
