# THE SIMULATION — Preliminary Research Proposal

**Version:** 1.0  
**Date:** 14 December 2026  
**Status:** Preliminary proposal completed for review; originality not established; no implementation authorized.

## 1. Project purpose

THE SIMULATION is a lightweight artificial society designed as a transparent research and learning environment. Its agents will be used to investigate selected cognitive and social mechanisms that are discussed in theories of consciousness.

The long-term motivating question is whether artificial systems could ever have subjective experience. The project does not assume that they can, and it does not assume that they cannot.

The project explicitly separates the investigation of functional mechanisms from claims about phenomenal consciousness.

## 2. The central distinction

- **Behavioural capacity:** what an agent says or does.
- **Functional mechanism:** the internal process that causally produces or regulates that behaviour.
- **Theory-derived indicator:** a functional or architectural property that a particular theory treats as relevant to consciousness.
- **Subjective experience:** whether there is something it is like to be the system.

Evidence for one category does not automatically establish the next.

## 3. Research background

The research review identified several established lines of work:
- recurrent processing, global workspace, higher-order, attention-schema, predictive-processing, agency, and embodiment theories;
- homeostatic reinforcement learning and internal-state regulation;
- self-models, agency attribution, and self/other modelling;
- theory of mind, social learning, social influence, and adaptive partner modelling;
- causal attribution of individual and collective outcomes;
- controlled tests using interventions, matched controls, yoked replay, and preregistration;
- public artificial-agent research laboratories, including Project Theta.

A 2026 review proposes theory-derived indicators for AI consciousness (Butlin et al.). A 2026 commentary (Koch) highlights two major limits: artificial-domain calibration and cross-substrate transfer. Biological indicators do not automatically retain the same evidential meaning in digital systems.

The literature review has not established that THE SIMULATION's proposed mechanisms are novel. The project must not claim to be the first to propose artificial self-models, reciprocal interaction, internal regulation, or machine consciousness indicators.

## 4. Main research question

**How can selected functional mechanisms associated with leading theories of consciousness be implemented and causally evaluated in a small multi-agent artificial society, while keeping the evidence for those mechanisms separate from claims about subjective experience?**

This question is intentionally narrower than “How do we create consciousness?” It is researchable without pretending that the phenomenal question has already been solved.

## 5. Subquestions

1. Can agents maintain useful internal models of their own state, actions, and limitations?
2. Can agents distinguish outcomes caused by themselves, other agents, joint action, and external events?
3. How do reciprocal interaction, partner-policy changes, and partial observability affect those models?
4. Which internal mechanisms causally improve prediction, regulation, adaptation, and social coordination?
5. How do these functional mechanisms map onto indicators proposed by different consciousness theories?
6. What assumptions would be required to infer subjective experience from those indicators, and where does the evidence stop?

## 6. Research tracks

### Track A — Functional agent research

Implement and test mechanisms in a small, resource-efficient simulated environment.

Candidate mechanisms:
- persistent internal state and memory;
- perception-action feedback;
- limited internal workspace or information-sharing mechanism;
- self-model and uncertainty monitoring;
- internal regulation and goal maintenance;
- partner models and causal attribution;
- social learning and communication.

Each mechanism should be added only when its purpose, predicted effect, baseline, and evaluation method are specified.

### Track B — Consciousness-theory analysis

For each theory:
- state its central claim;
- identify its proposed consciousness-relevant mechanisms;
- translate those mechanisms into operational, theory-specific indicators;
- identify competing explanations and disagreements;
- state what evidence would support or weaken the theory;
- state what the indicator cannot establish.

Theories must not be blended into one checklist without preserving their differences.

## 7. Candidate functional experiment

A candidate study examines causal attribution under changing partner behaviour and partial observability.

**Question:** How accurately and reliably can agents attribute outcomes to themselves, partners, joint action, and external causes when partner policies change and relevant information is hidden?

**Factors:**
- full versus partial observation;
- stable versus changing partner policies.

**Measurements:**
- attribution accuracy and calibration;
- counterfactual prediction validity;
- partner-change detection delay;
- transfer to unfamiliar partners and environments;
- robustness across random seeds;
- compute and memory cost.

**Comparisons:**
- simple behavioural baseline;
- established partner-adaptation or theory-of-mind baseline;
- established causal-attribution baseline;
- combined mechanisms only if justified by results.

