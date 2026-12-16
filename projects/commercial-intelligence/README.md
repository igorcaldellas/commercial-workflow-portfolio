# Commercial Intelligence Lab — Python, n8n & Power BI

Independent portfolio project by Igor Caldellas. **Entirely synthetic data.** No employer code, customer records, messages, keys, paid APIs or outbound communications.

[Roteiro de prática em português](GUIA-PRATICA-PT.md).

## Business problem and deliverables

Turn a CRM snapshot and activity log into reconciled indicators, with explicit data-quality exceptions. Reuses the public [reporting scenario](../../examples/reporting/README.md): **30 companies, 120 contacts, 50 deals**. Adds deterministic simulated activities and meetings; they are not imported CRM history or professional results.

```mermaid
flowchart LR
    A[Synthetic reporting scenario] --> B[Python: validation and transformations]
    B --> C[CSV + SQLite + quality + hashes]
    C --> D[Power BI semantic model and report]
    E[n8n manual trigger] --> F[Loopback HTTP request]
    F --> B
    B --> G[n8n safety gate and summary]
```

## Run locally, without dependencies or accounts

From the repository root, with Python 3.10+:

```sh
python projects/commercial-intelligence/pipeline.py
python -m unittest discover -s projects/commercial-intelligence/tests -v
python projects/commercial-intelligence/build_assets.py
```

The standard-library pipeline uses CSV, JSON, SQLite, SHA-256, dates and data validation. It doesn't use an LLM or network. Output is deterministic; repeat runs replace the same local tables and reconcile the same records, rather than append duplicates. This is a bounded full-refresh demonstration, not a production incremental CRM sync.

Outputs: `output/*.csv`, `metrics.json`, `quality.json`, `manifest.json`. SQLite is local and Git-ignored. No calls to business APIs and no messages are sent. This does not claim that developing the project consumed no assistant credits.

## Metrics and important distinctions

| Metric | Definition | Synthetic baseline |
|---|---|---:|
| Win rate | Won / (Won + Lost) | 8 / 14 = 57.14% |
| Open opportunities | Current snapshot in open stages | 36 |
| Reply rate | Unique replying contacts / uniquely reached contacts | 40 / 120 = 33.33% |
| Meetings booked | Unique simulated meeting IDs | 24 |
| Meetings held | Unique meetings with state held | 18 |
| Missing amounts | Null amount; not zero | 3 |
| Missing owners | Unspecified owner in the existing snapshot | 45 |

Current stage distribution is **not historical conversion**. Won contract value is not recognized/received revenue. `closeDate` in the source is an expected close date and is not silently used as an actual close date. Unknown dates and owners stay unknown. Missing owners are quality warnings, not grounds to discard the entire portfolio. A duplicate activity and an orphan activity are deliberately injected and rejected; a conflicting duplicate fails the run.

Amounts are displayed in BRL by an explicit assumption of this demonstration, with no currency conversion or real financial attribution.

## n8n: validated local manual workflow

1. Run `python projects/commercial-intelligence/local_api.py` on the same computer as n8n.
2. In a local n8n Community instance, import `n8n/commercial-intelligence.json`.
3. Click **Execute workflow**. The request is restricted to `http://127.0.0.1:8766/run` with `{"dataset":"synthetic-v1"}`.
4. Read the safety gate and summary. Failures stop the workflow and appear in n8n execution details. Only the bounded local request retries (maximum twice); the pipeline is safe to repeat.
5. Stop the Python server with Ctrl+C.

The workflow has **no credentials, schedule, webhook or send nodes** and is exported inactive. The adapter rejects arbitrary inputs, browser origins and overlapping runs. It binds only to loopback. There is no public endpoint or background startup. It is a local learning adapter, not a production service.

The host-native loopback address assumes **n8n runs directly on the same host**. It is not a Docker recipe; don't replace the address or expose a tunnel without reviewing the deployment model. Self-hosted n8n Community software is free; hosting and connected services can cost money. No n8n account or service was provisioned by this project.

