# Session 29 — A controlled experiment to test the functional contribution of closed-loop regulation

**Record note:** This lesson is preserved in study order. Its original working date has not been independently verified; 14 December 2026 is the documented compilation date for this research batch.

**Status:** Preliminary research-proposal draft prepared by the assistant. It has not been reviewed by the researcher, preregistered, implemented, or tested. It is not a consciousness detector.

## 1. Narrow research question

In a simple artificial environment, does combining (a) action-contingent feedback and (b) internal-state regulation improve an agent's functional self-model and adaptation beyond what either mechanism achieves alone?

This is deliberately narrower than "Can an artificial system become conscious?" The proposed experiment can test functional organization. It cannot determine whether an agent has subjective experience.

## 2. Candidate hypothesis

**H1 — interaction hypothesis:** Agents with both action-contingent feedback and internal-state regulation will show greater improvement in self-model stability and adaptation after environmental changes than would be predicted by adding the separate effects of either mechanism.

This is a proposed sharpened hypothesis inspired by REC, not a claim made verbatim by Schilling and Krauss. It is also not yet established as novel. It must be compared with prior work before any novelty claim.

**H0 — no special interaction:** The combined condition performs no better than the additive effects of the two mechanisms. Any benefit can be explained by feedback, regulation, extra information, or additional learning opportunities separately.

**Alternative explanation:** A standard predictive model with sufficient training and information may achieve the same performance without the proposed REC-style organization.

## 3. Experimental design

Use a small, controlled virtual environment with simple changing conditions. An agent observes the environment, selects actions, and has a small number of internal numerical variables that affect its continued operation in the task.

A 2 × 2 factorial design varies two factors:

| Condition | Action-contingent feedback | Internal-state regulation |
|---|---|---|
| A | No (yoked feedback) | No |
| B | Yes | No |
| C | No (yoked feedback) | Yes |
| D | Yes | Yes |

- **Action-contingent feedback:** The agent's action causally changes the next environment state and the resulting observation.
- **Yoked feedback control:** The agent receives a matched stream of observations from another run, so it receives comparable information but its own actions do not cause those observations.
- **Internal-state regulation:** The agent tracks task-relevant internal variables and selects actions partly to keep them within defined operating ranges.
- **No-regulation control:** The comparison agent has matched computational capacity and receives matched task exposure, but the internal variables do not regulate its action selection.

The exact task, state variables, observation format, action space, and learning algorithm must be specified before implementation. The environment should be simple enough to run on modest hardware.

## 4. What to measure

### Primary outcomes

1. **Adaptation after a rule change:** How quickly and reliably does the agent recover performance when the environment changes?
2. **Self-caused versus externally caused change:** Can the agent correctly identify whether a state change resulted from its own action or from an external event?
3. **Self-model stability:** Do internal estimates of the agent's own capabilities and state remain coherent while still updating when evidence changes?

### Secondary outcomes

- Accuracy of predicting action consequences.
- Calibration of uncertainty (whether confidence tracks actual accuracy).
- Transfer to a new environment with similar causal structure.
- Performance and stability after a controlled change to an internal variable.

These are functional measures. None directly measures phenomenal consciousness.

## 5. Essential controls

- Match model capacity, training time, memory access, observations, and computational budget as closely as possible.
- Use yoked replay so the control is not simply deprived of information or experience.
- Randomize environment changes and starting conditions.
- Repeat across independently initialized agents and multiple random seeds.
- Include a simple predictive-processing baseline to test whether ordinary prediction and updating explain the results.
- Separate training and evaluation environments to reduce memorization.
- Define primary outcomes and analysis before examining results.
- Determine the number of runs through a power or precision analysis rather than choosing a convenient sample size.
- Record negative results and implementation failures.

## 6. Analysis logic

The central statistical question is whether the combined condition (D) shows an interaction beyond the separate contributions of feedback and regulation.

- If only feedback helps, the result supports the value of action-contingent learning, not a special combined closure effect.
- If only regulation helps, the result supports internal-state control, not a special combined closure effect.
- If both help independently but their combination is merely additive, the proposed interaction hypothesis is weakened.
- If the combination produces a robust, replicated interaction after controls, it supports the narrower claim that the combination contributes something beyond either component alone.
- If a matched predictive-processing baseline performs equally well, the result weakens the claim that REC-style organization adds explanatory value for these tasks.

