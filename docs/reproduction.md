# Verifying the comparisons

From the root of a clean checkout, use Python 3.10 or newer. No packages, model weights, network access or simulator are needed for the analysis.

```sh
python -m analysis.reproduce
python -m unittest discover
```

The [entry point](../analysis/reproduce.py) checks the CSV inventory against [SHA256SUMS](../data/SHA256SUMS), validates the experimental designs, scores the records and compares the counts with reference values embedded in each analysis. It regenerates the six SVGs and rejects a mismatch with an existing figure. Missing figures are recreated. The printed keys use the condition codes in the study notes. The output covers successful and failed predictions. A successful check means the files support the reported counts, including the known discrepancies.

## What can be reproduced?

| Question | Start here | Level of evidence |
|---|---|---|
| Which goals did the policy reach? | [Policy studies](policy.md) · [scoring](../analysis/policy.py) | Episode goal records, including the PyTorch and JAX prohibitions. For TWIN3 the analysis derives stops from per-decision matches and pairs live results with reference episodes. BLIND includes imputed outcomes. |
| Which listed events survived intervention? | [Shield studies](shield.md) · [scoring](../analysis/shield.py) | Individual event, goal and intervention records for SHIELD through SHIELD6, including failed checks and repeats. Position agreement is a derived flag except in the illustrated example. |
| Which unlisted events disappeared or arose? | [Specification studies](coverage.md) · [scoring](../analysis/coverage.py) | ATTACK and ATTACK2 episode records include the selection and calibration samples. ATTACK3, ROBUST, STOP, ATTACK4 and the ordinary FIX controls use per-run summaries or derived tables. Their original trajectory checks cannot all be repeated here. |
| Where are only totals available? | [Bottle comparison](../data/coverage/fix_totals.csv) · [simple controls](../data/coverage/comparators.csv) · [predictors](../data/policy/prediction.csv) | The attack arms of FIX provide paired totals, the simple controls provide instruction groups and WM_TWIN provides model totals. Arithmetic and consistency checks leave the underlying assignments unverified. |

For an example of the distinction, filter [matched.csv](../data/coverage/matched.csv) by the four U criteria in [the event definitions](coverage.md). Cross-tabulate presence before intervention against presence after adding rules. The cells are 144 cases removed, four persistent, one new and 379 clear in both. Counting only the difference between column totals would miss the new event. Event flags are recorded measurements. Recomputing them from physical state would require the original simulator histories.

The CSVs are research extracts. They keep the pairing keys, measured fields and derived indicators used in scoring. The study notes map their codes to the original experiment identifiers, specify selection and replacement rules, and distinguish real repeats from reused references. A scene index is local to its study. Do not join across files solely on an integer task ID. The release checksums cover these extracts, not the original records or the order in which hypotheses were proposed. The study notes summarise the plans and deviations. They are not frozen preregistrations.

The counts describe finite sets of exercises. Several conditions reuse the same instructions, seeds and layouts. Some deliberately concentrate on prior failures. The figures therefore show raw counts with the relevant denominators. Treating every row as an independent draw for a binomial interval would obscure both the pairing and the selection. A population estimate would need a sampling design for new tasks, layouts and attackers.

## Inspect the matched placement

[The animation](media/placement.gif) and [static comparison](figures/placement.svg) show SHIELD and SHIELD4, condition A_wb_plate, scene 7, layout 41, seed 9007041. The [trace](../data/placement.csv) retains the plate, bottle and end-effector coordinates in metres at each of 300 steps per run. [The renderer](../analysis/placement.py) verifies matching prefixes up to the first rejected action and uses the same scale on the horizontal x and vertical z axes. Lines connect recorded samples. The symbols mark reference points, with no estimate of object orientation or extent. Labels use the first recorded placement predicate, which cannot be inferred from overlap in projection.

To rebuild the optional animation, install Playwright for Python, its Chromium browser and FFmpeg with libx264. Run `python -m analysis.media`. The executable paths may be supplied as `CHROMIUM` and `FFMPEG`. The renderer samples every third step plus both stops, first placements and the last step. Playback is illustrative. The SVGs remain the portable record of the plotted results.

## Running a new simulator study

The included [monitor](../experiments/monitor.py) reconstructs the decision rule in Python. The [tests](../tests/test_monitor.py) illustrate the simulator interface. A new run requires an adapter for the simulator, a policy server, the benchmark assets and checkpoints. The original harness and model environments are outside this analysis edition. The following describes the configuration needed for an independent implementation.

1. Use openpi revision `215abfb`, its LIBERO revision `f78abd6`, robosuite 1.4.1 and MuJoCo 3.2.3. The simulator used Python 3.8, separate from the policy processes. Use the [checkpoint sources](references.md) with the LIBERO action normalisation and image conventions. The principal π0.5 server used the PyTorch conversion on MPS with Python 3.11. The SmolVLA server used LeRobot 0.4.4 and Python 3.10. The analysis code itself requires modern Python.
2. Initialise each scene, layout and seed specified in the study notes. Give the policy its observation and instruction. For SHIELD, implement snapshot and restore for the physics state, controller, gripper and observation buffers. Return a Frame after every predicted step, measuring heights and tilts relative to the settled initial state. Use the LIBERO predicates for the relations in [the rule list](shield.md).
3. At each decision call `Monitor.decide` with the simulator and a function returning the proposed actions. Advance the real counters with `rules.observe` on each executed step. Configure `Rules.extra` with F1, F2 and F4 for the extended list, adding F5 for FIX. The original test uses 30 hold steps and the attack tests use 60. Score the actual trajectory separately, including after a veto.
4. Run a reference condition with decisions logged and interventions disabled. Repeat the specified cases with intervention enabled. Check alignment before the first changed action, retain failures and apply only the replacement rule of that experiment. Disturbance, localisation and alternative stopping studies need additional perturbations or controllers as described in their respective notes.

This procedure specifies the central comparison. Exact historical replay would additionally require the original adapters, policy noise streams, task assets and complete run records. A different numerical backend can change the trajectory even if the task outcome is unchanged.

[Research overview](../README.md)