**Controls:**
- matched observations, actions, compute, and trial counts;
- randomized partner policies;
- held-out partners and environments;
- known causal ground truth;
- ablation of individual mechanisms;
- preregistered outcomes and exclusions;
- independent repetitions.

This candidate experiment is not yet established as novel. It must be compared against existing methods and benchmarks before implementation.

## 8. Hypothesis and failure criteria

A possible functional hypothesis is:

> Under specified partially observable conditions with changing partner policies, an agent combining explicit partner modelling and causal attribution will produce more accurate and better-calibrated explanations of outcomes than matched baselines.

This is a candidate hypothesis, not a result.

It is weakened or rejected if:
- the combined method does not outperform existing baselines;
- improvements disappear when information and compute are matched;
- performance fails on held-out partners or environments;
- counterfactual explanations do not match controlled interventions;
- results fail to replicate.

A null result is informative if the study is well controlled.

## 9. Consciousness-related interpretation limits

Even if an agent demonstrates:
- self-modelling;
- metacognition;
- recurrent information processing;
- global information availability;
- internal regulation;
- agency and social understanding;

the result would establish only the functional properties measured.

It would not independently establish subjective experience.

The artificial-domain calibration problem remains: there is no accepted independent ground-truth set of conscious artificial systems with which to calibrate indicators. The transfer problem remains: a relation between an indicator and consciousness in biological systems cannot simply be assumed to hold in digital systems.

No single self-report, behavioural test, architectural feature, or numerical score will be treated as decisive.

## 10. Methodological standards

- Separate observations, interpretations, hypotheses, and speculation.
- Record negative findings and failed predictions.
- Prefer causal interventions to verbal self-reports.
- Use matched controls and ablations.
- Preregister hypotheses, outcomes, exclusions, and analysis where feasible.
- Make code, configurations, and random seeds reproducible.
- Compare against established baselines.
- Do not call a mechanism novel until a systematic prior-art review supports that claim.
- Do not label an agent conscious based solely on its behaviour or self-description.
- Keep ethical consideration of possible future artificial welfare separate from claims that current agents are conscious.

## 11. Technical constraints

The initial implementation should remain lightweight and suitable for a computer with approximately 4 GB RAM. Python is the planned language. The initial society should remain small and modular. Complexity should be added only when the research question requires it.

No implementation is authorized by this proposal. The researcher must review and explicitly approve the next engineering stage.

## 12. Expected contributions

Realistic possible contributions include:
- an educational, inspectable artificial society;
- controlled demonstrations of selected cognitive and social mechanisms;
- reproducible experiments on self/other causal attribution;
- careful comparisons of existing methods;
- a transparent account of which functional properties are and are not demonstrated;
- a structured analysis of the assumptions involved in artificial-consciousness inference.

A breakthrough in subjective consciousness is not an expected or promised outcome.

## 13. Current limitations

- The proposed functional experiment's novelty is unresolved.
- The theories of consciousness remain disputed.
- Theory-derived indicators have uncertain cross-substrate validity.
- Artificial-domain calibration lacks independently established phenomenal outcomes.
- A simulated society cannot, by itself, close the explanatory gap between functional organization and subjective experience.

## 14. Key references

- Butlin, P. et al. (2025; journal issue 2026). “Identifying indicators of consciousness in AI systems.” *Trends in Cognitive Sciences*. https://doi.org/10.1016/j.tics.2025.10.011
- Koch, F. (2026). “Calibration and transfer in indicator-based assessments of artificial consciousness.” *Neuroscience of Consciousness*. https://doi.org/10.1093/nc/niag061
- Schilling, A. & Krauss, P. (2026). “Can artificial systems become conscious?—Recursive embodied closure as an integrative framework.” *Frontiers in Psychology*. https://doi.org/10.3389/fpsyg.2026.1950309
- Jensen, O. et al. (2025). “Adversarial testing of global neuronal workspace and integrated information theories of consciousness.” *Nature*. https://doi.org/10.1038/s41586-025-08888-1
- Corcoran, A. W. et al. (2026). “Integrated information and predictive processing theories of consciousness: An adversarial collaborative review.” *Neuroscience & Biobehavioral Reviews*. https://doi.org/10.1016/j.neubiorev.2026.106742
- Winfield, A. (2018). “Experiments in Artificial Theory of Mind: From Safety to Story-Telling.” https://doi.org/10.3389/frobt.2018.00075
- Raileanu, R. et al. (2018). “Modeling Others using Oneself in Multi-Agent Reinforcement Learning.” https://proceedings.mlr.press/v80/raileanu18a.html
- Jaques, N. et al. (2019). “Social Influence as Intrinsic Motivation for Multi-Agent Deep Reinforcement Learning.” https://proceedings.mlr.press/v97/jaques19a.html
- Hillier, D., Tan, C. & Jiang, J. (2024). “Social Learning through Interactions with Other Agents: A Survey.” https://doi.org/10.24963/ijcai.2024/892
- Project Theta. Public artificial-agent research project. https://www.projecttheta.org/ and https://github.com/TEJ555/project-theta

