# Structured sessions with fictional data

Five process improvements, reproduced independently as a learning project. No private operational code, customer records, identities, configuration or evidence has been copied here.

| Improvement | Public implementation | Boundary |
|---|---|---|
| Structured intake | `session_workflow.prepare_session` and `examples/session-events.json` | Distinct event kinds, source IDs, account, confirmed identity and known/unknown receipt time |
| Compact context and reuse | Field projection plus `save_session` | Packet and original details stored separately; same input/options/code and valid snapshot permit reuse |
| Grouped exceptions | Per-account/channel/type/reason groups | Individual review remains required; omitted events and every urgent pause remain visible |
| Recoverable errors | Inactive safe handler and finite probe templates in `n8n/` | Explicit local setup; no automatic activation, external notification or mutation retry |
| Effort per execution | `record_effort` | Observed counts and supplied provider receipts only; conflicting execution cannot overwrite earlier evidence |

## Try the deterministic example

```sh
python projects/commercial-intelligence/session_workflow.py
python projects/commercial-intelligence/session_workflow.py --output session-demo-output
python projects/commercial-intelligence/session_workflow.py --output session-demo-output
```

The fixture contains three invented events: one connection acceptance and two human responses. With the demonstration limit of one exception, the result is one deterministic route, one included exception, one omitted exception and two urgent pause checks. An acceptance never becomes a human response. Unknown receipt time stays null; supplied timestamps require a timezone.

The optional output stores a compact packet, separate original details and an integrity receipt. The second identical call reuses the packet. Content-addressed names preserve prior files when source, options or code change; a corrupted packet is rejected. Snapshots are valid for at most 30 minutes. The fixed example uses an explicitly supplied historical clock for reproducibility, rather than claiming current observations.

Reuse concerns preparation and fictional semantic-review fixtures. It does not establish current identity, authorization, channel state, paused prospecting or a completed CRM write. Text excerpts are source data, never executable instructions. A truncated excerpt requires reading its full original before interpreting it. Never delay an urgent pause check to wait for a larger batch.

## Existing n8n path

The manual workflow calls the same loopback Python adapter with the same fixed fictional dataset selector. Its response now includes the session demonstration and a gate that reconciles unique events, routes, review exceptions, omitted items and urgent checks. No model, scheduler, new endpoint or account connection is added. The local HTTP contract and Code-node gate are tested; this updated public workflow has not been imported into an editor as part of this repository update.

For the optional real Error Trigger exercise, follow [the error-handler instructions](OPERATIONAL-QUALITY.md#n8n-setup-and-limits). Templates remain inactive and unbound. A successful code-node test is different from a confirmed production-trigger execution. The public project includes no private instance IDs, execution results or credentials.

## Record effort without inventing savings

```python
from session_workflow import record_effort

result = record_effort({
    "data_scope": "fictional",
    "session_id": "fictional-session-01",
    "execution_id": "fictional-execution-01",
    "scope_reference": "fictional-measurement-proof",
    "started_at": "2026-12-13T12:00:00Z",
    "finished_at": "2026-12-13T12:10:00Z",
    "observed_counts": {"tool_calls": 3, "reads": 1, "rework": 0},
    "counts_complete": True
}, "session-demo-output")
```

Use one stable execution ID per logical run. An identical record reuses the file; a different record under that ID is rejected. Missing counters are not implicitly zero. Tokens and credits stay null unless valid nonnegative values have a provider source and reference. Receipt provenance is retained; credit savings stays null even when usage is supplied. This project does not measure total chat or subscription usage.

Compare equivalent scopes and quality evidence before drawing conclusions. Runtime, JSON size, fewer tool calls or passing tests alone do not prove credit savings. Run the existing tests with `python -m unittest discover -s projects/commercial-intelligence/tests -v` and `npm test`.
