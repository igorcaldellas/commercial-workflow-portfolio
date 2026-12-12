"""Deterministic review-reuse demonstration over the existing synthetic cohort."""
import copy
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pipeline import load_source, transform


def signature(row):
    fields = ['id', 'email', 'company_id', 'role', 'context_version', 'evidence_hash', 'rule_version']
    return hashlib.sha256(json.dumps({k: row.get(k) for k in fields}, sort_keys=True).encode()).hexdigest()


def triage(rows, baseline, now):
    if baseline.get('synthetic') is not True or baseline.get('complete') is not True:
        raise ValueError('A complete, explicitly synthetic baseline is required')
    if now.tzinfo is None:
        raise ValueError('Use a timezone-aware evaluation time')
    ids = Counter(r.get('id') for r in rows)
    results = []
    for row in rows:
        decision, reason = 'review', 'missing_current_fields_or_controls'
        required = ['id', 'email', 'company_id', 'role', 'context_version', 'evidence_hash', 'rule_version']
        controls = ['paused', 'responded', 'blocked']
        if ids[row.get('id')] > 1:
            reason = 'duplicate_identity'
        elif any(row.get(k) is True for k in controls):
            decision, reason = 'preserve_pause', 'current_pause_or_response'
        elif all(row.get(k) for k in required) and all(row.get(k) is False for k in controls):
            previous = baseline.get('reviews', {}).get(row['id'], {})
            try:
                reviewed = datetime.fromisoformat(previous['reviewed_at'])
                expires = datetime.fromisoformat(previous['valid_until'])
                valid = (previous.get('synthetic_approval') is True
                         and previous.get('signature') == signature(row)
                         and previous.get('summary') and previous.get('source')
                         and reviewed.tzinfo is not None and expires.tzinfo is not None
                         and reviewed <= now <= expires)
            except (KeyError, ValueError, TypeError):
                valid = False
            decision, reason = ('reuse_demo_review', 'same_evidence_context_and_rule') if valid else ('review', 'changed_expired_or_unreviewed')
        results.append({'id': row.get('id'), 'decision': decision, 'reason': reason, 'may_send': False})
    return results


def demo_fixture():
    tables, _, _ = transform(load_source())
    rows = [{'id': c['contact_id'], 'email': c['email'], 'company_id': c['company_id'],
             'role': 'Fictional operations lead', 'context_version': 1,
             'evidence_hash': 'synthetic-profile-' + c['contact_id'], 'rule_version': 'demo-review-v1',
             'paused': False, 'responded': False, 'blocked': False} for c in tables['Contacts']]
    # These are labeled fixtures, not claims of actual human approval.
    baseline = {'synthetic': True, 'complete': True, 'reviews': {
        r['id']: {'signature': signature(r), 'synthetic_approval': True,
                  'summary': 'Fictional qualification for learning only.', 'source': 'invented-profile-fixture',
                  'reviewed_at': '2026-11-29T12:00:00+00:00', 'valid_until': '2026-12-06T12:00:00+00:00'} for r in rows}}
    rows[0]['role'] = 'Fictional finance lead'  # changed context
    rows[1]['paused'] = True
    rows[2]['company_id'] = None
    rows.append(copy.deepcopy(rows[3]))
    return rows, baseline, datetime(2026, 11, 30, 12, tzinfo=timezone.utc)


def build_report():
    rows, baseline, now = demo_fixture()
    results = triage(rows, baseline, now)
    counts = Counter(x['decision'] for x in results)
    return {'synthetic': True, 'scenario': 'review-reuse-v1', 'as_of': now.isoformat(),
            'unique_contacts': len({r['id'] for r in rows}), 'input_rows': len(rows), 'counts': dict(counts),
            'exceptions': [r for r in results if r['decision'] != 'reuse_demo_review'],
            'llm_calls': 0, 'messages_sent': 0, 'external_requests': 0,
            'credit_savings': None, 'approvals_are_fixtures': True, 'may_send': False}


if __name__ == '__main__':
    print(json.dumps(build_report(), ensure_ascii=False, indent=2))