**Validation:** imported and executed in local n8n Community 2.50.8 on 2026-12-07. Two successful runs returned identical metrics without accumulating records. The exported workflow remains inactive and manual; this is not a production deployment.

## Power BI Desktop project

Open `powerbi/CommercialIntelligence.pbip` in Power BI Desktop (enable project/PBIP support if your Desktop version requires it), then **Refresh**. The semantic model embeds only these synthetic CSV snapshots in Power Query M, so it needs no credentials, absolute machine paths or external database.

- 7 tables, 6 one-way relationships, 14 DAX measures.
- 3 pages: pipeline/results, engagement/meetings and data quality.
- 15 visuals: KPI cards and bar charts. Report pages explicitly say FICTÍCIO.
- Power Query handles headers, blank-to-null conversion and explicit types.
- `powerbi/measures.dax` and `powerbi/ImportCsv.pq` are alternate learning references. The latter has a placeholder folder to replace when practicing CSV import.

`build_assets.py` regenerates the embedded model from the latest deterministic ETL outputs. Run it after changing the synthetic source, then reopen and refresh Desktop. n8n does **not** refresh Power BI Desktop or publish a dashboard automatically.

The PBIR files are validated against official Microsoft JSON schemas by `validate_bi.py` (optional developer dependency: `jsonschema==4.26.0`). On 2026-12-07, Power BI Desktop 2.160.1151.0 opened the PBIP and refreshed the seven tables. All three pages and 15 visuals rendered. Displayed DAX totals matched Python: 50 deals, 8 won, 6 lost, 57.1% win rate; 120 reached, 40 replies, 24 booked and 18 held meetings; 3 missing amounts and 45 missing owners. Selecting the Email bar changed reached/replies to 40/20. This validates the measures used by those visuals, not every possible custom measure. The missing PBIR version metadata found by Desktop has been fixed in the generator.

Power BI Desktop authoring is free. This project doesn't provision Power BI Service, paid licenses, refresh gateways or public sharing. The browser preview is a separate HTML preview of the Python output, clearly labeled, not embedded Power BI.

## Learning exercises

1. Explain and change the reply-rate denominator; add a regression test.
2. Insert a duplicate synthetic activity and explain why only one is counted.
3. Trace a failed local HTTP run in n8n; restore the Python adapter and retry manually.
4. In Desktop, inspect relationships and create a segment slicer; compare Python totals with DAX.
5. Explain why a stage snapshot isn't a conversion funnel and why unknown amounts aren't zeros.

## Adoption in a real operation

The production process remains unchanged. A future adapter can consume authorized exports, reuse the existing coordinator/checkpoint conventions and return exceptions. It must preserve a single active channel, already-scheduled emails, pauses, deduplication and proof of execution. Start in read-only mode and measure manual interventions and run time before claiming efficiency gains. Public examples must remain synthetic; never commit live exports or credentials.

## References

- [Python standard library](https://docs.python.org/3/library/)
- [n8n Community](https://docs.n8n.io/hosting/community-edition-features/)
- [Manual Trigger](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.manualworkflowtrigger/)
- [Power BI projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)
- [Power BI project report definition](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report)


## Efficient preparation and optional local AI

[AI-EFFICIENCY.md](AI-EFFICIENCY.md) adds a reproducible review-reuse fixture to the same 120-contact cohort. Python preserves pauses and exposes changed, incomplete and duplicate records. The manual n8n result includes its reconciled report without calling a model. An optional Ollama experiment uses 48 fictional messages; it is disabled by default and has no operational approval. Humanizer writing guidance and selected Superpowers maintenance practices are documented separately. These changes do not claim measured credit savings, a production incremental CRM sync or a new n8n editor validation.

## Consultative process

[CONSULTATIVE-SALES.md](CONSULTATIVE-SALES.md) documents six tested, independent fictional examples included in the fixed local adapter response and inactive manual n8n safety gate.
