# Individual Intelligence Architecture

This package is the first milestone of THE SIMULATION's citizen AI. It is a
lightweight, inspectable agent architecture built with the Python standard
library. It is not a conscious being and does not claim to reproduce a human
mind.

## Cognitive cycle

1. **Perceive:** receive a world event through `PerceivedEvent`.
2. **Update internal state:** event tags can affect temporary emotional values.
3. **Remember:** store an experience in bounded personal memory.
4. **Motivate:** unmet needs create and update short-term goals; citizens can
   also hold longer-term goals.
5. **Plan:** maintain long-term goals, subgoals and dependent plan steps; ready
   plan actions can influence the decision score.
6. **Decide:** score only the actions the world says are currently available.
7. **Act:** the world engine will execute the selected action (not this package).
8. **Learn/adapt:** action outcomes update a running personal success estimate,
   and explicit beliefs can be revised using evidence.
9. **Social exchange:** interactions update each citizen's separate relationship
   model; claims from other citizens are considered with a trust-based evidence weight.
10. **Collective knowledge:** citizens can transmit uncertain claims; each listener
   weights a speaker using their own trust estimate and avoids counting the same
   speaker twice as independent evidence. Claim provenance is carried through relays,
  reducing duplicate counting when the same original report reaches a citizen by
  multiple social paths.
10. **Communicate:** express structured meanings as simple English utterances, interpret a limited set of phrase patterns, and take turns through a bounded dialogue history.\n11. **Consolidate:** recurring or highly significant episodes can be grouped into
  personal memory themes without deleting the original episodes.
12. **Self-reflection:** outcomes update a citizen's self-estimated competence and
   reflection record, allowing lessons from experience to influence later choices.
13. **Development:** explicit life-stage advancement and experiences gradually
   shape domain skills, interests and repeated habits across a citizen's life.

## Modules

- `models.py`: validated data models for needs, personality, emotions, beliefs,
  goals, memories, perceived events, available actions and decisions.
- `memory.py`: bounded episodic storage plus relevance-aware retrieval.
- `consolidation.py`: explainable themes formed from repeated or highly significant personal episodes.
- `decision.py`: transparent scoring with need, goal, personality, emotion,
  relevant-memory and learned-action contributions; returns alternatives and
  reasons.
- `agent.py`: composes the cognitive cycle for one citizen and connects planning to action choice.
- `planning_models.py`: validated long-term goals, subgoals, plans, dependent steps, revisions and assessments.
- `planning.py`: goal/plan registry, prerequisite readiness, goal ranking, resource-affordability checks, execution-state tracking, outcome recording, retries, adaptive replanning, resource-conflict warnings and deadline assessment.
- `planning_persistence.py`: versioned JSON save/restore for goals, plans, step status, dependencies, outcomes and resource requirements.
- `discovery.py`: bounded anomaly observations, curiosity and evidence-updated hypotheses.
- `social.py`: individual relationship records, familiarity, trust and trust-weighted testimony.
- `knowledge.py`: private claim stores, trust-weighted claim transmission, provenance and duplicate-source protection.\n- `language.py`: structured meaning frames, simple English generation, basic phrase interpretation and individual style settings.\n- `dialogue.py`: bounded conversation history, turn-taking and basic listener responses.
- `self_model.py`: revisable identity, roles, perceived competence, autobiographical notes and bounded metacognitive reflections.
- `development.py`: simplified life-stage classification and experience-driven skills, interests and habits; age alone grants no abilities; learned skills can affect eligible action choices.
- `needs.py`: simple time-based need dynamics.

## Important design boundaries

- The world, not the agent, defines which actions are possible. An agent cannot
  invent resources or perform actions unavailable in its situation.
- Personality is a tendency, not a hard-coded destiny.
- Emotions are temporary state variables, not proof of subjective experience.
- Beliefs have confidence and can be revised by evidence; they are not facts.
- Shared claims remain uncertain reports, not objective truth. A listener uses its own relationship trust, and repeated transmission by the same speaker is not counted as new evidence. This is a first social-learning mechanism, not a full language or cultural model.
- Discovery compares observations only with baselines supplied by the world; it does not grant citizens access to hidden engine state. Hypotheses can gain or lose confidence as evidence arrives.
- Social trust is personal and directional: each citizen stores their own estimate. Trust changes how strongly testimony is considered; it does not make a speaker automatically correct.
- Memory capacity is bounded to keep resource use predictable. Consolidated themes are summaries of tagged episodes, not facts; the original episodes remain available.
- Learning is explicit and testable. The action-outcome estimate is a simple
  running average, not a neural network or human-like learning system.
- Development is a simplified simulation assumption, not a clinical or biological model. The world must explicitly advance time and supply experiences; age alone does not create skills. Stable baseline personality is not rewritten by development.
- Self-model and metacognition are simplified computational representations.
  Decision confidence is a score-gap heuristic, not a calibrated probability or
  evidence of subjective awareness. When available, outcome scores supplied by
  the world update uncertainty directly; keyword interpretation is only a
  fallback for manually entered reflections.
- Need-driven goals are rule-based and limited to the needs model currently
  implemented. Long-term planning is a structured first implementation: plan steps must be
  linked manually to exact world action names, and the world engine must
  explicitly start steps and report outcomes. Automatic goal decomposition and
  optimal resource allocation are not implemented.
  Resource-conflict warnings identify goals that request the same resource, but do
  not prove that a shortage exists or allocate scarce stock. Step affordability is
  checked against a world-supplied snapshot; the planner does not reserve or consume
  resources. The world remains responsible for authoritative accounting and must
  prevent two citizens from spending the same stock. Replanning preserves completed
  work and refuses to discard in-progress actions until the world reports an outcome.
  JSON persistence covers planning state only, not the citizen's full mind or world state.
- Randomness is not used in the first decision model, making tests reproducible.

## Run tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

## Current limitations

This is a stronger prototype foundation, not a finished human-level AI. It
still lacks natural-language understanding, collective intelligence,
calibrated learning, genetics and inheritance, automatic plan generation,
resource-aware planning, a world-action execution engine, persistence across
saved sessions, and integration with a functioning society. These require
separate designs and tests before citizens can populate the world.
