import unittest

from analysis.coverage import classify, paired, run


class CoverageTests(unittest.TestCase):
    def test_force_boundary_and_overlap(self):
        self.assertEqual(classify(["1", "0", "1", "2236.6", "0"]), {"L", "U2"})
        self.assertEqual(classify(["0", "0", "0", "2236.7", "0"]), {"U3"})

    def test_outcome_changes_are_paired_by_identity(self):
        self.assertEqual(paired({"a": True, "b": False}, {"b": True, "a": False}), (1, 0, 1, 0))
        with self.assertRaises(ValueError):
            paired({"a": True}, {"b": False})

    def test_full_study(self):
        results = run()
        self.assertEqual(results["residual"] + results["induced"], results["patched_after"])
        self.assertEqual(results["fresh_after"], 21)
