# THE SIMULATION

A lightweight, persistent artificial society simulation. The default world begins at the **first dawn of humanity**, with two people living in an untamed river valley.

## The starting world

- A 15 × 11 wilderness map with open grassland, woodland, hills, marsh and a winding river.
- One primitive camp: a simple shelter and a small fire.
- Exactly two founders: Aren and Ena, one male and one female.
- No kingdoms, towns, noble houses, currency, roads or modern technology.
- Survival begins with gathering wild food, collecting fallen wood, resting, exploring and learning.
- The world clock tracks hours, days, years and seasons.

The original medieval scenario remains available through `create_founders_world()` for older experiments; it is no longer the default world.

## AI systems

The `ai/` package contains explainable citizen systems: needs, personality, emotions, memory, goals, decisions, planning, development, discovery, relationships, collective knowledge, structured language and a small neural decision model.

Citizens are software agents. Their apparent autonomy comes from programmed decision-making, state, memory and interactions; it is not evidence of subjective consciousness. Dialogue is structured and limited, not unrestricted human-level conversation.

## Run in Termux or desktop

Requires Python 3.10 or newer.

```bash
python -m world.demo
```

## Browser pixel observer

Start the local server:

```bash
python -m world.web_server
```

Open **http://127.0.0.1:8765** in the browser on the same device. The browser connects to the live Python simulation, not a static mock. Use Run/Pause, one-hour stepping, speed controls, pan and zoom, and tap a person to inspect their needs and status.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Personal-history trajectory experiment

Run a controlled 24-day comparison of citizens with positive social, adverse social and neutral formative histories:

```bash
python -m experiments.life_trajectory_evaluation --days 24
```

The experiment holds personality, needs, available actions and initial identity summaries constant. It compares a branch with formative episodes available for retrieval against a matched control with episodic recall disabled. Both branches update their own preferences from trial outcomes. It reports distinct action paths and the fraction of decisions changed by episode recall. This isolates one functional contribution of episodic recall in a simplified model; it is not evidence of realistic human social development or subjective experience. It is also run in continuous integration.

## First Dawn autobiographical integration probe

Run a matched probe through the real First Dawn citizen action lifecycle:

```bash
python -m experiments.first_dawn_history_integration
```

It compares a control with supportive and adverse community episodes while holding the generated world, citizen state and action menu constant. The probe isolates episodic recall from the preference summary, and is intentionally a one-decision integration check rather than a claim of robust social development or subjective experience. It is run in continuous integration.

## Design principles

- World rules own geography, resources, time and events.
- Each citizen has private memories, beliefs, goals and relationships.
- Actions must change the world through explicit rules and resource costs.
- Keep systems lightweight, inspectable and testable.
- Do not confuse simulated behaviour with proof of consciousness.

**Current limitation:** population growth, births, family formation and inter-generational development are not yet implemented. The first two people are the starting population, not a guarantee of automatic future generations.
