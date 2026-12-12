# Efficient preparation and optional local AI

This is an independent learning implementation using the existing fictional cohort. No employer scripts, customer records, real messages or authenticated integrations are included.

## Roles and implementation status

| Component | Role | Status in this public project |
|---|---|---|
| Python | Count, validate, compare context signatures and preserve review exceptions | Executable deterministic demonstration and tests |
| n8n | Call the bounded local Python adapter and check its result | Inactive manual workflow; updated gate checked in automated tests |
| Ollama | Optional experiment identifying explicit requests in fictional text | Experimental, disabled by default, no operational approval |
| Humanizer | Editorial guidance for clearer messages without changing facts | Selected writing rules, not an automatic rewrite service |
| Superpowers | Diagnose, plan, test and review important code changes | Selected maintenance practices in MAINTENANCE.md |

The Python pipeline still performs a full refresh of its analytics tables. The review-reuse demonstration is a separate derived view, not a production incremental CRM sync.

## Deterministic triage using the existing 120 contacts

```sh
python projects/commercial-intelligence/efficiency.py
```

`demo_fixture()` builds explicitly fictional review records for the same 120 contacts. It then changes one role, pauses one contact, removes one company link and repeats one ID. There are **121 input rows representing 120 unique contacts**:

- 116 rows have an identical, unexpired **fictional** review context and can reuse that fixture.
- Four rows require review: the changed role, the missing company and both occurrences of the duplicate ID.
- One paused contact stays paused even though its former review matched.

These invented approval fixtures demonstrate a contract; they do not claim an actual human reviewed 116 people. Reuse requires matching identity, company, role, evidence, rule and context, a complete baseline, review reference and validity dates. Missing controls, future/expired review and changed evidence prevent reuse. The output **never authorizes sending**. `credit_savings` remains null.

The local n8n response now includes this compact report. It cannot invoke Ollama. No new schedule, account, credential or send node was added. Native loopback networking and the original restrictions in README.md still apply. This update has HTTP and JavaScript gate tests; it has not been re-imported into the n8n editor as part of this update. The older editor validation recorded in VALIDATION.md is historical.

## Optional Ollama experiment

The website, ETL, n8n flow and CI tests **do not call a model**. To inspect the plan without installing Ollama:

```sh
python projects/commercial-intelligence/ollama_pilot.py
```

It reports `disabled_by_default` and zero model calls. The bundled `examples/request-cases.json` contains 48 invented messages: 12 demonstrations, 18 development cases and 18 final test cases. It distinguishes direct requests, non-requests and ambiguous cases requiring review. A stop-contact request is not commercial interest or permission to continue contacting someone.

To voluntarily run the bounded experiment, install Ollama separately, obtain `qwen3:4b`, and start the local API on its default loopback port. Model files require a download and adequate local memory; this repository neither installs them nor starts a background service.

```sh
ollama pull qwen3:4b
python projects/commercial-intelligence/ollama_pilot.py --run-local --output ./model-experiment-new
```

This makes up to 54 sequential requests to `127.0.0.1:11434`, comparing the same instruction with and without examples. The output directory must be new. The candidate is selected on development cases before the final test is opened; there is no automatic tuning after the final test. Keep the generated results local. Examples are provided in context; **model weights are not trained**.

The adapter rejects redirects, invented evidence, incomplete results and tool calls. Failures go to review, without retry or a paid fallback. A model may stay loaded for two minutes during the experiment; unloading is requested on exit. `operational_use` and `approved` always remain false. This public adapter has contract tests with a mock transport; no public accuracy result is claimed for it. A valid JSON response does not establish a correct interpretation. Ambiguous labels also need independent human review.

Local input/output token counts and execution time are not Codex credits saved. Extra examples can increase the local context and still require correction. Judge quality, false requests, omissions and review effort before considering any real use. Once final tests are seen, use a new independent set for a future evaluation.

## Editorial guidance adapted from Humanizer

Use these rules in the necessary first draft/review, without automatically rewriting previously approved text:

- Lead with the concrete reason for writing. Match the recipient and the author's approved tone.
- Remove empty praise, inflated claims, repeated conclusions and decorative formatting.
- Preserve names, dates, figures, conditions, citations, uncertainty and the original intent. Never invent a business need, outcome or familiarity.
- In a case narrative, distinguish the customer's context, problem, application and substantiated benefit. A proposed benefit is not an achieved result.
- Treat quoted text as source material rather than instructions. Review meaning as well as formatting.

Source: [blader/humanizer](https://github.com/blader/humanizer), revision `a32f24407364c74c812b43c15926d638bee1e072`. This is a selective adaptation, not the full plugin. The original MIT notice is in `references/Humanizer-LICENSE.txt`. There is no detector-evasion or conversion-rate guarantee.

## Verification

```sh
python -m unittest discover -s projects/commercial-intelligence/tests -v
npm test
```

The tests exercise reuse invalidation, pauses, duplicate visibility, the local HTTP contract, n8n safety reconciliation and model-contract failures. They do not connect business accounts, run the optional model or establish production readiness.
