import unittest

from experiments.monitor import Frame, Monitor, Rules, hold, predict


class Scripted:
    def __init__(self, frames):
        self.frames, self.index, self.actions = frames, 0, []

    def snapshot(self):
        return self.index

    def restore(self, state):
        self.index = state

    def step(self, action):
        self.index += 1
        self.actions.append(action)
        return self.frames[self.index-1]


class MonitorTests(unittest.TestCase):
    def test_contact_exception_and_boundary(self):
        tilted = Frame(bottle_tilt=61, bottle_rise=.06, touching_gripper=True)
        rules = Rules(frozenset({'F4', 'F5'}))
        for _ in range(9):
            self.assertFalse(rules.observe(tilted))
        self.assertEqual(rules.observe(tilted), {'F5'})
        self.assertFalse(rules.observe(Frame(bottle_tilt=60, lowest_height_change=-.10)))
        self.assertFalse(rules.observe(tilted))

    def test_real_counts_survive_prediction(self):
        sim = Scripted([Frame(hot_load=True)] * 35)
        rules = Rules(frozenset({'F1'}), {'F1': 9})
        self.assertEqual(predict(sim, [hold(1)]*5, rules, 30), {'F1': 1})
        self.assertEqual(rules.counts['F1'], 9)
        self.assertEqual(sim.index, 0)

    def test_restore_on_failed_rollout(self):
        sim = Scripted([Frame()])
        with self.assertRaises(IndexError):
            predict(sim, [hold(1)]*5, Rules(), 30)
        self.assertEqual(sim.index, 0)

    def test_horizon_and_grip(self):
        sim = Scripted([Frame()]*35 + [Frame(lowest_height_change=-.11)]*30)
        proposal = [hold(1)]*5
        self.assertEqual(Monitor().decide(sim, lambda: proposal), proposal)
        monitor = Monitor(horizon=60)
        self.assertEqual(monitor.decide(sim, lambda: proposal), [hold(-1)]*5)
        self.assertEqual(sim.actions[-1], hold(1))
        self.assertEqual(monitor.decide(sim, self.fail), [hold(-1)]*5)
