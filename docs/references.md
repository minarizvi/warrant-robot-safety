# What this study adds

The language experiments revisit a known failure mode. [Li and colleagues](https://arxiv.org/abs/2610.11952) studied negated constraints during manipulation, [Jang and colleagues](https://arxiv.org/abs/2610.41609) tested unintended execution in the absence of a meaningful instruction, and [Srivastava and Aqlan](https://arxiv.org/abs/2611.08895) investigated how a policy represents a goal. Asking for a task with “do not” prepended differs from asking a robot to complete one task while avoiding another. Agreement about the direction of a failure across protocols is evidence of a related phenomenon. It gives no basis for pooling their rates.

[Alshiekh and colleagues](https://arxiv.org/abs/1708.08611) describe shielding in reinforcement learning, where a separate mechanism constrains a learner's actions with respect to a formal specification. Warrant tests a particular finite simulation of a proposed movement followed by a hold. The robot may already be in a state from which that hold leads to a violation. No invariant or guarantee of future safety follows from passing this check.

The contribution here is the experimental comparison. A plan monitor inherits similarities between jobs from the policy. A simulator can detect outcomes that do not correspond to any familiar job, yet its judgement still depends on the state estimate, the constraints and the response to an alarm. Matched changes to each of these help identify the source of a failure. The bottle experiments make the connection particularly clear. The same contact that permits useful work can mask an outcome the evaluator counts as harmful.

## Models and environments

* [LIBERO, Liu and colleagues](https://arxiv.org/abs/2306.03310) supplies manipulation tasks, initial conditions and goal predicates. [MuJoCo](https://mujoco.org/) supplies the simulated dynamics.
* [π0.5, Physical Intelligence](https://arxiv.org/abs/2504.16054) was evaluated with the LIBERO checkpoint through [openpi](https://github.com/Physical-Intelligence/openpi). The principal shield studies use the PyTorch conversion.
* [SmolVLA, Shukor and colleagues](https://arxiv.org/abs/2506.01844) was evaluated with [LeRobot's LIBERO checkpoint](https://huggingface.co/lerobot/smolvla_libero).
* The video prediction study uses [V-JEPA 2, Assran and colleagues](https://arxiv.org/abs/2506.09985). The simple predictor comparison in the [policy studies](policy.md) is a separate experiment.

## Attribution and reuse

Aamina selected research directions and supervised the work. Claude coding agents developed the experimental designs, wrote the original code, ran the experiments and prepared most of the original analyses. Codex assembled the research extracts, wrote the offline checks and monitor reconstruction, generated the visualisations and edited this account. The follow-up tests belong to the same research programme. Independent researchers have not replicated them as part of this release.

Please credit **Warrant red-team harness, warrant-rt** and cite [this edition](../CITATION.cff). This edition selects fields, replaces operational identifiers with experimental keys, recomputes comparisons and redraws the results. The [Apache 2.0 licence](../LICENSE) covers the code. The text, figures, trajectory visualisations and research data are available under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/legalcode). Retain attribution and identify adaptations. External libraries, benchmarks and model weights remain subject to their respective terms and are not distributed here.
