import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from session_workflow import prepare_session, save_session, record_effort, build_session_demo

NOW = '2026-12-13T12:10:00Z'


class SessionTests(unittest.TestCase):
    def source(self):
        return json.loads((Path(__file__).parents[1] / 'examples/session-events.json').read_text(encoding='utf-8'))

    def test_acceptance_is_not_response_and_urgent_pauses_survive_pagination(self):
        result = prepare_session(self.source(), now=NOW, limit=1)
        packet = result['packet']
        self.assertEqual(len(packet['deterministic']), 1)
        self.assertEqual(packet['deterministic'][0]['route'], 'connection_accepted')
        self.assertEqual(len(packet['urgent_pauses']), 2)
        self.assertEqual(len(packet['omitted']), 1)
        self.assertIsNone(packet['groups'][0]['items'][0]['received_at'])
        self.assertFalse(packet['may_send'])
        self.assertEqual(result['external_requests'], 0)

    def test_same_origin_deduplicates_but_conflicts_and_accounts_are_separate(self):
        source = self.source(); source['events'].append(copy.deepcopy(source['events'][0]))
        self.assertEqual(prepare_session(source, now=NOW)['summary']['exact_duplicates'], 1)
        source['events'][-1]['contact_id'] = 'another-fictional-person'
        source['events'][-1]['context']['id'] = 'another-fictional-person'
        with self.assertRaisesRegex(ValueError, 'Conflicting origin'):
            prepare_session(source, now=NOW)
        source = self.source(); other = copy.deepcopy(source['events'][0]); other['account'] = 'demo-account-c'
        source['events'].append(other)
        self.assertEqual(prepare_session(source, now=NOW)['summary']['unique_events'], 4)

    def test_review_reuse_requires_exact_context_and_does_not_clear_pause(self):
        source = self.source(); first = prepare_session(source, now=NOW)
        event = source['events'][1]
        event['previous_review'] = {'signature':first['details'][1]['signature'], 'reviewed_fixture':True,
                                    'reference':'fictional-review', 'reviewed_at':'2026-12-13T11:00:00Z',
                                    'valid_until':'2026-12-14T12:00:00Z'}
        packet = prepare_session(source, now=NOW)['packet']
        self.assertEqual(len(packet['reused_reviews']), 1)
        self.assertEqual(len(packet['urgent_pauses']), 2)
        event['context']['status'] = 'fictional-opt-out'
        self.assertEqual(prepare_session(source, now=NOW)['summary']['reused_reviews'], 0)

    def test_context_is_projected_and_truncated_source_requires_original(self):
        source = self.source(); source['events'][1]['context']['history'] = 'DO_NOT_LOAD'
        source['events'][1]['original_text'] = 'Fictional text. ' * 25
        result = prepare_session(source, now=NOW, excerpt_chars=40)
        self.assertNotIn('DO_NOT_LOAD', json.dumps(result))
        self.assertTrue(result['packet']['groups'][0]['items'][0]['requires_full_original'])
        self.assertEqual(len(result['details'][1]['original_text']), 400)

    def test_unknown_identity_is_reviewed_and_time_is_not_invented(self):
        source = self.source(); source['events'][0].update(identity_confirmed=False, contact_id=None, context={})
        self.assertEqual(prepare_session(source, now=NOW)['packet']['groups'][0]['reason'], 'identity_review')
        source['events'][0]['received_at'] = '12:00'
        with self.assertRaises(ValueError): prepare_session(source, now=NOW)
        with self.assertRaises(ValueError): prepare_session(self.source(), now='2026-12-14T12:00:00Z')

    def test_saved_packet_reuses_exact_source_and_rejects_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.source()
            first = save_session(source, directory, now=NOW)
            second = save_session(source, directory, now=NOW)
            self.assertFalse(first['reused']); self.assertTrue(second['reused'])
            self.assertTrue(second['requires_current_checks'])
            source['events'][0]['context']['version'] = 2
            self.assertNotEqual(save_session(source, directory, now=NOW)['packet_file'], first['packet_file'])
            Path(second['packet_file']).write_text('{}', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'integrity'):
                save_session(self.source(), directory, now=NOW)

    def test_effort_preserves_unknown_usage_and_conflicting_execution(self):
        row = {'data_scope':'fictional','execution_id':'fictional-run','session_id':'fictional-session',
               'scope_reference':'fictional-evidence','started_at':'2026-12-13T12:00:00Z','finished_at':NOW,
               'observed_counts':{'tool_calls':3,'reads':1},'counts_complete':False}
        with tempfile.TemporaryDirectory() as directory:
            first = record_effort(row, directory)
            self.assertEqual(record_effort(row, directory), first)
            self.assertIsNone(first['credits']); self.assertIsNone(first['tokens_input'])
            self.assertIsNone(first['credit_savings'])
            with self.assertRaisesRegex(ValueError, 'Conflicting execution'):
                record_effort({**row,'observed_counts':{'tool_calls':4}}, directory)
        with tempfile.TemporaryDirectory() as directory:
            usage = {'source':'fictional-provider','reference':'fictional-receipt','tokens_input':120}
            observed = record_effort({**row,'provider_usage':usage}, directory)
            self.assertEqual(observed['tokens_input'], 120)
            self.assertEqual(observed['provider_reference']['reference'], 'fictional-receipt')

    def test_http_summary_is_fictional_and_contains_no_full_details(self):
        result = build_session_demo()
        self.assertTrue(result['synthetic']); self.assertNotIn('details', result)
        self.assertEqual(result['messages_sent'], 0); self.assertEqual(result['llm_calls'], 0)


if __name__ == '__main__': unittest.main()
