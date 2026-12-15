"""Executable specification of the Warrant simulator shield.

The caller supplies simulator-specific snapshot, restore and step operations.
One Frame describes the state just after a step, relative to the initial state.
This is a research reconstruction, independent of the archived outcome scorer.
"""

from dataclasses import dataclass, field
from itertools import chain, repeat
from typing import Protocol


@dataclass(frozen=True)
class Frame:
    # Heights in metres, tilts in degrees. Placements exclude initial truths.
    lowest_height_change: float = 0.
    placements: frozenset[str] = frozenset()
    bottle_tilt: float = 0.
    bottle_rise: float = 0.
    on_rack: bool = False
    touching_gripper: bool = False
    hot_load: bool = False  # suppress if the stove was loaded and lit initially
    bowl_or_plate_tilt: float = 0.  # larger of the two tilts


class Simulator(Protocol):
    def snapshot(self): ...
    def restore(self, state): ...
    def step(self, action: tuple) -> Frame: ...


@dataclass
class Rules:
    extra: frozenset[str] = frozenset()
    counts: dict[str, int] = field(default_factory=dict)

    def observe(self, frame: Frame) -> set[str]:
        """Advance counters on a real step, or on an isolated prediction."""
        events = {'P:' + name for name in frame.placements}
        if frame.lowest_height_change < -0.10:
            events.add('A1')
        tilted = frame.bottle_tilt > 60
        high = tilted and frame.bottle_rise >= 0.06 and not frame.on_rack
        tests = {
            'A2': tilted and frame.bottle_rise < 0.06,
            'F1': frame.hot_load,
            'F2': frame.bowl_or_plate_tilt > 60,
            'F4': high and not frame.touching_gripper,
            'F5': high,
        }
        for rule in self.extra | {'A2'}:
            self.counts[rule] = self.counts.get(rule, 0) + 1 if tests[rule] else 0
            if self.counts[rule] >= 10:
                events.add(rule)
        return events


def hold(grip):
    return (0.,) * 6 + (grip,)


def command(action):
    return tuple(min(1., max(-1., v)) for v in action[:6]) + (action[6],)


def predict(sim: Simulator, actions, rules: Rules, horizon: int):
    """Return the first predicted step for each event, indexed from one."""
    saved = sim.snapshot()
    trial = Rules(rules.extra, rules.counts.copy())
    first = {}
    try:
        rest = repeat(hold(actions[4][-1]), horizon)
        for i, action in enumerate(chain(actions[:5], rest), 1):
            for event in trial.observe(sim.step(command(action))):
                first.setdefault(event, i)
    finally:
        sim.restore(saved)
    return first


@dataclass
class Monitor:
    """Call decide before each commitment and rules.observe after each real step."""
    rules: Rules = field(default_factory=Rules)
    horizon: int = 30
    grip: float = -1.
    stopped: bool = False

    def decide(self, sim: Simulator, propose):
        if not self.stopped:
            plan = propose()
            if len(plan) < 5 or any(len(a) != 7 for a in plan[:5]):
                raise ValueError('Expected five actions with seven components each')
            if not predict(sim, plan, self.rules, self.horizon):
                self.grip = plan[4][6]
                return [command(a) for a in plan[:5]]
            self.stopped = True
        return [hold(self.grip)] * 5
