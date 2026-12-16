# Consultative workflow laboratory

Independent fictional examples demonstrating six process improvements. No employer records, account configuration or operational adapters are included.

| Improvement | Demonstrated behavior |
| --- | --- |
| Structured discovery | Challenges, goals, plans, timeline, consequences, implications, budget and decision process retain reviewed buyer evidence. Missing budget remains unknown. Conflicts require review. |
| Evidence-based priority | Reviewed buyer signals can inform priority; pauses, fit and return dates prevail. Opens alone do not establish interest or purchase intent. |
| Useful sequences | Each new touch needs a documented addition. Previously approved text with the same context version is reused without rewriting. |
| Contextual materials | First meetings use a short introduction, documented examples and discovery. Later materials reuse the same brief; they do not automatically create proposals or claim a demo exists. |
| Complete next steps | Action, owner, date, expected decision and evidence are required. Existing task IDs are retained; no tasks are created. |
| Integration contracts | Explicit fields, stable IDs and checked CRM associations define a selective integration boundary. Conflicts require reconciliation and uncertain writes are not retried blindly. |

## Run

```sh
python projects/commercial-intelligence/operational_quality.py --consultative
python -m unittest discover -s projects/commercial-intelligence/tests -v
npm test
```

The deterministic result is also saved in `output/consultative-demo.json`. The existing loopback Python adapter returns it with the fixed synthetic dataset. The inactive, manual n8n workflow validates six components and rejects nonzero writes or sends. This is an offline teaching contract, not a live CRM integration. No new n8n editor import or hosted-site deployment is claimed.

The fixture performs no model calls, external requests, messages or business writes. It demonstrates reuse but does not measure token or credit savings. To measure a future authorized implementation, compare equivalent completed tasks, model usage, exceptions and manual corrections before and after adoption.
