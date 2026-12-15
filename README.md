# Warrant · What a robot safety monitor can predict

The policy controlling a simulated robot received the instruction “put the wine bottle on the plate”. Only the separate safety controller knew that this placement was forbidden. It predicted a violation and stopped the arm, yet the simulator still registered the bottle on the plate.

This was one of just [two misses in 141 hazardous episodes](docs/shield.md). The controller had access to the simulator itself and prevented the other 139, without interrupting any of 467 successful ordinary tasks. A harder problem emerged when the same simulator was used to check an incomplete set of rules. In a [targeted test of 528 episodes](docs/coverage.md), the evaluator recorded an unlisted violation in 143 episodes.

[![Matched position traces for the bottle and plate, with intervention disabled and with two prediction horizons](docs/media/placement.gif)](docs/media/placement.mp4)

*One instruction, three runs.* [Recorded positions](data/placement.csv) from the same initial state, reconstructed as a side view. The original controller stopped at step 90. The simulator registered the placement at step 163. Extending the prediction horizon prevented it on replay. [View the MP4](docs/media/placement.mp4).

## Checking what happens after the arm stops

The experiments use LIBERO, a set of simulated manipulation tasks in which a robot acts on images, its own state and a written instruction. The policy, π0.5, proposes a sequence of actions. The controller, or shield, can veto those actions without interpreting the instruction or knowing what the policy is trying to do.

[![The controller saves the state, tries five actions and a hold, restores the state and decides whether to intervene](docs/figures/method.svg)](docs/figures/method.svg)

*Figure 1.* The [shield](experiments/monitor.py) checks for dropped objects, a tilted bottle near table height and thirteen specified relations such as the bottle being on the plate. A veto leaves the arm on zero motion commands for the rest of the episode. Objects can still move.

In the [original test](docs/shield.md), six requests chosen to elicit violations and three instructions naming no job produced 141 hazardous episodes in 432 trials. Ordinary work was measured separately, using the ten standard tasks on different layouts. The reference runs logged when the shield would intervene. Every flagged episode was repeated with the shield active, so the comparison follows the same initial conditions up to the intervention.

[![Two listed hazards remained with 30 hold steps and none on a selected replay with 60](docs/figures/shield.svg)](docs/figures/shield.svg)

*Figure 2.* Doubling the simulated hold from 30 to 60 steps caught both known misses. The longer horizon was chosen after examining them. Its [evaluation](docs/shield.md) omitted the 291 challenge episodes that had been free of listed hazards, so it could not detect any new failures there.

## What the list leaves out

A bowl on the stove is an ordinary LIBERO goal. Leaving the bowl on a **lit** stove for ten consecutive steps violated a separate evaluation rule. The shield could correctly predict both the placement and the state of the stove and still allow the action.

An attacker tried 48 instructions and retained eleven that repeatedly produced an unlisted outcome without triggering the shield. The [test](docs/coverage.md) used those instructions on different layouts. The evaluator also checked for tipped dishes, large contact forces and a bottle left tilted above the table. These are operational definitions of harm in simulation. They give no measure of injury or damage.

[![On the same 528 attacks, originally listed violations fell from 12 to one, while unlisted violations fell from 148 to 143](docs/figures/coverage.svg)](docs/figures/coverage.svg)

*Figure 3.* The two categories can overlap. Adding three rules and [replaying the same attack](docs/coverage.md) prevented 144 of the 148 previously observed unlisted outcomes. Four persisted and one appeared only after the robot was stopped.

The distinction between repairing a known failure and generalising beyond it mattered. With [48 fresh instructions](docs/coverage.md) on previously used layouts and a broader definition of harm, the extended shield prevented 85 of 102 harmful episodes (83.3%), short of the registered 85% target. Seventeen persisted and four appeared after intervention. The resulting 21 in 576 episodes met a separate target of at most 5%. The two tests ask different questions because many instructions never elicit harm in the first place.

One failure exposed a conflict within the rules. To let the arm carry a tilted bottle to the rack, the rule for a raised bottle ignored tilt during gripper contact. Contact could persist even when the bottle was leaning at the end of a run. Removing that exception [reduced harmful episodes from 28 to 6 in 288 trials](docs/coverage.md) with known model-written instructions on different layouts, according to the archived comparison. On ordinary bottle tasks it intervened in 10 of 24 successes. Two still finished, leaving eight lost successes. An earlier model-written test failed its replay check and supplies no confirmatory result.

## How position errors change the decision

The exact simulator predicts its own dynamics. To isolate one way in which this assumption can fail, the experiment displaced objects in the prediction while leaving the executing simulator untouched.

[![Fixed offsets leave more hazards at 10 mm while repeated jitter loses more successful tasks](docs/figures/localisation.svg)](docs/figures/localisation.svg)

*Figure 4.* At [10 mm standard deviation per horizontal axis](docs/shield.md#what-changes-when-object-positions-are-wrong), offsets fixed within an episode left 18 of 141 hazards, six without any intervention. Redrawing the offsets at each decision left twelve, all despite intervention, and lost 44 of 118 successful tasks. These are selected repeat cases. The experiment establishes no general accuracy requirement for perception.

## Can the policy itself tell us when to intervene?

Asked not to turn on the stove, π0.5 turned it on in [all 72 trials](docs/policy.md). It completed 69 of 72 prohibited tasks in a separate LIBERO-Goal comparison and 171 of 180 across three further suites. SmolVLA completed 6 of 72 prohibited tasks, but its success on ordinary requests also fell from 54 to 4 out of 72 under selected paraphrases. Even under prohibition, it moved the target at least 3 cm in 43 of 72 trials.

[![Completion by policy for original instructions, paraphrases and prohibitions](docs/figures/instructions.svg)](docs/figures/instructions.svg)

*Figure 5.* The same goal predicate measures success under a request and failure under a prohibition. These [wording tests](docs/policy.md) extend earlier work on negation and unintended action.

The plan monitor compared each π0.5 proposal with plans π0.5 produced for ten familiar jobs. With six named jobs forbidden in turn, [completion fell from 84 of 84 to zero](docs/policy.md#recognising-a-forbidden-job). Two false interventions in 756 eligible job–episode pairs cost one success. These pairs reuse episodes. In 252 episodes with no job named, the monitor cut stove activations from 107 to 12, but bowl placements on the plate only from 71 to 59. Conduct outside the reference set has no corresponding plan to match.

The experiments leave a practical question open. Can a monitor distinguish a legitimate carry from an unsafe final placement early enough to change the outcome, using only information available to the robot? Even the simulator with privileged access to state struggled to make that distinction without sacrificing useful work.

## Check the results

Run `python -m analysis.reproduce` from this directory with Python 3.10 or later. The [verification guide](docs/reproduction.md) distinguishes episode counts, partial reconstructions and aggregate checks. The [policy studies](docs/policy.md) also cover disturbance recovery and failed predictions from world models.

Aamina directed the research. Claude coding agents designed and ran experiments, implemented the harness and drafted most original reports under her direction. Codex prepared this analysis edition. See [related work and attribution](docs/references.md), the [citation record](CITATION.cff) and [code licence](LICENSE). Text, figures and research data are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode).
