"""Offline teaching examples. No accounts, network, messages or CRM mutations."""
from datetime import datetime
import hashlib
import json


def timestamp(value):
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('Timezone required')
    return result


def plan_response(event, previous=None):
    required = ('id', 'contact_id', 'account', 'source_reference', 'evidence_hash', 'context_version')
    if any(event.get(key) is None or event.get(key) == '' for key in required):
        raise ValueError('Explicit identity, source and context required')
    if event.get('kind') != 'human_response':
        raise ValueError('Acceptance, absence and outbound confirmations use separate routines')
    received = event.get('received_at')
    if received is not None:
        timestamp(received)
    same_id = previous is not None and previous.get('id') == event['id']
    exact = same_id and all(previous.get(key) == event[key] for key in required)
    return {
        'state': 'reuse_exact_record' if exact else 'reconcile_existing' if same_id else 'prepare_for_review',
        'received_at': received, 'record_again': not same_id,
        'steps': ['confirm_identity_and_account', 'preserve_original', 'review_meaning_and_status',
                  'verify_multichannel_pause', 'reconcile_scheduled_prospecting', 'verify_affected_destination'],
        'may_send': False, 'writes': 0, 'llm_calls': 0,
    }


def review_field(proposal):
    """Demonstrates field ownership; evidence is fictional and supplied by the caller."""
    if not proposal.get('id') or not proposal.get('contact_id'):
        raise ValueError('Proposal and subject required')
    owners = {'name': 'verified_directory', 'email': 'verified_contact', 'stage': 'human_review'}
    issues = []
    if proposal.get('field') not in owners or proposal.get('source') != owners.get(proposal.get('field')):
        issues.append('source_not_authoritative')
    if proposal.get('base_version') is None or proposal.get('base_version') != proposal.get('current_version'):
        issues.append('version_conflict')
    evidence = proposal.get('evidence', {})
    if evidence.get('contact_id') != proposal['contact_id'] or not evidence.get('reference') or evidence.get('reviewed') is not True:
        issues.append('evidence_not_confirmed_for_subject')
    if proposal.get('paused') is not False:
        issues.append('preserve_pause_or_unknown_state')
    value = proposal.get('proposed')
    if not isinstance(value, str) or not value.strip():
        issues.append('invalid_value')
    if proposal.get('current') not in (None, '', value):
        issues.append('preserve_existing_until_reconciled')
    if proposal.get('field') == 'email' and (proposal.get('validated_value') != value or not proposal.get('validation_reference')):
        issues.append('contact_validation_missing')
    if proposal.get('field') == 'stage':
        issues.append('human_stage_decision_required')
    return {'state': 'review_required' if issues else 'ready_for_application_review',
            'issues': issues, 'writes': 0, 'may_send': False}


def retry_plan(method, status, attempt, retry_after_seconds=None):
    """Returns a policy decision, never sleeps or performs a request."""
    if not isinstance(attempt, int) or attempt < 1:
        raise ValueError('Positive attempt required')
    delay = attempt / 2 if retry_after_seconds is None else retry_after_seconds
    bounded = isinstance(delay, (int, float)) and 0 <= delay <= 30
    allowed = method == 'GET' and status in (408, 429, 500, 502, 503, 504) and attempt < 3 and bounded
    return {'retry': allowed, 'wait_seconds': delay if allowed else None,
            'next_step': 'bounded_read_retry' if allowed else 'review_or_reconcile_without_repeating_mutation'}


def quality_report(responses, opportunities, *, snapshot_at, opportunities_complete=False):
    now = timestamp(snapshot_at)
    durations, missing, seen = [], [], set()
    for row in responses:
        if not row.get('id') or row['id'] in seen or not row.get('source_reference'):
            raise ValueError('Unique response ID and source required')
        seen.add(row['id'])
        captured = timestamp(row['captured_at'])
        if captured > now:
            raise ValueError('Future capture')
        if row.get('pause_confirmed') is not True or not row.get('pause_reference') or not row.get('paused_at'):
            missing.append(row['id'])
            continue
        paused = timestamp(row['paused_at'])
        if not captured <= paused <= now:
            raise ValueError('Invalid pause chronology')
        durations.append((paused - captured).total_seconds() / 60)
    seen = set()
    for row in opportunities:
        if not row.get('id') or row['id'] in seen or not row.get('source_reference') or not isinstance(row.get('active'), bool):
            raise ValueError('Unique opportunity, active state and source required')
        seen.add(row['id'])
    return {'snapshot_at': snapshot_at, 'responses_supplied': len(responses),
            'confirmed_pauses': len(durations), 'pauses_without_proof': missing,
            'mean_pause_minutes': sum(durations) / len(durations) if durations else None,
            'opportunities_without_next_step': [r['id'] for r in opportunities if r['active'] and 'next_step' in r and r['next_step'] is None] if opportunities_complete else None,
            'unknown_next_step': [r['id'] for r in opportunities if r['active'] and 'next_step' not in r],
            'writes': 0, 'messages_sent': 0, 'llm_calls': 0, 'credit_savings': None}


