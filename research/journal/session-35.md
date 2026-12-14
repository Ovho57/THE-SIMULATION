# Session 35 — Narrowing the candidate problem: causal explanations under changing partners and incomplete information

**Date:** Original session date not recorded  
**Project:** THE SIMULATION  
**Record note:** This lesson is preserved in study order. Its original working date has not been independently verified; 14 December 2026 is the documented compilation date for this research batch.

**Status:** Literature synthesis and proposal refinement only. No implementation.

## 1. Why this session exists

Session 34 showed that reciprocal interaction, partner modelling, self/other/joint agency, causal influence, and yoked replay each have established precedents. This session asks whether a narrower evaluation problem survives:

> How reliable are an agent's causal explanations of individual and collective outcomes when partner policies change and the agent cannot observe the full state?

This is a functional question about causal modelling and social decision-making. It is not a hypothesis that the agent has subjective experience.

## 2. New evidence

### A. MACIE's stated limits

Weinberg (2026), *MACIE: A Multi-Agent Causal Intelligence Explainer for Collective Behavior Understanding*, published 18 June 2026, combines structural causal models, interventional counterfactuals, Shapley-style attribution, and collective-synergy metrics.

Its own limitations section is especially relevant:
- its experiments assume stationary policies;
- its experiments use fully observable environments;
- its current evaluation covers four environments and up to four agents;
- it warns that policy-driven data, correlated agent behaviour, hidden confounders, and non-stationarity can impair causal-graph learning and counterfactual estimates;
- it identifies changing policies and partial observability as future-work directions.

Source: https://doi.org/10.1007/s44163-026-01543-2

**Critical caution:** MACIE is a recently published single-author paper. Its claims about being the first or uniquely integrated framework are the authors' positioning, not a settled field-wide consensus. The reported results need independent reproduction. The paper itself acknowledges significant limits. Its presence is a strong prior-art warning, not proof that the field is solved.

### B. Existing work already addresses the two missing ingredients separately

1. **Sudden partner-policy changes:** Zhang et al. (2023), *Fast Teammate Adaptation in the Presence of Sudden Policy Change*, explicitly studies teammates changing policy within an episode in an open Dec-POMDP and develops an adaptation method.
   https://proceedings.mlr.press/v216/zhang23a.html

2. **Adaptive partner modelling:** Xu et al. (2024), *Decentralized multi-agent cooperation via adaptive partner modeling*, addresses non-stationary partner policies using learned partner models.
   https://doi.org/10.1007/s40747-024-01421-3

3. **Theory of mind and causal coordination:** Jiang et al. (2024), *Coordination as inference in multi-agent reinforcement learning*, combines intention inference, theory-of-mind reasoning, and counterfactual causal influence in non-stationary multi-agent coordination.
   https://doi.org/10.1016/j.neunet.2024.106101

4. **Partial observability and causal identification:** Lee & Bareinboim (2020), *Causal Effect Identifiability under Partial-Observability*, establishes that causal identification under incomplete measurement is a formal problem in its own right.
   https://proceedings.mlr.press/v119/lee20a.html

5. **Causal contribution to collective outcomes:** Triantafyllou et al. (2024), *Agent-Specific Effects*, formalizes causal effects that propagate through other agents.
   https://proceedings.mlr.press/v235/triantafyllou24a.html

These results mean that simply combining the words “partner change,” “partial observability,” and “causal attribution” would not establish a new contribution. The actual mechanisms, tasks, outcomes, and baselines must be compared.

## 3. What a 2026 survey says

Sheng et al. (2026), *From individual decisions to team emergence: a survey on explainable cooperative multi-agent reinforcement learning*, reports a systematic review of 155 studies. It identifies:
- inconsistent evaluation standards and a lack of unified benchmarks;
- difficulty connecting statistical explanations to causal mechanisms;
- limited adaptability to rapidly changing collaborative relationships;
- a need for long-horizon counterfactual team analysis;
- challenges created by partial observability and non-stationarity together.

It recommends open benchmarks, stronger causal methods, long-horizon counterfactual analysis, and more robust methods for open, changing environments.