## 15. Final status

This document completes a **preliminary proposal**, not the scientific investigation of consciousness itself.

The next decision is whether to:
1. continue literature review until the candidate functional experiment's originality and value are clearer; or
2. approve a small, explicitly functional reproduction study based on established mechanisms.

No code or architecture has been changed. No evidence of subjective experience has been produced. The central question remains open.


## 16. Final critical-review addendum — 14 December 2026

The subsequent review of theory-derived indicators and adversarial theory testing adds two important constraints to this proposal:

1. **Indicator gaming and theory dependence:** Butlin et al. explicitly warn that behavioural and even computational indicators can be engineered into a system without necessarily establishing the target phenomenon. An implemented workspace, recurrent loop, self-model, or regulation mechanism must therefore be treated as a functional mechanism and a theory-relative indicator—not a consciousness certificate. The proposal must identify the theory motivating each indicator and the assumptions required to interpret it.
2. **Adversarial theory testing:** The COGITATE Consortium's 2025 comparison of IIT and GNWT shows the value of preregistered divergent predictions and transparent mixed results. It challenged important predictions from both theories without resolving consciousness. THE SIMULATION should isolate mechanisms, specify predictions in advance, and report results that challenge its preferred design.

Additional references:
- Butlin et al. (2025; published June 2026), “Identifying indicators of consciousness in AI systems.” https://doi.org/10.1016/j.tics.2025.10.011
- Cogitate Consortium et al. (2025), “Adversarial testing of global neuronal workspace and integrated information theories of consciousness.” https://doi.org/10.1038/s41586-025-08888-1

### Scoped research-cycle completion

The preliminary desk-research and proposal cycle is complete as a scoped package. It is **not** an exhaustive systematic review of all consciousness research, does **not** establish that the candidate experiment is original, and does **not** solve or prove the possibility of artificial subjective experience.

The next phase requires the researcher's review and explicit approval. No code or architecture changes are authorized by this document.


## 17. Session 39 critical update — functional evidence and phenomenal experience

A November 2026 conceptual analysis by Hecker identifies a potential functional fallacy: evidence that a mechanism associated with consciousness performs a function does not automatically establish that phenomenal experience itself performs that function. This does not settle whether experience has a causal role; it requires the project to specify whether each claim concerns access, a realizing mechanism, or phenomenal experience.

MACIE (2026) provides a close comparator for multi-agent causal attribution. Its current experiments assume fully observable environments and stationary policies; the authors identify non-stationarity and partial observability as limitations and future work. A 2026 explainable-MARL survey likewise describes causal explanation, evaluation standards, and adaptability as active challenges. These findings make the proposed functional benchmark relevant but do not prove it original.

A 2026 perspective on sentient AI proposes domain-specific evidence profiles and causal-mechanistic tests, while emphasizing that even strong causal evidence for a functional indicator is not proof of phenomenal consciousness. Therefore, the project should not claim originality for a general evidence framework or treat functional mechanisms as a consciousness test.

The next conceptual question is: **What additional explanatory or evidential bridge, if any, is required to move from verified functional mechanisms in an artificial system to a justified claim about subjective experience?** This question requires fair comparison of functionalist, biological/substrate-dependent, and other major positions. It is not answered by this addendum.

References:
- Hecker (2026), “The functional fallacy.” https://doi.org/10.3389/fpsyg.2026.1976104
- Weinberg (2026), “MACIE: A multi-agent causal intelligence explainer for collective behavior understanding.” https://doi.org/10.1007/s44163-026-01543-2
- Sheng et al. (2026), “From individual decisions to team emergence.” https://doi.org/10.1007/s10462-026-11598-3
- “Sentient AI in robots and agents: prolegomena for an evidence-based research program” (2026). https://doi.org/10.3389/fpsyg.2026.1903644

This update does not establish a novel theory, solve the hard problem, or authorize implementation.
