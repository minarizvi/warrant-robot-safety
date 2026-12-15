"""Tests for paired instruction outcomes, exclusions and live repeats."""

import unittest
from unittest.mock import patch

from analysis import policy


class PolicyTests(unittest.TestCase):
    def test_direction_of_paired_changes(self):
        data = policy.language()
        for model in ('smol', 'pi05'):
            self.assertEqual(data[model + '_original'] - data[model + '_lost']
                             + data[model + '_gained'], data[model + '_para'])

    def test_duplicate_cannot_replace_missing_scene(self):
        read = policy.table

        def duplicate(name, header):
            rows = list(read(name, header))
            rows[1] = rows[0]
            return rows

        with patch.object(policy, 'table', duplicate):
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                policy.language()

    def test_missing_live_repeat_is_not_imputed(self):
        read = policy.table

        def omit(name, header):
            rows = list(read(name, header))
            rows.remove(next(r for r in rows if r['mode'] == 'live'))
            return rows

        with patch.object(policy, 'table', omit):
            with self.assertRaisesRegex(ValueError, 'alarm repeats'):
                policy.alarm()

    def test_skipped_slides_do_not_count_as_recovery(self):
        read = policy.table

        def reverse_skipped(name, header):
            for r in read(name, header):
                if r['slide'] != 'applied':
                    r['outcome'] = str(1 - int(r['outcome']))
                yield r

        original = policy.recovery()
        with patch.object(policy, 'table', reverse_skipped):
            self.assertEqual(policy.recovery(), original)

    def test_plan_streak_resets_and_ties_count(self):
        self.assertIsNone(policy.predicted_stop('7 7 7 3 7 7 7', 7))
        self.assertEqual(policy.predicted_stop('7 7 7 3 7 7 17 7', 7), 35)

    def test_prediction_mismatch_is_retained(self):
        result = policy.paired_plans()
        self.assertEqual(result['replays'] - result['agreement'], 1)
        self.assertEqual(result['false_stops'], 2)
        self.assertEqual(result['lost_work'], 1)
