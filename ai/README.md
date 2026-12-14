# Individual Intelligence Architecture

This package is the lightweight, inspectable citizen-AI foundation for THE SIMULATION. It uses the Python standard library. It models software agents; it does not create or establish subjective consciousness.

## Cognitive systems

- **Perception and needs:** citizens receive world-supplied events, update bounded state and create short-term need goals.
- **Attention:** a bounded, goal- and need-sensitive focus system prioritises recent observations. Focus decays over simulated time and guides which matching personal memories are retrieved during decisions.
- **Episodic experience review:** after an action, citizens retain a bounded record of what they predicted, what outcome they observed, the prediction error, and a cautious lesson. This links forecast learning to autobiographical experience.
- **Revisable personal beliefs:** citizens store confidence separately from objective world state. Each evidence update records its strength, source, description, reliability and simulated time. Reliability scales how far confidence moves; contradictory evidence can lower confidence, and testimony is discounted using the listener's relationship trust.
- **Autobiographical continuity:** new perceptions can retrieve matching past episodes as explicitly labelled associations. Relevant life events also influence later action scores through a bounded, recency-weighted signal, alongside slowly accumulated personal preferences. Relationship history feeds future social quality and testimony trust.
- **Memory and consolidation:** bounded personal episodes can be grouped into explainable recurring themes.
- **Decision-making:** available actions are scored using needs, goals, personality, emotions, memories, learned outcomes and skills.
- **Neural action model:** each citizen owns a small 33-input, 8-hidden-unit multilayer perceptron. It predicts action outcome quality and trains online from that citizen's observed action outcomes using backpropagation and gradient descent. A bounded, private experience-replay buffer revisits up to two earlier outcomes whenever a new result arrives, reducing over-focus on the latest event. The model is deliberately small and uses only the Python standard library.
- **Planning:** long-term goals, subgoals, dependent steps, affordability checks, replanning and JSON planning persistence.
- **Development:** explicit life-stage advancement and experience-based skills, interests and habits.
- **Self-model and reflection:** citizens keep simplified identity, competence and outcome-reflection records.
- **Discovery:** citizens can notice deviations from expectations supplied by the world and evaluate hypotheses.
- **Social relationships:** citizens maintain personal, directional familiarity and trust.
- **Collective knowledge:** uncertain claims move between citizens with trust weighting and source provenance.

## Language and communication

- ai/language.py represents meaning with structured intent frames, generates simple English sentences and recognises a limited set of common phrase patterns.
- ai/dialogue.py handles basic turn-taking and bounded conversation history.
- ai/language_culture.py stores words explicitly taught to a citizen, supports community-specific expressions, and models trust-weighted rumour transmission. Repeated exposure increases familiarity; it does not prove a statement is true.
- ai/communication.py connects two citizen agents to dialogue, their individual memories and their relationship records.
- ai/text_bubbles.py provides short-lived, bounded text bubbles keyed to the citizen whose head they should appear above. The future Pygame renderer will read TextBubbleManager.active(world_time) and draw these bubbles above the corresponding sprites. There is no speech or audio output.

## Important boundaries

- This is a structured, template-based language prototype, not general natural-language understanding.
- New words are learned from explicit word/meaning/example records. Citizens do not yet invent and negotiate arbitrary vocabulary autonomously.
- Dialect variation is represented by community phrase mappings, not a fully evolved grammar.
- Rumours are uncertain reports. Trust changes confidence but does not establish truth; a future world/social engine must decide who meets whom and when messages spread.
- Caregiver-style vocabulary teaching is supported by passing the caregiver's citizen ID as the teacher. The world engine must decide which words children are exposed to and when.
- Text bubbles are presentation data, not a completed graphical scene. The 2D world renderer and sprite positioning are still required to display them on screen.
- The world engine must execute actions, advance time, supply available actions/resources and decide when citizens can interact.
- The neural model is a narrow action-outcome learner, not a general intelligence, language model or pretrained brain. It now starts from a reproducible prototype checkpoint trained on 3,000 designed scenarios (80 epochs, 240,000 optimizer updates), then learns separately from each citizen's own observed outcomes. Each citizen receives independent mutable copies of the pretrained weights. The checkpoint is a warm start, not a substitute for real world-generated experience.
- The neural score supplements rather than replaces the explainable decision system. Until a citizen has training examples, it does not alter action scores.
- Emotion values, attention focus, prediction review, belief confidence and self-models are computational state, not evidence that software agents feel or are conscious. Belief confidence is an agent's current estimate, not objective truth; the system has no privileged truth oracle. Autobiographical retrieval is associative rather than causal: recalling a similar event does not mean the old event explains the new one. The continuity score is deliberately bounded and inspectable. The current outcome signal is a simplified emotional-weight proxy supplied by the simulation, not a complete measurement of real-world utility.

## Neural model

The network is implemented in `ai/neural.py`; its reproducible synthetic pretraining pipeline is `python -m ai.train_neural`, and its current weights are stored in `ai/neural_checkpoint.json`. It receives a fixed feature vector describing need urgency, the action's specific need relief, action risk and energy cost, social nature, personality and action-specific personality affinity, skill readiness and previous outcome history. Its output estimates outcome quality from 0 to 1. When an action's result is recorded, the citizen trains its own network on that example and replays up to two earlier experiences from its own bounded buffer. Replay is deterministic per citizen and never shares experiences between agents. The model is intentionally modest; the prototype's held-out mean squared error fell from 0.01707654 to 0.00088729 on 500 generated validation scenarios. These figures measure agreement with the designed heuristic labels only; they do not demonstrate real-world intelligence. The world engine still needs to produce and record varied real simulation outcomes for continued citizen-specific learning.

## Run tests

From the repository root:

    python -m unittest discover -s tests -v


## World-connected learning

The medieval world runs a citizen life cycle every four world hours. Each citizen chooses among currently available actions (rest, work, eating when grain is available, and socialising when another citizen shares the tile). The world applies the chosen effects to needs, settlement grain, relationships and occupation skills, then records the measured outcome through the citizen's own neural learner and private experience replay. These are live simulation-generated experiences, distinct from the synthetic pretraining set. This is a small first step: action choices and consequences are still simplified rules, not a complete human-life model.
