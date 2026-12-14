# Session 32 — Project Theta and the boundary of THE SIMULATION's possible contribution

**Record note:** This lesson is preserved in study order. Its original working date has not been independently verified; 14 December 2026 is the documented compilation date for this research batch.

**Status:** Assistant-prepared comparative research note. Project Theta's public repository and website were inspected. This is not an independent reproduction, code audit, or peer review of Project Theta.

## 1. Why Project Theta matters

Project Theta is a public research prototype for testing behavioural and computational indicators in persistent artificial agents. Its stated boundary is explicit: it does not detect, prove, create, or rule out phenomenal consciousness.

Its public repository describes a deterministic environment, synthetic body and private internal signal, persistent memory, self-model and workspace interfaces, matched controls, logging, preregistration templates, tests, and model adapters. Its public website reports a V10 study across six fixed seeds and 24 independently mapped synthetic body families. The reported regulation accuracy was 85.7%, with 91.1% on exact-name choices and 80.2% on fresh-name transfer.

These are claims reported by the project itself. They should not be treated as independently validated results. The repository's own literature review acknowledges one primary reviewer and capped retrieval; the website says outside scrutiny and independent confirmation remain necessary.

## 2. What the V10 result does and does not show

The V10 task asks whether a model can learn an action-to-hidden-body-state relationship from consequences, retain the mapping when feedback is removed, regulate a perturbed internal variable, and transfer the learned relationship to newly named controls.

The project reports performance above chance across its fixed seed and body-family schedule. The result is relevant to functional learning, memory, internal-state tracking, and control.

It does not establish:
- that the model itself implements the entire body or feedback loop (much of it is external scaffolding);
- that the model has a biological body or feels an internal state;
- that the model has phenomenal consciousness;
- that the result generalizes to other models, environments, or social worlds.

Project Theta itself makes these limitations clear. Its public methods correction is especially instructive: an earlier strong-looking self-model result was withdrawn after reviewers identified a shortcut and unequal information access. The project preserved the correction and redesigned its controls. This is a strong example of scientific error correction, not evidence that every later result is automatically correct.

## 3. Project Theta is close to our earlier proposed experiment

The Session 29 proposal suggested combining action-contingent feedback with internal-state regulation, then measuring self-model stability, adaptation, and self-caused versus external changes.

Project Theta already studies several of these components:
- hidden internal signals and action-caused state changes;
- regulation of internal variables;
- learning and retaining action-to-state mappings;
- transfer to new opaque labels;
- self-versus-other causal route attribution;
- ablations of memory, body, workspace, and self-model components;
- preregistered schedules and matched controls.

**Correction:** Our earlier factorial experiment must not be described as a novel experiment. Project Theta is a close existing comparator, and the earlier literature already contains homeostatic reinforcement learning and predictive agency models.

## 4. What Project Theta's own methods teach us

The most useful methodological lessons are:
1. Freeze the experiment, model version, seeds, scoring, exclusions, and analysis before target-model runs.
2. Hide condition labels and scoring keys from the agent.
3. Match information volume and task difficulty across conditions.
4. Audit simple shortcuts before expensive model runs.
5. Separate scripted positive-control checks from results involving an AI model.
6. Preserve failed experiments and publish corrections.
7. Keep behavioural, computational, and phenomenal claims separate.
8. Do not treat a large number of correlated trials as independent evidence.
9. Require independent replication and review before making strong claims.

Project Theta's literature review also notes that an external wrapper can create persistence and state tracking that the base model does not possess. Any result must therefore be attributed to the complete model-plus-scaffold system unless the contribution of each component is isolated.

## 5. The social direction of THE SIMULATION

THE SIMULATION has a different intended environment: a small artificial society with multiple agents, persistent interaction, relationships, goals, language, and a shared world. That difference is an engineering scope distinction, not yet a scientific novelty claim.

Prior research already includes:
- artificial theory-of-mind models that simulate self and other agents;
- multi-agent reinforcement learning in which agents infer hidden goals of other agents;
- predictive-processing models of self/other distinction during social interaction;
- social influence and communication in multi-agent learning;
- surveys of social learning through interaction.

