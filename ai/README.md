# AI Architecture

This package contains the individual intelligence systems for THE SIMULATION.

## Design decisions

- The first world generation is planned to contain eight adult founders arranged
  into four established couples.
- Relationships are part of the simulation state; they are not inferred from
  personality alone.
- Having children is not automatic. Family growth will depend on individual
  choices, relationships, health, resources, age and world rules.
- Each citizen has their own personality, needs, goals and memory.
- Decisions are made locally by a lightweight, explainable hybrid system.
- Learning will be introduced gradually through recorded outcomes and
  measurable changes in preferences. Agents do not have consciousness.

## Current modules

| Module | Responsibility |
|---|---|
| `models.py` | Shared data structures |
| `personality.py` | Reserved for future personality development |
| `needs.py` | Need urgency and time-based changes |
| `memory.py` | Bounded personal memory and recall |
| `decision.py` | Explainable action scoring and selection |
| `agent.py` | Individual citizen behaviour |

## First milestone

Create one citizen, give them needs and goals, provide a set of actions that
the world makes available, and inspect why the decision system selects one.

No external AI service or machine-learning framework is required for this
first milestone. The package uses Python's standard library.
