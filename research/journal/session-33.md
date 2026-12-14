# Session 33 — Candidate proposal: reciprocal interaction and causal self–other modelling

**Record note:** This lesson is preserved in study order. Its original working date has not been independently verified; 14 December 2026 is the documented compilation date for this research batch.

**Status:** Preliminary design draft prepared by the assistant. It is not a claim of originality, has not been preregistered, implemented, or tested, and does not measure phenomenal consciousness.

## 1. Why this proposal changed

The Session 29 single-agent feedback-plus-regulation experiment overlaps strongly with Project Theta and established homeostatic and agency research. THE SIMULATION's intended multi-agent society offers a different experimental setting, but multi-agent theory of mind and social learning are also established fields.

The only responsible next step is to state a narrow functional question that could be compared directly with existing work.

## 2. Candidate research question

**Does reciprocal interaction help an artificial agent maintain and update causal models of self, other agents, and jointly produced outcomes when another agent's behaviour changes, compared with matched one-way observation and non-social controls?**

This question concerns functional causal modelling in a social environment. It does not ask whether an agent feels its perspective or has subjective experience.

## 3. Key definitions

- **Self-caused outcome:** a change produced by the focal agent's action, with no relevant contribution from another agent.
- **Other-caused outcome:** a change produced by another agent's action, with no relevant contribution from the focal agent.
- **Jointly caused outcome:** a change that depends on the combination or timing of actions from both agents.
- **External outcome:** a change produced by the environment independently of either agent's action.
- **Reciprocal interaction:** each agent's action can change the shared environment and thereby alter the other agent's next observations and choices.
- **Yoked observation:** the focal agent receives a matched record of another agent's actions and outcomes, but its own actions do not causally influence the partner's subsequent behaviour.
- **Policy change:** the partner's action-selection rule changes after an initial learning period.

These labels must be grounded in the simulator's causal structure, not disclosed as hints to the tested agent.

## 4. Candidate experimental conditions

A simple two-agent shared environment could contain a small number of actions, shared objects or locations, and hidden partner goals. Avoid complex language-model agents at the first stage; the causal task should be understandable with small, inspectable agents.

| Condition | Interaction structure | Purpose |
|---|---|---|
| A. Reciprocal | Both agents' actions causally affect the shared state and the other's next observations | Tests live reciprocal interaction |
| B. Yoked replay | Matched partner behaviour and observations are replayed, but the focal agent cannot causally influence the partner's next action | Controls for exposure and observation |
| C. One-way observation | The focal agent observes another agent whose actions do not depend on it | Tests social observation without reciprocity |
| D. Solo baseline | No social partner; environmental events are matched as closely as possible | Estimates performance without social information |

A separate baseline should implement a standard self-other modelling approach, rather than relying only on a weak no-model agent. Raileanu et al. (2018) is one relevant comparator.

## 5. Candidate hypothesis and alternatives

**H1 — reciprocal-updating hypothesis:** After a partner changes its policy, agents trained through reciprocal interaction will more accurately distinguish self-caused, other-caused, jointly caused, and external outcomes on new situations than agents in matched yoked or one-way conditions.

**H0 — no reciprocity-specific advantage:** Reciprocal interaction provides no reliable advantage over matched one-way observation or replay.

**Alternative explanation 1:** Any advantage comes from receiving more informative observations or more varied examples.

**Alternative explanation 2:** The agent learns a partner-specific action pattern rather than a transferable causal model.

**Alternative explanation 3:** A standard self-other modelling or multi-agent reinforcement-learning baseline explains the same performance.

## 6. Measurements

Primary outcome:
- **Causal source attribution:** accuracy and calibrated probability estimates for the four outcome classes. Use a proper scoring rule such as the multiclass Brier score as well as accuracy; accuracy alone does not reveal confidence calibration.

Secondary outcomes:
- Prediction of the partner's next action after a policy change.
- Prediction of the shared environment under counterfactual alternative actions.
- Transfer to a new partner with a different action policy.
- Adaptation speed after partner policy changes.
- Calibration: whether confidence falls when the evidence is ambiguous.
- Robustness when action effects are delayed or when both agents contribute to the same outcome.

All outcomes are functional and externally measurable. None is a direct measure of subjective experience.

## 7. Critical controls