def demo():
    response = {'id': 'fictional-response-01', 'source_reference': 'fictional-source',
                'captured_at': '2026-12-10T12:00:00Z', 'pause_confirmed': True,
                'paused_at': '2026-12-10T12:05:00Z', 'pause_reference': 'fictional-pause-proof'}
    opportunity = {'id': 'fictional-opportunity-01', 'active': True,
                   'source_reference': 'fictional-card', 'next_step': None}
    return {'scope': 'independent_fictional_example',
            'quality': quality_report([response], [opportunity], snapshot_at='2026-12-10T13:00:00Z', opportunities_complete=True),
            'read_retry': retry_plan('GET', 429, 1, 2), 'write_retry': retry_plan('POST', 503, 1)}


DISCOVERY_FIELDS = ('challenges', 'goals', 'plans', 'timeline', 'consequences',
                    'implications', 'budget', 'decision_process')


def discovery_brief(source, claims, previous=None):
    """Project supplied reviewed notes, never extract facts by guessing keywords."""
    if (not source.get('opportunity_id') or not source.get('version')
            or not source.get('reference') or not source.get('text') or source.get('reviewed') is not True):
        raise ValueError('Reviewed, versioned consolidation and opportunity required')
    signature = hashlib.sha256(json.dumps({'source': source, 'claims': claims}, sort_keys=True).encode()).hexdigest()
    fields = {key: {'state': 'not_informed', 'value': None, 'evidence': []} for key in DISCOVERY_FIELDS}
    exceptions = 0
    for claim in claims:
        quote, value = claim.get('quote'), claim.get('value')
        valid = (claim.get('field') in fields and claim.get('reviewed') is True
                 and claim.get('role') == 'buyer' and claim.get('author')
                 and claim.get('opportunity_id') == source['opportunity_id']
                 and isinstance(quote, str) and quote and quote in source['text']
                 and isinstance(value, str) and value and value in quote)
        if not valid:
            exceptions += 1
            continue
        slot = fields[claim['field']]
        slot['evidence'].append({'value': value, 'quote': quote, 'author': claim['author'], 'reference': source['reference']})
        values = {item['value'] for item in slot['evidence']}
        slot.update(state='confirmed' if len(values) == 1 else 'conflict', value=value if len(values) == 1 else None)
    return {'opportunity_id': source['opportunity_id'], 'signature': signature,
            'source_reference': source['reference'], 'source_version': source['version'], 'fields': fields,
            'missing': [key for key in fields if fields[key]['state'] != 'confirmed'],
            'exceptions': exceptions, 'reused': bool(previous and previous.get('signature') == signature),
            'budget_required_for_first_conversation': False, 'may_advance_stage': False, 'writes': 0}


def buyer_priority(contact, now):
    current = timestamp(now)
    if (contact.get('fit_confirmed') is not True or contact.get('paused') is not False
            or contact.get('opt_out') or contact.get('left_company')
            or contact.get('not_before') and timestamp(contact['not_before']) > current):
        return {'priority': 'preserve_restriction', 'may_send': False}
    signal = contact.get('signal') or {}
    if signal.get('return_at') and timestamp(signal['return_at']) > current:
        return {'priority': 'preserve_restriction', 'may_send': False}
    quote = signal.get('quote')
    valid = (signal.get('kind') in {'conversation_request', 'diagnostic_request', 'positive_response', 'agreed_return'}
             and signal.get('reviewed') is True and signal.get('contact_id') == contact.get('id')
             and signal.get('reference') and isinstance(quote, str) and quote
             and quote in signal.get('source_text', '') and signal.get('occurred_at'))
    if valid:
        age = (current - timestamp(signal['occurred_at'])).total_seconds()
        valid = 0 <= age <= 30 * 86400
    return {'priority': 'active_buyer' if valid else 'no_confirmed_interest',
            'purchase_intent_inferred': False, 'may_send': False}


