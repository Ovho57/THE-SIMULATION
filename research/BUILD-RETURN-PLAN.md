# THE SIMULATION — Return to Building: Functional Consciousness-Inspired Society

**Date:** 14 December 2026  
**Status:** Engineering direction approved; existing implementation must be audited before changes.

## 1. Decision

The research-only phase is paused. THE SIMULATION returns to engineering.

The project will build a small artificial society whose agents implement selected cognitive mechanisms discussed in consciousness research. The working ambition may be described informally as exploring a **partial consciousness-like architecture**, but the technical and scientific description must be more precise:

> We are building agents with selected consciousness-associated functional capacities. We are not claiming to have created partial phenomenal consciousness.

No current test can establish that an agent has subjective experience. The project must keep this question open.

## 2. What the research contributes to engineering

The research is not a blueprint for consciousness. It gives us design constraints and testable mechanisms:

- **Perception and action:** agents receive observations, form interpretations, choose actions, and receive consequences.
- **Persistent internal state:** needs, goals, uncertainty, and other internal variables persist across simulation steps.
- **Memory:** distinguish episodic records of events from learned beliefs or general knowledge.
- **Attention / limited workspace:** a bounded mechanism selects which information is made available to multiple decision processes at a given step. This is a functional analogy, not proof of a global neuronal workspace.
- **Self-model:** each agent estimates its own state, capabilities, recent actions, and uncertainty. The estimate must be allowed to be wrong.
- **Agency and causal attribution:** agents test whether outcomes were caused by themselves, another agent, joint action, or the environment.
- **Social modelling:** agents maintain revisable estimates of other agents' goals, knowledge, and likely behaviour.
- **Internal regulation:** internal variables influence priorities and action selection; regulation must be causally testable rather than merely decorative.
- **Language:** dialogue should express information available to the agent, including uncertainty and memory limits. Fluent dialogue must not be treated as evidence of experience.

These mechanisms are candidates for experiments. They are not a checklist that, when completed, equals consciousness.

## 3. Audit the existing project before rebuilding

The repository README currently describes an existing Python simulation and an `ai/` package containing needs, personality, emotions, memory, goals, decisions, planning, development, discovery, relationships, collective knowledge, structured language, and a small neural decision model. It also describes a 2D browser observer and a two-founder wilderness world.

Therefore, do not assume the repository is empty or start a parallel implementation.

First inspect the actual source tree, tests, and current runtime. Map each existing module to:
1. its state inputs;
2. its outputs and side effects;
3. who owns and updates its state;
4. whether it is deterministic and testable;
5. what evidence demonstrates it works;
6. whether it duplicates another module.

Identify dead code, tightly coupled logic, hidden state, and untested assumptions. Preserve working systems unless a measured reason supports changing them.

## 4. Proposed build sequence

### Stage 0 — Baseline audit

- Run the existing test suite.
- Run the simulation and browser observer.
- Record current behaviour, runtime, memory use, and known defects.
- Draw the actual data flow from world observation to agent decision to world action.
- Document existing modules and identify the smallest safe next change.

**Exit condition:** a verified baseline and an architecture map. No redesign based only on guesses.

### Stage 1 — One agent's continuous loop

Make one agent's cycle explicit:

1. receive a bounded observation;
2. update internal state;
3. retrieve relevant memories;
4. estimate self-state and uncertainty;
5. select a limited set of information for current processing;
6. generate candidate actions;
7. choose an action according to goals and constraints;
8. act through world rules;
9. compare expected and actual outcomes;
10. update memory and self/other models.

Log each transition so a researcher can inspect why an action occurred.

**Exit condition:** deterministic tests show that observations, internal updates, decisions, actions, and learning records are causally connected.

### Stage 2 — Internal regulation and needs

- Define each variable, range, update rule, and source of change.
- Separate world facts from an agent's possibly mistaken beliefs.
- Ensure needs influence decisions through explicit, testable pathways.
- Test conflicting needs and recovery from disturbances.

**Exit condition:** interventions to internal variables produce predictable, measurable changes, with matched controls.

### Stage 3 — Memory, self-model, and uncertainty

- Separate episodic memory, semantic knowledge, current belief, and self-estimate.
- Give memories timestamps and provenance.
- Allow forgetting or retrieval failure where justified.
- Track confidence and uncertainty.
- Test mistaken self-beliefs and correction after feedback.

**Exit condition:** tests establish what information is retained, retrieved, misremembered, and used in decisions.

### Stage 4 — Limited workspace and attention

- Implement a bounded selection mechanism rather than making every internal fact globally available.
- Record what entered the workspace, what was excluded, and why.
- Test whether selected information changes multiple downstream processes.
- Compare against an unrestricted-information baseline.

**Exit condition:** causal ablations show what the selection mechanism contributes. Do not call this a biological or phenomenal consciousness implementation.

### Stage 5 — Agency and social world

- Give agents partial observations and distinct information.
- Track self-caused, other-caused, joint, and environmental outcomes.
- Introduce partner behaviour changes.
- Test prediction, coordination, communication, and causal attribution.
- Use held-out situations and known causal ground truth.

**Exit condition:** performance is measured against simple and established baselines; failure cases are recorded.

### Stage 6 — Language and 2D society

- Ground statements in agent memory, beliefs, goals, and current observations.
- Distinguish observation from inference and uncertainty.
- Let dialogue affect the world only through explicit actions and rules.
- Keep the population small and computationally affordable.
- Add births and inter-generational development only after identity, relationships, resources, and world rules are reliable.

**Exit condition:** dialogue is traceable to internal state and social interactions remain reproducible.

## 5. Engineering principles

- Keep Python implementation lightweight for the project's 4 GB RAM constraint.
- Prefer simple, inspectable mechanisms before neural networks.
- A neural model must earn its place through comparison with a simpler baseline.
- Keep world rules separate from agent cognition.
- Keep each agent's private state separate from public world state.
- Use seeded randomness and reproducible experiments.
- Add unit tests for each mechanism and integration tests for complete cycles.
- Log causal explanations without treating explanations generated after the fact as proof of the actual cause.
- Do not add complexity merely to make agents appear more human.
- Do not use self-reports, emotional language, or convincing dialogue as consciousness tests.

## 6. Evidence labels

Every result must be labelled as one of:

- **Implemented:** code exists.
- **Functionally tested:** a defined test demonstrates a capability.
- **Causally supported:** intervention and controls show a mechanism contributes to the outcome.
- **Theory-relative indicator:** a feature is relevant under a named consciousness theory.
- **Phenomenal status unknown:** no conclusion about subjective experience follows.

A system may reach the first four labels while the fifth remains unresolved.

## 7. Immediate next engineering task

Begin with Stage 0, not a new neural network and not a claim of consciousness.

Inspect the current repository implementation, execute its tests, and produce:
- a module inventory;
- an agent-cycle diagram;
- a list of verified working features;
- a list of bugs, missing tests, and architectural risks;
- a minimal sequence of changes ranked by value and cost.

Only then modify code, one small tested change at a time.

## 8. Research status and stopping rule

The literature investigation is **paused, not abandoned**. Resume it when implementation results create a specific question that needs scientific review, or when a new claim requires checking against prior work.

The engineering project continues, but the consciousness question remains open. Any claim that a mechanism creates subjective experience triggers a return to investigation before that claim is published or built upon.

---

## INVESTIGATE PAUSED — BUILD PHASE RESUMED

Research is paused at the current evidence boundary. THE SIMULATION returns to implementation, beginning with a baseline audit of the existing code. The next research investigation will be triggered by a concrete result, contradiction, or unresolved mechanism—not by pretending the consciousness problem has been solved.
