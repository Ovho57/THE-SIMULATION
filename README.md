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
4. Complete and verify persistence for the world and citizen state. (Implemented.)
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

## Daily routines, social dynamics, markets and house governance

Citizen decisions now follow an hourly routine: night recovery is prioritised from
22:00 through 05:00, work is available during the daytime work block, meals are
available at meal periods or when hunger is urgent, and social activity is
available in the evening. Decisions still respond to need urgency rather than
blindly forcing a timetable, so emergencies can interrupt routine behaviour.
The world currently resolves agent actions every four hours; this is a coarse
schedule, not minute-by-minute animation.

Social encounters select less-contacted pairs instead of repeatedly choosing
the same two people. Conversation topics reflect local scarcity, weather and
settlement stores. Relationship familiarity and trust are updated separately
inside each citizen's private social model; interaction quality is influenced
by empathy, stress and existing familiarity.

Settlement markets now match stock surpluses with deficits. Every completed
trade moves goods from a seller to a buyer and transfers the corresponding coin
payment; the market does not create goods or money. Settlements retain reserve
targets based on population and productive capacity.

Noble houses collect a modest levy from coin actually held at their seat.
When a seat faces low grain reserves, a house with sufficient treasury can fund
grain relief from another settlement's genuine surplus. Food scarcity affects
legitimacy, while treasury and loyalty influence political standing. House
alliances and rivalries update from their changing political positions. These
are early deterministic institutions, not a complete feudal legal system.

The evaluation now runs multiple reproducible matched trials. Each adaptive
group and its control receive the same weather and starting-stock variation.
The report compares citizen skill gains, work outcomes, neural updates and
settlement stock changes. Run:

    python -m experiments.learning_evaluation --days 90 --trials 5

A positive measured skill difference is not by itself proof of better decisions,
a healthy economy or general intelligence; inspect the full trial report.


### Relationship development

Personal relationship records now classify encounters as positive or negative and
derive a cautious social stage: stranger, acquaintance, friend or rival. Friendship
requires several positive encounters, growing familiarity and sustained trust;
rivalry requires repeated negative encounters and low trust. These labels are
derived from each citizen's own relationship record rather than imposed globally.
They are early relationship signals, not a complete model of human friendship,
conflict, reputation or reconciliation.


## World persistence

World sessions can now be saved as versioned, human-readable JSON and resumed
without rebuilding the founding scenario. Saves preserve the map, calendar,
settlement inventories, noble houses, citizens' needs, emotions, memories,
beliefs, relationships, goals, plans, development, neural weights, private
experience replay, dialogue history, text-bubble state, chronicles and the
world engine's random sequence and event history.

The save writer uses an atomic temporary-file replacement. The loader checks
the save format and version and only reconstructs classes from the project's
`ai` and `world` packages; it does not use Python pickle.

Save a new run after 48 simulated hours:

```bash
python -m world.demo --hours 48 --save saves/vale.json
```

Resume that exact world for another 24 hours and save it again:

```bash
python -m world.demo --load saves/vale.json --hours 24 --save saves/vale.json
```

The JSON save belongs to the user running the simulation and should be kept
somewhere with enough free storage. Do not edit its internal fields by hand.


## Citizen identity and personal history

Every founding citizen now has an individual biography, household links, formative
background, personal values, interests and initial preferences. Important events
and action outcomes enter a bounded personal life history. Experiences can gently
shift preferences for the tags involved; values shift more slowly. The decision
scorer uses those preferences and values when comparing world-available actions,
and records when identity meaningfully affected a choice.

Identity remains private to each citizen: one person's experience does not
automatically rewrite another person's values. The profile and its history are
included in world persistence. These are inspectable simulation variables, not
evidence that an agent has subjective experience or human consciousness.


## Advanced dialogue and personal communication

Conversation now reflects the speaker's personality, current emotional state and
relationship with the listener. Empathy, sociability, patience, diligence,
confidence, trust and familiarity influence warmth, formality and directness.
These are bounded presentation tendencies, not fixed character scripts.

When a citizen receives a question, the communication layer can search that
citizen's own recent memories for matching details. It answers from an episode
only when there is a relevant memory match; otherwise it retains an explicit
uncertainty response. Question and feeling phrases are parsed into more useful
topic/emotion fields, and request wording varies with directness.

This remains a constrained, inspectable language system. It does not generate
arbitrary human-level conversation or guarantee that every interpreted phrase
has been understood correctly.


## Personal vocabulary and settlement dialects

Each citizen owns a private lexicon. Citizens can explicitly teach one another
words with meanings and examples; the learner stores teacher provenance,
confidence and exposure count. Trust in the teacher can modestly influence
initial confidence. Known words are expanded during interpretation, while
unknown words remain unchanged rather than being guessed.

Each settlement has a language community with local expressions for standard
phrases. Citizens registered to that settlement community use and interpret
those expressions during conversations. Personal lexicons and community
vocabularies are included in world persistence.

This is explicit, bounded vocabulary learning and dialect mapping—not
open-ended language acquisition or a complete model of culture.


## Optional 2D graphical preview

The optional Pygame renderer draws the terrain map, settlements, moving
citizens and their overhead dialogue bubbles. It also shows settlement grain
stores, occupations and recent world events. The simulation itself remains
pure Python and does not require Pygame.

Install the graphical dependency on a desktop Python environment:

    pip install -r requirements-visual.txt

Launch a new 120-hour visual run:

    python -m world.visual_demo

Useful controls: **Space** pauses/resumes, **Right Arrow** advances one hour,
**S** saves when a save path was supplied, and **Esc** exits. Example with
persistence:

    python -m world.visual_demo --hours 120 --save saves/vale.json
    python -m world.visual_demo --load saves/vale.json --hours 48 --save saves/vale.json

The console preview remains available with `python -m world.demo`. On Android
Termux without a configured graphical desktop, use the console preview; the
Pygame window requires a working graphical display.


## Browser-based pixel world viewer (v1)

THE SIMULATION includes a browser observer with a top-down pixel-art map,
settlements, citizen sprites, a live world clock, settlement stores and a
chronicle. Pan by dragging or using WASD/arrow keys; zoom with the mouse wheel
or the zoom controls; click a citizen to inspect their current status.

Start the Python simulation server from the repository root:

```bash
python -m world.web_server
```

Then open **http://127.0.0.1:8765** in a browser on the same device. The
browser controls the actual Python world engine through a small local API;
Run, Pause, speed and one-hour stepping all advance the same simulation state.
The server is local and intended for personal testing, not public deployment.


## Origin scenario v2

The default playable scenario begins with exactly two citizens: Edric Vale (male) and Mara Vale (female). They begin in Alderkeep; Willowmere and Thornford are uninhabited locations in the region. The earlier eight-founder scenario remains available through `create_founders_world()` for legacy tests and experiments.