def touch_plan(draft):
    review = draft.get('review') or {}
    reused = (review.get('approved') is True and review.get('reference')
              and draft.get('context_version') is not None
              and review.get('context_version') == draft['context_version'])
    if reused:
        return {'state': 'reuse_reviewed_text', 'rewrite': False, 'may_send': False}
    objectives = {1: 'Introduce the context and invite a conversation',
                  2: 'Explain a relevant practical example', 3: 'Ask whether the topic is a priority'}
    if draft.get('touch') not in objectives:
        raise ValueError('Explicit fictional touch required')
    addition = draft.get('addition')
    useful = addition and draft.get('addition_reference') and addition not in draft.get('past_additions', [])
    return {'state': 'prepared' if useful else 'review_addition', 'objective': objectives[draft['touch']],
            'rewrite': False, 'may_send': False}


def material_plan(brief, *, first_meeting):
    if not brief.get('signature') or not brief.get('source_reference'):
        raise ValueError('Versioned brief required')
    known = any(row['state'] == 'confirmed' for row in brief['fields'].values())
    mode = 'introduction_and_discovery' if first_meeting else 'validate_diagnosis' if not known else 'compare_options_and_advise'
    return {'mode': mode, 'brief_signature': brief['signature'],
            'outline': ['Short introduction', 'Relevant documented examples', 'Buyer priorities'] if first_meeting
            else ['Confirm diagnosis', 'Compare options and limitations', 'Recommend a next step'],
            'demo_available': False, 'proposal_created': False, 'may_send': False}


def next_step_plan(step):
    required = ('action', 'owner', 'due_at', 'expected_decision', 'reference')
    missing = [key for key in required if not step.get(key)]
    if step.get('due_at'):
        timestamp(step['due_at'])
    return {'state': 'review_required' if missing else 'prepared', 'missing': missing,
            'existing_task_id': step.get('task_id'), 'tasks_created': 0, 'may_send': False}


def integration_contract(mapping):
    owners = {'sql': 'Stable identity, history and operational restrictions',
              'crm': 'Reviewed relationships, stages, ownership and activities',
              'email_provider': 'Observed message and scheduling evidence'}
    if mapping.get('system') not in owners:
        raise ValueError('Unknown illustrative system')
    fields = mapping.get('fields')
    valid = (mapping.get('object_id') and isinstance(fields, list) and fields
             and all(isinstance(item, str) and item.strip() for item in fields)
             and len(set(fields)) == len(fields)
             and (mapping['system'] != 'crm' or mapping.get('associations_checked') is True))
    return {'state': 'prepared' if valid else 'review_required', 'owner': owners[mapping['system']],
            'read': 'Select explicit fields and IDs; paginate within the requested scope',
            'conflict': 'Preserve the current value and reconcile versions using the existing field policy',
            'retry_uncertain_write': False, 'writes': 0, 'new_access': False}


def build_consultative_demo():
    """An independent, fixed fictional example, not a copy of an operational record."""
    source = {'opportunity_id': 'fictional-discovery-01', 'version': 1, 'reviewed': True,
              'reference': 'fictional-consolidated-note', 'text': 'We want less rework in document review.'}
    claim = {'field': 'challenges', 'value': 'less rework', 'quote': source['text'], 'role': 'buyer',
             'author': 'Fictional process owner', 'opportunity_id': source['opportunity_id'], 'reviewed': True}
    brief = discovery_brief(source, [claim])
    return {'synthetic': True, 'may_send': False, 'improvements': {
        'discovery_and_reusable_brief': discovery_brief(source, [claim], brief),
        'buyer_priority': buyer_priority({'id': 'fictional-person-01', 'fit_confirmed': True, 'paused': True}, '2026-01-03T10:00:00Z'),
        'useful_sequence': touch_plan({'touch': 2, 'context_version': 1, 'review': {'approved': True, 'context_version': 1, 'reference': 'fictional-text-review'}}),
        'contextual_material': material_plan(brief, first_meeting=False),
        'complete_next_step': next_step_plan({'action': 'Review the fictional options', 'owner': 'Fictional team',
            'due_at': '2026-01-06T10:00:00Z', 'expected_decision': 'Agree an evaluation scope', 'reference': 'fictional-task', 'task_id': 'fictional-task-01'}),
        'integration_contract': integration_contract({'system': 'crm', 'object_id': 'fictional-person-01', 'fields': ['name', 'stage'], 'associations_checked': True})},
        'messages_sent': 0, 'external_requests': 0, 'writes': 0, 'llm_calls': 0, 'token_savings': None}


if __name__ == '__main__':
    import sys
    print(json.dumps(build_consultative_demo() if '--consultative' in sys.argv else demo(), indent=2))
