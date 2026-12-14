# Session 30 — Prior-art audit: are the proposed experiment's components already established?

**Record note:** This lesson is preserved in study order. Its original working date has not been independently verified; 14 December 2026 is the documented compilation date for this research batch.

**Status:** Assistant-prepared literature audit. It is not a complete systematic review. It does not establish novelty. No experiment has been run.

## Why this audit was necessary

The draft experiment in Session 29 combines action-contingent feedback with internal-state regulation. Before treating that combination as a research contribution, we must check whether either component, or their combination, has already been studied.

## 1. Internal-state regulation in artificial agents is not new

Homeostatic reinforcement learning (HRL) has a substantial research history. Keramati and Gutkin (2011) formalized a relationship between reinforcement learning and physiological stability. A later computational model showed how internal-state deviations can shape reward and learned behavior.

Yoshida and colleagues (2024) demonstrated simulated embodied agents whose behavior changed with internal physiological variables, including foraging and thermoregulation. Their work also extended to visual inputs.

Yoshida, Sprekeler and Gutkin (2025) proposed Homeostatically Regulated Reinforcement Learning (HRRL), linking homeostatic control to predictive learning. A 2025 review describes how internal drives can guide adaptive behavior. A 2026 paper extended HRRL to continuous time and space and evaluated it in simulation.

**Consequence:** Giving a virtual agent internal variables, needs, set points, or regulatory drives is not itself a novel contribution, and it does not imply consciousness.

## 2. Action-contingent feedback and agency controls are also established

Research on sense of agency and animal self-representation already uses action–outcome contingency tasks, controllable versus uncontrollable conditions, and yoked controls. These methods help distinguish an agent's own action effects from events that merely happen alongside its actions.

A 2026 operational review of animal self-representation specifically warns that agency measures can be confounded by instrumental learning, reward preference, contingency sensitivity, and general action regulation. It recommends matched rewards, yoked or non-contingent controls, and transfer to new actions.

**Consequence:** The proposed yoked-feedback control is good experimental practice, not a novel method.

## 3. The combined design is not yet demonstrated to be novel

A factorial comparison of feedback and internal regulation could be useful, but the present search is not enough to establish that this exact interaction has never been tested. The relevant literature spans computational neuroscience, reinforcement learning, robotics, active inference, agency research, and machine consciousness.

The proposal must therefore be described as a candidate replication/extension design until a more systematic prior-art search is completed.

## 4. What could still be a defensible contribution?

A potentially useful contribution would be a careful, capacity-matched test of whether action contingency and internal regulation interact to improve *causal self-modelling* and adaptation, compared against:
- feedback-only agents;
- regulation-only agents;
- yoked-feedback controls;
- standard predictive or reinforcement-learning baselines.

But even this would be an incremental functional contribution unless it yields a clear, replicable result that existing models fail to explain.

A stronger paper would need to:
1. define a precise causal-self-model measure that cannot be reduced to simple action–reward association;
2. show that the effect transfers to novel actions or changed causal dynamics;
3. demonstrate that information, compute, memory, and training exposure are matched;
4. compare with existing HRL/HRRL and predictive-processing baselines;
5. preregister the interaction prediction and failure conditions;
6. replicate independently.

## 5. Important correction to the Session 29 proposal

The experiment is not ready to be called novel. The correct status is:

**A preliminary test design for an unresolved functional question, pending a systematic prior-art review.**

It must not be presented as:
- a new theory of consciousness;
- a new discovery about subjective experience;
- proof that regulation creates feelings;
- proof that an agent has a first-person perspective.

## 6. Sources located in this audit

- Keramati, M. & Gutkin, B. (2011). "A Reinforcement Learning Theory for Homeostatic Regulation." *Advances in Neural Information Processing Systems 24*. https://proceedings.neurips.cc/paper_files/paper/2011/hash/9778d5d219c5080b9a6a17bef029331c-Abstract.html
- Keramati, M. & Gutkin, B. (2014). "Homeostatic reinforcement learning for integrating reward collection and physiological stability." *eLife*. https://pmc.ncbi.nlm.nih.gov/articles/PMC4270100/
- Yoshida, N. et al. (2024). "Emergence of integrated behaviors through direct optimization for homeostasis." *Neural Networks*, 177, 106379. https://doi.org/10.1016/j.neunet.2024.106379
- Yoshida, N., Sprekeler, H. & Gutkin, B. (2025). "Linking homeostasis to reinforcement learning: internal state control of motivated behavior." *Current Opinion in Behavioral Sciences*, 66, 101611. https://doi.org/10.1016/j.cobeha.2025.101611
- Laurencon, H. et al. (2026). "Deep RL-Based Continuous-Time Continuous-Space Homeostatically Regulated Reinforcement Learning." *IEEE Transactions on Neural Networks and Learning Systems*. https://doi.org/10.1109/TNNLS.2026.3723854
- "The modal-modular model of animal self-representation: a comparative and operational framework" (2026). *Frontiers in Psychology*. https://doi.org/10.3389/fpsyg.2026.1885694

## Interim conclusion

The proposed components are established research topics. The project has not yet identified an original experimental contribution. The strongest next step is a systematic review focused on the intersection of homeostatic regulation, action-contingent agency, predictive self-models, and artificial-agent experiments. Novelty must remain unclaimed until that review is complete.
