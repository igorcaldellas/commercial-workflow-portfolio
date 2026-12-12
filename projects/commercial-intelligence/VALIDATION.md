# Local acceptance — 2026-12-07

Entirely synthetic data; no customer accounts, credentials, messages or paid APIs.

| Component | Version | Observed result |
| --- | --- | --- |
| n8n Community, local CLI | 2.50.8 | Imported inactive workflow; manual execution and repeat succeeded with identical metric hashes |
| Power BI Desktop | 2.160.1151.0 | Opened PBIP, refreshed seven tables, rendered three pages and 15 visuals; saved local validation copy |
| Python | standard-library pipeline | Seven tests passed: reconciliation, idempotence, rejection of invalid inputs, local HTTP path |
| PBIR | official Microsoft schemas | 21 JSON files validated; schema checks do not execute DAX |

## Power BI acceptance

Displayed totals: 50 deals, 8 won, 6 lost, 57.1% win rate; 120 reached, 40 replies, 24 booked and 18 held meetings; 3 missing amounts, 45 missing owners, 120 contacts and 33.3% reply rate. Selecting the Email bar changed reached/replies to 40/20, then the selection was cleared. These results matched Python outputs. The missing version.json detected on first open was fixed in build_assets.py and the portable project.

The local saved copy and application caches remain outside Git. Public PBIP contains portable definitions and synthetic snapshots. The website is an HTML analytical preview, not embedded Power BI Service. No paid sharing, service publication, gateway or automatic Desktop refresh was configured.

## n8n acceptance

The three-node manual workflow executed the loopback Python ETL and safety gate. Two successful runs produced identical metrics; the pipeline idempotence test also verified stable output hashes. With the adapter stopped, execution failed with connection refused and did not pass the safety gate. After restarting the adapter, a fresh manual execution succeeded. Retry is bounded to two attempts in the workflow configuration. Local execution logs and n8n configuration remain private.

## Limits

This is a local learning and portfolio demonstration, not a production commercial deployment. No messages were sent. No paid tool/API credits were used by the pipeline; this does not mean the development session consumed no Codex allowance. Installing tools does not replace supervised practical experience.


## Efficiency and optional model update — 2026-12-12

The added Python review-reuse fixture and updated local HTTP response have automated behavioral tests. The exported n8n gate is exercised as JavaScript, including outbound and reconciliation failures. The graph remains manual and inactive; the changed export was not re-imported into the n8n editor in this update. Model integration tests use a mock transport: no accuracy, real-model execution or production approval is claimed for this public adapter. Existing Power BI validation above is historical; no PBIP change is required for the review-reuse example.
