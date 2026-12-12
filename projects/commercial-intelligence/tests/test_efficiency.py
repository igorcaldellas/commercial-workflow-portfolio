import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from efficiency import demo_fixture, triage, build_report


class EfficiencyTests(unittest.TestCase):
    def test_shared_cohort_is_reconciled_without_model_calls(self):
        report = build_report()
        self.assertEqual(report['unique_contacts'], 120)
        self.assertEqual(report['input_rows'], 121)
        self.assertEqual(report['counts'], {'reuse_demo_review': 116, 'review': 4, 'preserve_pause': 1})
        self.assertEqual(sum(report['counts'].values()), report['input_rows'])
        self.assertEqual(report['llm_calls'], 0)
        self.assertEqual(report['messages_sent'], 0)
        self.assertEqual(report, build_report())

    def test_changed_evidence_expiry_or_rule_never_reuses_review(self):
        rows, baseline, now = demo_fixture()
        for field, value in [('evidence_hash', 'changed'), ('rule_version', 'new-rule')]:
            record = copy.deepcopy(rows[4]); record[field] = value
            self.assertEqual(triage([record], baseline, now)[0]['decision'], 'review')
        expired = copy.deepcopy(baseline)
        expired['reviews'][rows[4]['id']]['valid_until'] = '2026-01-01T00:00:00+00:00'
        self.assertEqual(triage([rows[4]], expired, now)[0]['decision'], 'review')

    def test_pause_beats_a_previously_valid_review_and_duplicates_are_visible(self):
        rows, baseline, now = demo_fixture()
        self.assertEqual(triage([rows[1]], baseline, now)[0]['decision'], 'preserve_pause')
        duplicate = triage([rows[4], copy.deepcopy(rows[4])], baseline, now)
        self.assertTrue(all(x['reason'] == 'duplicate_identity' for x in duplicate))

    def test_incomplete_baseline_or_control_cannot_release_work(self):
        rows, baseline, now = demo_fixture()
        with self.assertRaises(ValueError): triage(rows, {**baseline, 'complete': False}, now)
        record = dict(rows[4]); record.pop('paused')
        self.assertEqual(triage([record], baseline, now)[0]['decision'], 'review')


if __name__ == '__main__': unittest.main()
