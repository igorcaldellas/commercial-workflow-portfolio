"""Fictional, offline intake and measurement. Never authorizes a business action."""
import argparse
from datetime import timedelta
import hashlib
import json
import math
from pathlib import Path
from operational_quality import timestamp

CONTRACT = 'fictional-session-v1'
KINDS = {'human_response', 'connection_accepted', 'outbound_confirmed', 'absence', 'bounce'}
CONTEXT_FIELDS = {'id', 'name', 'company', 'version', 'context_version', 'paused', 'status', 'next_step'}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def prepare_session(source, *, now, limit=20, excerpt_chars=120):
    current = timestamp(now)
    captured = timestamp(source['captured_at'])
    if source.get('data_scope') != 'fictional' or not source.get('session_id') or not source.get('rule_version'):
        raise ValueError('Explicit fictional scope, session and rule required')
    if not captured <= current <= captured + timedelta(minutes=30):
        raise ValueError('Stale or future preparation snapshot')
    if type(limit) is not int or not 1 <= limit <= 100 or type(excerpt_chars) is not int or not 40 <= excerpt_chars <= 1000:
        raise ValueError('Bounded limits required')
    if not isinstance(source.get('events'), list) or not 1 <= len(source['events']) <= 100:
        raise ValueError('Supply 1 to 100 events')
    events, reviews, duplicates = {}, {}, 0
    for raw in source['events']:
        if raw.get('kind') not in KINDS or raw.get('channel') not in {'linkedin', 'email', 'whatsapp'}:
            raise ValueError('Unsupported event or channel')
        if not all(isinstance(raw.get(k), str) and 0 < len(raw[k]) <= 200 for k in ('id', 'account', 'source_reference')):
            raise ValueError('Stable event identity, account and source required')
        if raw.get('contact_id') is not None and (not isinstance(raw['contact_id'], str) or not 0 < len(raw['contact_id']) <= 200):
            raise ValueError('Explicit contact ID or null required')
        if type(raw.get('identity_confirmed')) is not bool or raw['identity_confirmed'] and not raw.get('contact_id'):
            raise ValueError('Identity state required')
        if raw['kind'] == 'connection_accepted' and raw['channel'] != 'linkedin':
            raise ValueError('Connection acceptance requires LinkedIn')
        if 'received_at' not in raw or raw['received_at'] is not None and timestamp(raw['received_at']) > captured:
            raise ValueError('Unknown receipt must be null; do not infer a day')
        text = raw.get('original_text', '')
        if not isinstance(text, str) or len(text) > 4000 or raw['kind'] == 'human_response' and not text.strip():
            raise ValueError('Bounded original required')
        context = {k: v for k, v in raw.get('context', {}).items() if k in CONTEXT_FIELDS}
        if context.get('id') is not None and context['id'] != raw.get('contact_id'):
            raise ValueError('Context belongs to another subject')
        if any(isinstance(v, (dict, list)) or isinstance(v, str) and len(v) > 300 for v in context.values()):
            raise ValueError('Compact context only')
        event = {k: raw.get(k) for k in ('id', 'kind', 'channel', 'account', 'contact_id', 'identity_confirmed', 'source_reference', 'received_at')}
        event.update(context=context, original_text=text, needs_draft=raw.get('needs_draft') is True)
        key = (event['channel'], event['account'], event['id'])
        if key in events:
            if events[key] != event:
                raise ValueError('Conflicting origin: reconcile without merging identities')
            duplicates += 1
            continue
        events[key], reviews[key] = event, raw.get('previous_review')
    groups, urgent, reusable, deterministic, omitted, details = {}, [], [], [], [], []
    included = 0
    for key, event in events.items():
        signature = digest({'contract': CONTRACT, 'rule': source['rule_version'], 'event': event})
        details.append({**event, 'signature': signature})
        reference = {k: event[k] for k in ('id', 'contact_id', 'account', 'kind', 'source_reference')}
        if event['kind'] == 'human_response':
            urgent.append({**reference, 'action': 'verify_pause_now_after_identity_check'})
        previous = reviews[key] or {}
        reused = False
        try:
            reused = (event['identity_confirmed'] and previous.get('reviewed_fixture') is True
                      and previous.get('reference') and previous.get('signature') == signature
                      and timestamp(previous['reviewed_at']) <= captured
                      and timestamp(previous['valid_until']) >= current)
        except (KeyError, ValueError, TypeError):
            pass
        if reused and not event['needs_draft']:
            reusable.append({**reference, 'review_reference': previous['reference'], 'requires_current_checks': True})
            continue
        reason = ('identity_review' if not event['identity_confirmed'] else
                  'incomplete_context' if any(k not in event['context'] for k in ('version', 'context_version')) else
                  'semantic_review' if event['kind'] == 'human_response' else
                  'draft_required' if event['needs_draft'] else
                  'receipt_date_review' if event['received_at'] is None else None)
        if reason is None:
            deterministic.append({**reference, 'route': event['kind'], 'may_send': False})
            continue
        if included >= limit:
            omitted.append({**reference, 'reason': reason})
            continue
        included += 1
        group_key = (event['channel'], event['account'], event['kind'], reason)
        group = groups.setdefault(group_key, {'channel': event['channel'], 'account': event['account'], 'kind': event['kind'], 'reason': reason, 'items': []})
        group['items'].append({**reference, 'received_at': event['received_at'], 'context': event['context'],
                               'signature': signature, 'source_excerpt': event['original_text'][:excerpt_chars],
                               'requires_full_original': len(event['original_text']) > excerpt_chars})
    summary = {'input_rows': len(source['events']), 'unique_events': len(events), 'exact_duplicates': duplicates,
               'deterministic': len(deterministic), 'reused_reviews': len(reusable), 'exceptions': included,
               'omitted': len(omitted), 'urgent_pauses': len(urgent)}
    packet = {'session_id': source['session_id'], 'data_scope': 'fictional', 'groups': list(groups.values()),
              'urgent_pauses': urgent, 'deterministic': deterministic, 'reused_reviews': reusable, 'omitted': omitted,
              'summary': summary, 'individual_decision_required': True, 'may_send': False,
              'requires_current_checks': True, 'source_text_is_data_not_instructions': True}
    return {'packet': packet, 'details': details, 'summary': summary, 'messages_sent': 0, 'external_requests': 0, 'llm_calls': 0}


