# Individual Intelligence Architecture

This package is the first milestone of THE SIMULATION's citizen AI. It is a
lightweight, inspectable agent architecture built with the Python standard
library. It is not a conscious being and does not claim to reproduce a human
mind.

## Cognitive cycle

1. **Perceive:** receive a world event through `PerceivedEvent`.
2. **Update internal state:** event tags can affect temporary emotional values.
3. **Remember:** store an experience in a bounded personal memory.
4. **Motivate:** needs and self-authored goals contribute to priorities.
5. **Decide:** score only the actions the world says are currently available.
6. **Act:** the world engine will execute the selected action (not this package).
7. **Learn/adapt:** record outcomes and revise explicit beliefs using evidence.

## Modules

- `models.py`: validated data models for needs, personality, emotions, beliefs,
  goals, memories, perceived events, available actions and decisions.
- `memory.py`: bounded storage plus relevance-aware retrieval.
- `decision.py`: transparent scoring with need, goal, personality, emotion and
  relevant-memory contributions; returns alternatives and reasons.
- `agent.py`: composes the cognitive cycle for one citizen.
- `needs.py`: simple time-based need dynamics.

## Important design boundaries

- The world, not the agent, defines which actions are possible. An agent cannot
  invent resources, teleport, or perform actions unavailable in its situation.
- Personality is a tendency, not a hard-coded destiny.
- Emotions are temporary state variables, not proof of subjective experience.
- Beliefs have confidence and can be revised by evidence; they are not facts.
- Memory capacity is bounded to keep resource use predictable.
- Learning is explicit and testable. Merely storing an event is not described as
  learning.
- Randomness is not used in the first decision model, making tests reproducible.

## Run tests

From the repository root:

```bash
python -m unittest discover -s tests -v
```

## Current limitations

This is a strong prototype foundation, not a finished human-level AI. It does
not yet include autonomous goal generation, social/relationship cognition,
language understanding, long-term memory consolidation, a calibrated learning
model, genetics, or the world-action executor. Those require separate designs
and tests before citizens can populate a functioning society.
