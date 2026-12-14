# Session 34 — Prior-art audit: reciprocal interaction, joint agency, and causal attribution

**Date:** Original session date not recorded  
**Project:** THE SIMULATION  
**Record note:** This lesson is preserved in study order. Its original working date has not been independently verified; 14 December 2026 is the documented compilation date for this research batch.

**Status:** Literature review and proposal audit only. No code or architecture changes.

## Research question

Does reciprocal interaction help an artificial agent maintain and update causal models of itself, other agents, and jointly produced outcomes when partners change their behaviour, compared with observation or replay?

This session tests whether that proposed question is genuinely unaddressed. The answer is not yet yes.

## Prior-art comparison

| Work | What it already covers | Consequence for THE SIMULATION |
|---|---|---|
| Jaques et al. (2019), *Social Influence as Intrinsic Motivation for Multi-Agent Deep Reinforcement Learning* | Counterfactual estimates of how one agent's actions change another agent's behaviour; causal influence supports coordination and communication. | Measuring influence or action-to-partner effects is not new by itself. |
| Schröder, Heinrich & Kopp (2025), *Towards fluid human-agent collaboration* | Dynamic collaboration, online theory-of-mind reasoning, partner inference, action planning, and reciprocal feedback loops in flexible teamwork. | The broad idea of reciprocal social reasoning integrated with action is already explicitly discussed. |
| Shi et al. (2025), *MuMA-ToM* | A multimodal benchmark for inferring goals, beliefs, and beliefs about others' goals in embodied multi-agent interactions. | Multi-agent mental-state inference already has benchmarks; a new benchmark needs a clearly distinct construct and validation. |
| Triantafyllou et al. (2024), *Agent-Specific Effects* | Formal causal attribution of one agent's action effects that propagate through other agents in multi-agent Markov decision processes; includes counterfactual quantities and estimation. | Causal contribution transmitted through other agents is already formalized. |
| Wolpert/Kawato-inspired computational joint-agency work (published in *Phenomenology and the Cognitive Sciences*) | Parallel self, other, and joint-action models; partner representations; probabilistic comparison of self-versus-joint explanations. | A self/other/joint classification architecture is not novel on its own. |
| Human joint-agency literature, including the 2024 critical review of we-agency | How people distinguish own, partner, and shared contributions; how predictability and partner identity affect agency judgments. | Human-derived constructs and measures exist, but transferring them to artificial agents needs explicit justification. |
| Venditti et al. (2025), *Contingency enables the formation of social expectations about an artificial agent* | Contingent interaction compared with yoked replay; the study uses a non-biological partner and finds contingency changes social expectations. | Live-versus-yoked comparison is an established control design, not a novel method. |
| Project Theta (public research project, 2026) | Controlled functional studies of hidden internal signals, action-contingent regulation, memory, self-modeling, transfer, matched controls, and preregistration. | A controlled artificial-agent self-model laboratory is already being developed elsewhere; our work needs a specific distinction. |
| MACIE (2026), *Multi-Agent Causal Intelligence Explainer* | Structural causal models, interventions, counterfactual trajectories, individual causal contributions, and collective synergy in multi-agent settings. | Even causal contribution plus group-level effects is already being explored in current multi-agent research. |

## Key source notes

1. Jaques et al. (2019). https://proceedings.mlr.press/v97/jaques19a.html
2. Schröder, Heinrich & Kopp (2025). https://doi.org/10.3389/frobt.2025.1532693
3. Shi et al. (2025). https://arxiv.org/abs/2408.12574
4. Triantafyllou et al. (2024). https://proceedings.mlr.press/v235/triantafyllou24a.html
5. Joint-agency computational account. https://link.springer.com/article/10.1007/s11097-022-09819-5
6. Critical review of we-agency. https://doi.org/10.3389/fpsyg.2024.1331084
7. Venditti et al. (2025). https://doi.org/10.1111/infa.12614
8. Project Theta. https://www.projecttheta.org/ and https://github.com/TEJ555/project-theta
9. MACIE (2026). https://doi.org/10.1007/s44163-026-01543-2

## What remains potentially interesting

A narrower synthesis worth investigating—not yet a novelty claim—is **calibrated causal attribution under partner change**:

> When partners' policies or hidden goals change, can an agent keep its estimates of (a) what it caused, (b) what a partner caused, (c) what required both agents, and (d) what arose independently, while remaining calibrated on unfamiliar partners and new environments?

This combines several known components. The possible research value would lie in a rigorous, shared evaluation protocol that tests all of the following together:

- attribution of individual and joint causal contributions in sequential interactions;
- partner-policy change and hidden partner state;
- calibration, not accuracy alone (an agent should know when its attribution is uncertain);
- transfer to unfamiliar partners and environments;
- matched information, action opportunities, compute, and observation counts;
- comparison against existing agent-specific effect, joint-agency, theory-of-mind, and causal-explanation baselines.

Even this combination may already exist in a paper or benchmark not yet found. A more exhaustive search is required before claiming a gap.

## Methodological cautions

- **Do not equate agency estimates with experience.** An agent can classify self/other/joint causes without there being anything it is like to be that agent.
- **Do not treat an agent's verbal explanation as privileged access to its actual causal computation.** Validate explanations against controlled interventions.
- **Do not confuse influence with responsibility.** An action can change another agent's behaviour without being the sole or morally relevant cause of the final outcome.
- **Do not confuse joint performance with individual capability.** A dyad may perform well because of one partner, shared information, or a favourable interaction history.
- **Do not use accuracy alone.** Calibration and counterfactual validity are needed, especially when agents can express uncertainty.
- **Do not claim a consciousness result.** At most, the proposed measurements concern functional causal modelling and social cognition.

## Interim verdict

The original Session 33 proposal is **not yet a defensible novel research contribution**. Most of its components have close precedents: reciprocal loops, partner adaptation, causal influence, self/other/joint agency models, causal attribution through other agents, and yoked controls.

The strongest honest next step is not to invent a new label. It is to map the exact overlap between these lines of work, inspect their actual experiments and metrics, and determine whether a validated gap remains. If no gap survives, THE SIMULATION can still be a valuable educational and engineering project that reproduces and integrates established mechanisms in a small society. That would be a legitimate outcome, not a failure.

**Progress accounting:** This session advances the prior-art audit. It does not represent progress toward solving subjective consciousness, and it does not establish originality.
