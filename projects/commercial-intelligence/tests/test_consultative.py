import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from operational_quality import (discovery_brief, buyer_priority, touch_plan,
                                 material_plan, next_step_plan, integration_contract,
                                 build_consultative_demo)


class ConsultativeTests(unittest.TestCase):
    def setUp(self):
        self.source = {'opportunity_id': 'fictional-opportunity', 'version': 1,
                       'reference': 'fictional-consolidated-note', 'reviewed': True,
                       'text': 'We want less rework. We need a shorter review cycle.'}
        self.claim = {'field': 'challenges', 'value': 'less rework', 'quote': 'We want less rework.',
                      'author': 'Fictional buyer', 'role': 'buyer', 'reviewed': True,
                      'opportunity_id': 'fictional-opportunity'}

    def test_brief_preserves_unknowns_and_reuses_valid_revision(self):
        first = discovery_brief(self.source, [self.claim])
        self.assertEqual(first['fields']['budget']['state'], 'not_informed')
        self.assertIsNone(first['fields']['budget']['value'])
        self.assertTrue(discovery_brief(self.source, [self.claim], first)['reused'])
        self.assertFalse(first['may_advance_stage'])

    def test_other_buyer_seller_and_invented_value_are_not_facts(self):
        for patch in [{'role': 'seller'}, {'opportunity_id': 'other'}, {'value': 'double revenue'}, {'reviewed': False}]:
            result = discovery_brief(self.source, [{**self.claim, **patch}])
            self.assertEqual(result['fields']['challenges']['state'], 'not_informed')
            self.assertEqual(result['exceptions'], 1)

    def test_conflict_and_source_change_require_review(self):
        result = discovery_brief(self.source, [self.claim, {**self.claim, 'value': 'rework'}])
        self.assertEqual(result['fields']['challenges']['state'], 'conflict')
        with self.assertRaises(ValueError):
            discovery_brief({**self.source, 'reviewed': False}, [self.claim])

    def test_interest_never_overrides_pause_fit_or_future_return(self):
        contact = {'id': 'fictional-person', 'fit_confirmed': True, 'paused': False,
                   'signal': {'kind': 'conversation_request', 'contact_id': 'fictional-person',
                              'reviewed': True, 'quote': 'Can we talk?', 'source_text': 'Can we talk?',
                              'reference': 'fictional-note', 'occurred_at': '2026-01-02T10:00:00Z'}}
        now = '2026-01-03T10:00:00Z'
        self.assertEqual(buyer_priority(contact, now)['priority'], 'active_buyer')
        for patch in [{'paused': True}, {'fit_confirmed': False}, {'not_before': '2026-02-01T10:00:00Z'}]:
            self.assertEqual(buyer_priority({**contact, **patch}, now)['priority'], 'preserve_restriction')
        self.assertEqual(buyer_priority({**contact, 'signal': {**contact['signal'], 'kind': 'opened'}}, now)['priority'], 'no_confirmed_interest')

    def test_old_requests_are_not_current_intent(self):
        self.assertEqual(buyer_priority({'id': 'fictional-person', 'fit_confirmed': True,
                                         'paused': False}, '2026-01-03T10:00:00Z')['priority'], 'no_confirmed_interest')

    def test_touch_preserves_approved_text_and_rejects_repetition(self):
        draft = {'touch': 2, 'context_version': 1, 'review': {'context_version': 1, 'approved': True, 'reference': 'fictional-review'}}
        self.assertEqual(touch_plan(draft)['state'], 'reuse_reviewed_text')
        changed = {**draft, 'context_version': 2, 'addition': 'Example', 'addition_reference': 'fictional-case', 'past_additions': ['Example']}
        self.assertEqual(touch_plan(changed)['state'], 'review_addition')

    def test_material_uses_brief_and_initial_meeting_stays_introductory(self):
        brief = discovery_brief(self.source, [self.claim])
        self.assertEqual(material_plan(brief, first_meeting=True)['mode'], 'introduction_and_discovery')
        self.assertEqual(material_plan(brief, first_meeting=False)['brief_signature'], brief['signature'])
        self.assertFalse(material_plan(brief, first_meeting=False)['demo_available'])

    def test_next_step_requires_expected_decision_and_does_not_create_task(self):
        step = {'action': 'Review fictional requirements', 'owner': 'Fictional team', 'due_at': '2026-01-06T10:00:00Z', 'reference': 'fictional-task'}
        self.assertIn('expected_decision', next_step_plan(step)['missing'])
        self.assertEqual(next_step_plan({**step, 'expected_decision': 'Agree evaluation scope'})['state'], 'prepared')
        self.assertEqual(next_step_plan(step)['tasks_created'], 0)

    def test_integration_uses_explicit_fields_and_never_mutates(self):
        result = integration_contract({'system': 'crm', 'object_id': 'fictional-person', 'fields': ['name', 'name'], 'associations_checked': True})
        self.assertEqual(result['state'], 'review_required')
        self.assertEqual(result['writes'], 0)
        self.assertFalse(integration_contract({'system': 'crm', 'object_id': 'fictional-person', 'fields': ['name'], 'associations_checked': True})['retry_uncertain_write'])

    def test_integrated_demo_is_deterministic_fictional_and_side_effect_free(self):
        a, b = build_consultative_demo(), build_consultative_demo()
        self.assertEqual(a, b)
        self.assertEqual(len(a['improvements']), 6)
        for key in ['messages_sent', 'external_requests', 'writes', 'llm_calls']:
            self.assertEqual(a[key], 0)
        self.assertTrue(a['synthetic'])
        self.assertIsNone(a['token_savings'])


if __name__ == '__main__':
    unittest.main()
