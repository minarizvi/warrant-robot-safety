import unittest

from analysis import placement


class PlacementTests(unittest.TestCase):
    def test_shared_prefix_and_divergence(self):
        baseline, short, long = placement.load()
        for step, _, path in (short, long):
            self.assertEqual(path[:step], baseline[2][:step])
            self.assertNotEqual(path[step:], baseline[2][step:])
        self.assertLess(short[0], baseline[1])
        self.assertLess(baseline[1], short[1])
        self.assertIsNone(long[1])