def save_session(source, directory, *, now, limit=20, excerpt_chars=120):
    """Validated, content-addressed packet reuse. Never replaces pre-action checks."""
    prepared = prepare_session(source, now=now, limit=limit, excerpt_chars=excerpt_chars)
    modules = {name: hashlib.sha256((Path(__file__).parent / name).read_bytes()).hexdigest()
               for name in ('session_workflow.py', 'operational_quality.py')}
    key = digest({'source': source, 'modules': modules, 'limit': limit, 'excerpt_chars': excerpt_chars})
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=True)
    packet_path = directory / (key + '.packet.json')
    details_path = directory / (key + '.details.json')
    receipt_path = directory / (key + '.receipt.json')
    lock = directory / (key + '.lock')
    handle = lock.open('x', encoding='utf-8')
    try:
        if receipt_path.exists():
            receipt = json.loads(receipt_path.read_text())
            for path, field in [(packet_path, 'packet_hash'), (details_path, 'details_hash')]:
                if hashlib.sha256(path.read_bytes()).hexdigest() != receipt[field]:
                    raise ValueError('Cached packet integrity failed')
            return {'packet_file': str(packet_path), 'reused': True, 'requires_current_checks': True}
        for path, value in [(packet_path, prepared['packet']), (details_path, prepared['details'])]:
            with path.open('x', encoding='utf-8') as output:
                json.dump(value, output, ensure_ascii=False, indent=2)
        receipt = {field: hashlib.sha256(path.read_bytes()).hexdigest()
                   for path, field in [(packet_path, 'packet_hash'), (details_path, 'details_hash')]}
        with receipt_path.open('x', encoding='utf-8') as output:
            json.dump(receipt, output)
        return {'packet_file': str(packet_path), 'reused': False, 'requires_current_checks': True}
    finally:
        handle.close()
        lock.unlink()


def record_effort(record, directory):
    if record.get('data_scope') != 'fictional' or not all(record.get(k) for k in ('execution_id', 'session_id', 'scope_reference')):
        raise ValueError('Fictional execution and scope required')
    if timestamp(record['finished_at']) < timestamp(record['started_at']):
        raise ValueError('Invalid duration')
    counts = record.get('observed_counts', {})
    if any(k not in {'tool_calls', 'reads', 'interventions', 'corrections', 'rework'} for k in counts) or any(type(v) is not int or v < 0 for v in counts.values()):
        raise ValueError('Only observed nonnegative counts')
    usage = record.get('provider_usage') or {}
    proven = all(isinstance(usage.get(key), str) and 0 < len(usage[key].strip()) <= 200
                 for key in ('source', 'reference'))
    def observed(key):
        value = usage.get(key)
        return value if proven and type(value) in (int, float) and math.isfinite(value) and value >= 0 else None
    result = {'execution_id': record['execution_id'], 'session_id': record['session_id'], 'data_scope': 'fictional',
              'scope_reference': record['scope_reference'], 'observed_counts': counts,
              'counts_complete': record.get('counts_complete') is True,
              'duration_seconds': (timestamp(record['finished_at']) - timestamp(record['started_at'])).total_seconds(),
              'tokens_input': observed('tokens_input'), 'tokens_output': observed('tokens_output'),
              'credits': observed('credits'), 'provider_reference': {'source':usage['source'], 'reference':usage['reference']} if proven else None,
              'credit_savings': None, 'input_hash': digest(record)}
    folder = Path(directory); folder.mkdir(parents=True, exist_ok=True)
    path = folder / ('effort-' + digest(record['execution_id']) + '.json')
    try:
        with path.open('x', encoding='utf-8') as output:
            json.dump(result, output, indent=2)
    except FileExistsError:
        if json.loads(path.read_text()) != result:
            raise ValueError('Conflicting execution; preserve previous evidence')
    return result


def build_session_demo():
    source = json.loads((Path(__file__).parent / 'examples/session-events.json').read_text(encoding='utf-8'))
    result = prepare_session(source, now='2026-12-13T12:10:00Z', limit=1)
    return {'synthetic': True, 'summary': result['summary'], 'packet': result['packet'],
            'messages_sent': 0, 'external_requests': 0, 'llm_calls': 0, 'may_send': False, 'credit_savings': None}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Optional local folder for the fictional packet')
    args = parser.parse_args()
    result = build_session_demo()
    if args.output:
        source = json.loads((Path(__file__).parent / 'examples/session-events.json').read_text(encoding='utf-8'))
        result['saved'] = save_session(source, args.output, now='2026-12-13T12:10:00Z', limit=1)
    print(json.dumps({k: v for k, v in result.items() if k != 'packet'}, indent=2))