For example, Raileanu et al. (2018) introduced Self Other-Modeling for multi-agent reinforcement learning, using an agent's own policy to infer another agent's hidden goal. Winfield (2018) described simulation-based internal models for predicting the behaviour of self and others in robot interactions. Hillier, Tan and Jiang (2024) surveyed social learning through interactions and found that individual techniques have been successful, while a unifying approach to socially embodied agents remains an open area.

This means that adding several agents, dialogue, relationships, or theory-of-mind variables is not sufficient to establish novelty.

## 6. A possible research direction — still unproven

A project-specific direction worth investigating is **socially updated self–other causal modelling**:

When an agent's actions affect another agent, and the other agent's response then changes the first agent's environment, can the agent maintain and revise distinct causal models of:
- its own actions and internal state;
- another agent's actions and likely goals;
- the shared environment;
- reciprocal effects that arise from interaction?

A possible narrow functional question is:

**Does reciprocal interaction help an artificial agent distinguish self-caused, other-caused, and jointly caused changes in a changing social environment, compared with matched solo-learning and one-way-observation conditions?**

This is only a candidate. Prior work on artificial theory of mind, multi-agent reinforcement learning, social influence, and causal attribution may already cover substantial parts of it. It is not a consciousness hypothesis and is not yet claimed as original.

## 7. The next test of originality

Before treating this as a research gap, the project needs a comparison matrix covering:
- artificial theory of mind and simulation-based self/other models;
- self-other modelling in multi-agent reinforcement learning;
- predictive-processing models of social agency;
- social learning and social influence in multi-agent systems;
- causal attribution of individual and joint actions;
- Project Theta's self-versus-other and temporal-self protocols.

For each paper or system, record its agent setup, environment, self/other representations, causal manipulations, measurements, controls, and limitations. Then identify whether any proposed THE SIMULATION experiment makes a prediction that these existing approaches do not.

If no such prediction survives, the correct outcome is to use existing methods as a learning and replication project, not to claim a new discovery.

## 8. Sources

- Project Theta public research site: https://www.projecttheta.org/
- Project Theta public repository: https://github.com/TEJ555/project-theta
- Project Theta literature review: https://github.com/TEJ555/project-theta/blob/main/docs/literature-review.md
- Project Theta experiment protocol: https://github.com/TEJ555/project-theta/blob/main/docs/experiment-protocol.md
- Project Theta V11 mechanism design: https://github.com/TEJ555/project-theta/blob/main/docs/v11-mechanism-cohort-design.md
- Project Theta methods correction: https://www.projecttheta.org/articles/methods-correction
- Project Theta V10 reported result: https://www.projecttheta.org/articles/v10-multi-body-reliability
- Winfield, A. F. T. (2018). "Experiments in Artificial Theory of Mind: From Safety to Story-Telling." *Frontiers in Robotics and AI*. https://doi.org/10.3389/frobt.2018.00075
- Raileanu, R. et al. (2018). "Modeling Others using Oneself in Multi-Agent Reinforcement Learning." *Proceedings of ICML*, PMLR 80:4257–4266. https://proceedings.mlr.press/v80/raileanu18a.html
- Hillier, D., Tan, C. & Jiang, J. (2024). "Social Learning through Interactions with Other Agents: A Survey." *Proceedings of IJCAI 2024*, 8067–8076. https://doi.org/10.24963/ijcai.2024/892
- Kahl, S. & Kopp, S. (2017). "Self-other distinction in the motor system during social interaction: A computational model based on predictive processing." https://escholarship.org/uc/item/60f6h32g

## Interim conclusion

Project Theta is a close existing laboratory for the functional self/body/feedback questions we had been considering. THE SIMULATION's multi-agent social-world scope may provide a different setting, but the literature already contains artificial theory of mind and multi-agent social learning. A defensible unique contribution has not yet been identified. The best next step is a systematic comparison of social self/other causal modelling, not a claim of originality or an immediate implementation.
