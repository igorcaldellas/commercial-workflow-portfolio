"""Offline teaching examples. No accounts, network, messages or CRM mutations."""
from datetime import datetime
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


if __name__ == '__main__':
    print(json.dumps(demo(), indent=2))
