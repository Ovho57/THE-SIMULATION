"""A citizen's private cognitive state and decision cycle."""
from dataclasses import dataclass, field
from ai.decision import choose_action
from ai.memory import MemoryStore
from ai.models import (ActionOption, Belief, Decision, EmotionState, Goal,
                       MemoryEntry, NeedState, PerceivedEvent, Personality)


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
    last_decision: Decision|None=None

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

    def remember(self,description: str,tags: tuple[str,...]=(),
                 emotional_weight: float=0.0,world_time: int=0,outcome: str="observed"):
        self.memory.remember(MemoryEntry(description,tags,emotional_weight,world_time,outcome))

    def decide(self,available_actions: list[ActionOption]) -> Decision:
        """Choose among actions supplied by the world, never invent capabilities."""
        relevant_tags=set()
        for action in available_actions: relevant_tags.update(action.memory_tags)
        memories=tuple(self.memory.relevant(relevant_tags,limit=5))
        self.last_decision=choose_action(available_actions,self.needs,self.personality,
                                         tuple(self.goals),self.emotions,memories)
        return self.last_decision

    def record_outcome(self,action_name: str,outcome: str,world_time: int=0,
                       emotional_weight: float=0.0,tags: tuple[str,...]=()):
        """Store consequences and adjust temporary affect; this is bounded adaptation."""
        self.remember(f"Attempted {action_name}: {outcome}",
                      tuple(set(tags)|{"action",action_name.lower().replace(" ","_")}),
                      emotional_weight,world_time,"outcome")
        if emotional_weight>0:
            self.emotions.adjust(happiness=.04*emotional_weight,confidence=.03*emotional_weight)
        elif emotional_weight<0:
            self.emotions.adjust(stress=.04*abs(emotional_weight),confidence=-.02*abs(emotional_weight))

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
                "memory_count":len(self.memory)}
