# THE SIMULATION

A lightweight, persistent artificial society simulation. Its setting is an original medieval fantasy realm, beginning in the **Vale of Alder**.

## Project vision

THE SIMULATION is an experimental society of autonomous software agents living in a world shaped by geography, resources, settlements, social ties and political institutions. Citizens have identities, needs, goals, memories, beliefs and relationships. The simulation engine advances the world while citizens make decisions within its rules.

The setting takes broad inspiration from medieval political fantasy: castles, noble houses, villages, markets, old roads, forests, rivers, harvests, rivalries and alliances. All places, houses, people and lore in this project are original.

> Citizens are software agents. Their apparent autonomy comes from programmed decision-making, state, memory and interactions; it is not evidence of subjective consciousness.

## Current world: The Vale of Alder

- A 15 × 11 tile region with plains, forests, hills, mountains, rivers and marshland.
- Three settlements: Alderkeep (capital), Willowmere (village) and Thornford (town).
- Two noble houses with separate treasuries, influence and loyalty.
- Eight founding adults arranged in four households.
- Occupations include steward, healer, blacksmith, herbalist, farmer, weaver, scout and scribe.
- A calendar with hours, days, years and four seasons.
- Shared settlement stores for grain, timber, stone, iron, livestock and coin.
- Daily food consumption, seasonal harvest yields, workshop production and market days.
- Citizen movement across passable terrain and travel memories.
- Trade transfers goods between settlements without creating resources.

## AI systems

The `ai/` package contains explainable citizen cognition: needs, personality, emotions, memory, goals, decisions, planning, development, discovery, relationships, collective knowledge and structured language.

Citizens communicate through short text messages. The text-bubble manager provides timed presentation data for a future 2D renderer; there is no speech or audio output.

## Run the world preview

Requires Python 3.10 or newer.

```bash
python -m world.demo
```

Run all automated tests:

```bash
python -m unittest discover -s tests -v
```

## Development roadmap

1. Build and test the world rules before graphics.
2. Connect citizen decisions to real world actions and resource costs.
3. Add household routines, travel, work, social encounters and politics.
4. Add persistence for the world and citizen state.
5. Build a 2D Pygame renderer with overhead text bubbles.
6. Add deeper culture, institutions, history and inter-generational change.

## Design principles

- Keep world state separate from each citizen's private beliefs and memories.
- World rules are authoritative for geography, resources, time and events.
- Citizens only perceive what they could plausibly observe or learn.
- Keep systems lightweight, inspectable and testable.
- Do not confuse sophisticated simulated behaviour with proof of consciousness.

**Status:** medieval world foundation implemented; full 2D visualization and end-to-end citizen autonomy remain in development.


## Occupation work and learning

The world life cycle now resolves work against the current settlement and local
conditions instead of awarding a generic practice result. Farmers add grain
according to fields, season, weather and skill. Blacksmiths consume iron and
timber before adding coin value. Weavers produce wool from available livestock.
Herbalists gather herbs where suitable terrain is nearby, and healers consume
herbs to improve the community safety need. Scouts, scribes and stewards record
occupation-specific observations in their own memories.

Work outcomes feed the citizen's development skill, episodic memory, action
outcome estimate and private neural experience replay. Skills and remembered
outcomes can therefore change later work choices. These are early, deliberately
small economic rules: the simulation still needs long-run balancing and tests
across many seasons before we can claim that learning reliably improves society.


## Autonomous travel, conversation and learning evaluation

The world engine now computes passable four-direction routes and moves citizens
one map tile per world hour. Destination selection considers occupation and
settlement suitability; scouts record settlements they have visited, while
workers can travel toward places with more useful fields, materials, livestock
or gathering terrain. Travel departures and arrivals enter the chronicle.

Citizens who share a tile now exchange bounded four-turn text conversations.
The opening statement can reference observed local weather or settlement
stores. Dialogue retains a topic for the pair, and every utterance is recorded
in both citizens' memories and the text-bubble manager. This remains a small
structured-language system, not unrestricted human conversation.

A repeatable long-run measurement script is available:

    python -m experiments.learning_evaluation --days 90

It reports skill changes, neural training examples, travel, conversations and
early-versus-late work-success samples. This is an evaluation instrument, not
a claim of demonstrated learning improvement. A controlled baseline and
multiple repeat runs are still required.