A positive interaction would still not show that REC is a complete theory, that it is unique, or that the agent is conscious.

## 7. What would count against the hypothesis?

The proposal must be allowed to fail. The interaction hypothesis would be weakened if:
- the combined condition does not outperform the additive expectation;
- the effect disappears when information, memory, compute, and training exposure are matched;
- yoked-feedback agents perform equally well;
- a simpler predictive model explains the same results;
- results fail to replicate across seeds or task variations.

If these outcomes occur, they should be reported rather than explained away by adding unplanned assumptions.

## 8. What this experiment cannot answer

Even a successful experiment would show only that a particular organization improves certain functional abilities in a specified task.

It would not establish:
- that the agent feels its internal states;
- that it has a first-person point of view;
- that its self-model is phenomenal;
- that there is something it is like to be that agent.

A separate theory would be needed to explain why these functional properties should imply subjective experience, and a defensible method would be needed to assess that claim. No accepted decisive artificial-consciousness test currently exists.

## 9. Feasibility and stopping rule

The first version should be a small simulation, not a large neural network. A rule-based or compact learned agent may be sufficient to test the causal structure. Complexity should be added only if the simple model cannot answer the defined question.

Do not begin implementation until:
1. the researcher reviews and approves the research question;
2. the environment and variables are operationally defined;
3. competing explanations and controls are specified;
4. a basic analysis plan is written;
5. the literature review checks whether the proposed interaction has already been tested.

Stop or redesign if the controls cannot isolate action contingency from extra information, or regulation from extra computational capacity.

## 10. Prior-art warning added after the initial draft

Targeted searches found additional neighboring work that overlaps with the proposed measures:

- Predictive-processing models have already simulated self/other distinction and agency attribution.
- Causal-inference accounts of agency already argue that simple contingency detection is insufficient and require self/world models and causal reasoning.
- Formal causal models of agents already define agency in terms of how policies would change under different action-to-world causal relationships.
- A 2026 author-hosted paper proposes quantitative signatures for synthetic self-model maintenance; its claims require independent scrutiny, but its existence means the project cannot claim that this measurement area is untouched.
- A 2026 arXiv preprint reports controlled computational work on the development of agency in minimal neural systems; it is preliminary and not treated as established evidence.

Therefore, the measures and component manipulations below are established or overlapping research territory. The factorial interaction remains a candidate question only. It is not a novelty claim. Sessions 30 and 31 record the prior-art audit. A systematic search and direct comparison with existing models are mandatory before this proposal can be considered original.

## 11. Sources informing the draft

- Schilling, A. & Krauss, P. (2026). "Can artificial systems become conscious?—Recursive embodied closure as an integrative framework." *Frontiers in Psychology*, 17, 1950309. https://doi.org/10.3389/fpsyg.2026.1950309
- Seth, A. K. & Bayne, T. (2022). "Theories of consciousness." *Nature Reviews Neuroscience*, 23, 439–452. https://doi.org/10.1038/s41583-022-00587-4
- Wiktor (2021). "Bayesian theories of consciousness: a review in search for a minimal unifying model." *Neuroscience of Consciousness*. https://doi.org/10.1093/nc/niab038- "A Predictive Processing Model of Perception and Action for Self-Other Distinction" (2018). https://pmc.ncbi.nlm.nih.gov/articles/PMC6287016/
- Zaadnoordijk, Besold & Hunnius (2019). "A match does not make a sense: on the sufficiency of the comparator model for explaining the sense of agency." https://doi.org/10.1093/nc/niz006
- Kenton et al. (2023). "Discovering agents." *Artificial Intelligence*, 322, 103963. https://doi.org/10.1016/j.artint.2023.103963
- Morrison (2026). "The Self-Model Test: A Measurement Protocol for Synthetic Self-Models." Author-hosted research paper; independent validation should be checked. https://blakemorrison.com.au/papers/the-self-model-test/
- Ye (2026). "From Prediction to Self: Developmental Conditions for Agency in Minimal Neural Systems." arXiv preprint. https://arxiv.org/abs/2606.05605

## Current conclusion

A preliminary experiment is specified, but targeted prior-art searches show that most of its ingredients and measures overlap with existing work. Its originality is unestablished. The next task is systematic comparison with existing predictive-agency, homeostatic-RL, and synthetic-self-model approaches. It remains unreviewed, unimplemented, and strictly functional; it cannot establish subjective experience.
