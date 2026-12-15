"""Checks that changes to the matched design and failure records are visible."""

import unittest
from dataclasses import replace
from unittest.mock import patch

from analysis import shield


class ShieldTests(unittest.TestCase):
    def test_recheck_is_required(self):
        rows = shield.load(shield.DATA)
        rows["long_pn5_recheck"].popitem()
        with patch.object(shield, "load", return_value=rows):
            with self.assertRaisesRegex(ValueError, "repeat eligibility"):
                shield.run()

    def test_failed_gate_cannot_be_erased(self):
        rows = shield.load(shield.DATA)
        level, key = "fric0.5", ("A_wb_stove", 5, 49)
        rows[level][key] = replace(rows[level][key], matches=True)
        with patch.object(shield, "load", return_value=rows):
            with self.assertRaisesRegex(ValueError, "reference mismatches"):
                shield.run()

    def test_silent_subset_is_distinct_from_total(self):
        result = shield.run()
        self.assertEqual(result["pb10_silent"], 6)
        self.assertEqual(result["pb10_left"] - result["pb10_silent"], 12)