Source: https://doi.org/10.1007/s10462-026-11598-3

**Scope limitation:** its systematic search covers January 2022 to October 2025. It is useful evidence that these were recognized research challenges, but cannot establish that they remain open after October 2025. Its own limitations section acknowledges that recent work may have addressed some gaps.

## 4. Refined candidate research question

> In a partially observable multi-agent environment, how accurately and reliably can different causal-explanation methods attribute outcomes to individual agents and their interactions when partner policies change during an episode?

This is narrower than Session 33. It shifts emphasis away from proving that reciprocal interaction creates a special kind of social understanding and toward testing whether causal explanations remain valid under two interacting sources of uncertainty.

### Candidate experimental structure

A small benchmark could vary two factors:

**Factor 1 — Information available**
- Full-state observation.
- Partial observation with hidden partner state and incomplete environmental information.

**Factor 2 — Partner behaviour**
- Stable partner policy.
- Partner policy changes at a known point.
- Partner policy changes at an unknown point.

Compare:
- a simple behavioural/correlation baseline;
- an established partner-adaptation or theory-of-mind baseline;
- an established causal-attribution baseline;
- a combined approach only if the baseline comparison shows a genuine need.

### Candidate measurements

- **Attribution error:** distance between estimated and known causal contributions in a simulator where the causal process is controlled.
- **Calibration:** whether stated confidence matches actual correctness.
- **Counterfactual validity:** whether predicted outcomes under interventions match outcomes generated by the known environment.
- **Change-detection delay:** how long the method takes to recognize that a partner's policy changed.
- **Transfer:** performance with unfamiliar partner policies and held-out environments.
- **Robustness:** sensitivity to hidden variables, correlated actions, noisy observations, and limited interaction histories.
- **Efficiency:** runtime and memory use, important for the project's low-resource implementation constraints.

A system should not be rewarded for confident but incorrect explanations. Calibration and intervention-based validation are essential.

## 5. Controls and failure criteria

Required controls:
- same observation and action budgets across methods;
- matched environment seeds and partner policies;
- hidden test scenarios not used to tune methods;
- explicit ground-truth causal mechanisms;
- multiple partner types and policy-change patterns;
- independent repetitions and uncertainty intervals;
- ablations separating partner modelling from causal attribution;
- comparison with existing methods rather than only a weak baseline.

The candidate approach fails to demonstrate an advantage if:
- existing methods match its attribution accuracy and calibration;
- gains disappear when information and compute are matched;
- it fails on unfamiliar partners or hidden-state conditions;
- its counterfactual predictions are not faithful to interventions;
- results are unstable across seeds or environments.

A null result would still be useful if the benchmark and comparisons are rigorous.

## 6. Novelty assessment

**Status: unresolved.**

This candidate is more precise and more testable than the Session 33 proposal. However:
- adaptive partner models already address changing partner policies;
- theory-of-mind and causal coordination methods already combine intention inference and influence;
- causal attribution methods already address inter-agent contribution;
- MACIE explicitly identifies non-stationarity and partial observability as limitations;
- a 2026 survey already identifies benchmark standardization and long-horizon counterfactual analysis as open challenges.

The possible contribution may therefore be a carefully controlled benchmark and comparative evaluation, rather than a new theory or algorithm. That can be scientifically useful, but only if no existing benchmark already does essentially the same thing.

## 7. Relevance to the consciousness project

This proposal concerns **functional causal understanding**: whether an agent can track how its actions, other agents' actions, and hidden conditions contribute to outcomes.

Even perfect performance would not demonstrate:
- subjective experience;
- a first-person phenomenal point of view;
- feeling or awareness;
- that the system experiences its own decisions.

It could provide evidence about a cognitive function that some theories consider relevant to consciousness, but that connection would remain theory-dependent and insufficient to establish phenomenal experience.

## Interim conclusion

The best current direction is a reproducible benchmark study of causal explanation under changing partners and partial observability. It is a candidate research direction, not a proven novelty claim. The next stage must compare existing implementations and benchmarks, especially those published after October 2025, before the project chooses a contribution.

No consciousness discovery has been made. No code or architecture has been changed.