- Match observation counts, visible information, trial count, action opportunities, and computational budgets across conditions.
- Use yoked trajectories with matched action and outcome distributions.
- Randomize partner policies and policy-change points.
- Keep the causal ground truth and condition labels hidden from the focal agent.
- Include held-out partners and held-out environment layouts.
- Include a standard self-other modelling baseline and a simple reactive baseline.
- Separate training and evaluation partners to prevent memorization.
- Repeat across independently initialized agents and random seeds.
- Predefine primary outcomes, exclusion rules, and statistical analysis.
- Report null results and all failed runs.

A particularly difficult design issue is that genuine reciprocal interaction can change the data distribution. Yoked controls must therefore be designed carefully: they should match what the focal agent sees without accidentally preserving the causal influence being tested.

## 8. What would weaken the hypothesis?

The reciprocal-updating hypothesis is weakened if:
- reciprocal agents do not outperform yoked or one-way conditions after information is matched;
- the advantage disappears with new partners or new environments;
- performance is explained by a simple action-frequency heuristic;
- the standard self-other modelling baseline performs equally well;
- the apparent benefit comes only from additional observations or compute;
- the result does not replicate across seeds and partner policies.

If these happen, the project should report them and abandon or revise the hypothesis rather than adding unplanned explanations.

## 9. Relationship to consciousness

Even a successful result would show only that reciprocal interaction improves a specified form of causal social modelling.

It would not show that an agent:
- experiences itself as a subject;
- feels the presence of another agent;
- has phenomenal selfhood;
- has subjective experience at all.

A functional distinction between self, other, and joint causation is not equivalent to a first-person experience.

## 10. Prior-art and novelty status

This design is a candidate for comparison, not a novelty claim. Important prior work already includes:
- Winfield (2018) on simulation-based internal models of self and other in robot interaction;
- Raileanu et al. (2018) on self-other modelling in multi-agent reinforcement learning;
- Kahl and Kopp (2017) on predictive-processing self-other distinction during social interaction;
- Jaques et al. (2019) on social influence as intrinsic motivation in multi-agent reinforcement learning;
- Hillier, Tan and Jiang (2024) on social learning through interactions with other agents;
- Project Theta's self-versus-other and temporal-self experiments.

The proposed contrast between reciprocal interaction and matched yoked observation may be useful, but it must be checked against these and further literature before claiming an original gap.

## 11. Go/no-go decision before implementation

Do not implement this proposal until:
1. the social-agent literature matrix is complete enough to identify the closest existing experiments;
2. the task's causal structure is precisely specified;
3. a fair yoked control can be constructed;
4. the standard self-other modelling baseline is selected;
5. the primary metric and statistical analysis are preregistered;
6. the researcher explicitly approves the experiment.

If the design cannot distinguish reciprocity from extra information, it should not proceed.

## Sources

- Winfield, A. F. T. (2018). "Experiments in Artificial Theory of Mind: From Safety to Story-Telling." *Frontiers in Robotics and AI*. https://doi.org/10.3389/frobt.2018.00075
- Raileanu, R. et al. (2018). "Modeling Others using Oneself in Multi-Agent Reinforcement Learning." *Proceedings of ICML*, PMLR 80:4257–4266. https://proceedings.mlr.press/v80/raileanu18a.html
- Kahl, S. & Kopp, S. (2017). "Self-other distinction in the motor system during social interaction: A computational model based on predictive processing." https://escholarship.org/uc/item/60f6h32g
- Jaques, N. et al. (2019). "Social Influence as Intrinsic Motivation for Multi-Agent Deep Reinforcement Learning." *Proceedings of ICML*, PMLR 97:3040–3049. https://proceedings.mlr.press/v97/jaques19a.html
- Hillier, D., Tan, C. & Jiang, J. (2024). "Social Learning through Interactions with Other Agents: A Survey." *Proceedings of IJCAI 2024*. https://doi.org/10.24963/ijcai.2024/892
- Project Theta. Public repository and methods: https://github.com/TEJ555/project-theta

## Interim conclusion

A concrete candidate proposal now exists for the social setting of THE SIMULATION. It is more aligned with the project's multi-agent world than the earlier single-agent body-regulation proposal, but its originality is unestablished. The next required step is a structured prior-art matrix and direct comparison with existing self-other modelling methods. The proposal remains a functional study only and must not be presented as a test or proof of consciousness.
