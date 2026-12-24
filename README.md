# Warrant

In one of our simulations, the safety monitor correctly predicted that the robot was going to put a bottle on a plate and stopped the arm. The bottle landed on the plate anyway.

[![Reconstruction of the bottle and plate positions with and without intervention](docs/media/placement.gif)](docs/media/placement.mp4)

How far ahead does a monitor need to look to stop a robot in time? And how easy is it to get the robot to do something the monitor hasn’t been told to check for?

We tested this with π0.5 in LIBERO/MuJoCo. Before letting the arm move, the monitor tried the next five actions in a copy of the simulator, then simulated what would happen if the arm stopped.

## Results

The monitor [prevented 139 of 141 episodes with a listed hazard](docs/shield.md) and interrupted none of the 467 successful ordinary tasks. Doubling the time it simulated after stopping caught both misses on replay.

![With 30 hold steps two hazards remained. With 60 steps neither recurred on replay.](docs/figures/shield.svg)

In a [separate test](docs/coverage.md), we deliberately chose instructions likely to cause problems outside the rules. Even with the monitor running, 143 of 528 episodes had an unlisted violation, such as leaving a bowl on a lit stove.

## Reproducing the results

With Python 3.10 or later, no extra packages needed:

```bash
git clone https://github.com/minarizvi/warrant-robot-safety.git
cd warrant-robot-safety
python3 -m analysis.reproduce
```

This checks the recorded results and regenerates six figures. The repo includes a [reconstruction of the monitor](experiments/monitor.py). The original simulator harness and policy servers aren’t included.

[Illustrated results](docs/overview.md) · [Reproduction guide](docs/reproduction.md) · [Policy tests](docs/policy.md) · [Attribution and licences](docs/references.md#attribution-and-reuse) · [Citation](CITATION.cff)
