import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from operational_quality import plan_response, review_field, retry_plan, quality_report, demo


class OperationalQualityTests(unittest.TestCase):
    def test_same_response_reuses_record_but_preserves_pause_checks_and_unknown_time(self):
        event = dict(id='fictional-event', contact_id='fictional-person', account='demo-account',
                     source_reference='fictional-source', evidence_hash='demo-hash', context_version=1, kind='human_response')
        result = plan_response(event, event)
        self.assertEqual(result['state'], 'reuse_exact_record')
        self.assertFalse(result['record_again'])
        self.assertIsNone(result['received_at'])
        self.assertIn('verify_multichannel_pause', result['steps'])
        self.assertFalse(result['may_send'])
        changed = copy.deepcopy(event); changed['contact_id'] = 'different-person'
        self.assertEqual(plan_response(changed, event)['state'], 'reconcile_existing')
        with self.assertRaises(ValueError): plan_response({**event, 'received_at': '12:00'})
        with self.assertRaises(ValueError): plan_response({**event, 'kind': 'acceptance'})

    def test_other_subject_unvalidated_email_conflict_and_pause_are_not_overwritten(self):
        proposal = dict(id='fictional-proposal', contact_id='fictional-person', field='email',
                        source='verified_contact', base_version=1, current_version=1, paused=False,
                        proposed='person@example.test', evidence={'contact_id':'fictional-person', 'reference':'fictional-proof', 'reviewed':True})
        self.assertIn('contact_validation_missing', review_field(proposal)['issues'])
        proposal.update(validated_value=proposal['proposed'], validation_reference='fictional-validation')
        self.assertEqual(review_field(proposal)['state'], 'ready_for_application_review')
        for patch, issue in [({'paused':True}, 'preserve_pause_or_unknown_state'),
                             ({'current_version':2}, 'version_conflict'),
                             ({'current':'other@example.test'}, 'preserve_existing_until_reconciled'),
                             ({'evidence':{'contact_id':'other-person'}}, 'evidence_not_confirmed_for_subject')]:
            self.assertIn(issue, review_field({**proposal, **patch})['issues'])

    def test_retry_is_bounded_and_never_repeats_mutations_or_permission_denial(self):
        self.assertEqual(retry_plan('GET', 429, 1, 2)['wait_seconds'], 2)
        for args in [('GET',429,3), ('POST',503,1), ('PATCH',429,1), ('GET',403,1), ('GET',429,1,120)]:
            self.assertFalse(retry_plan(*args)['retry'])

    def test_unknown_is_not_zero_and_pause_proof_is_required(self):
        response = dict(id='fictional-response', source_reference='fictional-source', captured_at='2026-12-10T12:00:00Z')
        result = quality_report([response], [], snapshot_at='2026-12-10T13:00:00Z')
        self.assertIsNone(result['mean_pause_minutes'])
        self.assertIsNone(result['opportunities_without_next_step'])
        self.assertEqual(result['pauses_without_proof'], [response['id']])
        self.assertEqual(demo()['quality']['mean_pause_minutes'], 5)
        self.assertIsNone(demo()['quality']['credit_savings'])
        with self.assertRaises(ValueError): quality_report([response,response], [], snapshot_at='2026-12-10T13:00:00Z')
        with self.assertRaises(ValueError): quality_report([{**response,'pause_confirmed':True,'pause_reference':'fictional-proof','paused_at':'2026-12-09T12:00:00Z'}], [], snapshot_at='2026-12-10T13:00:00Z')


if __name__ == '__main__': unittest.main()
