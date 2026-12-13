# Operational quality: independent offline examples

These teaching examples extend the existing fictional analytics and review-reuse lab. They were implemented independently for this public project; no private operational files, records, account configuration or real messages are included.

## Run locally

The [structured session guide](SESSION-WORKFLOW.md) adds executable intake, compact packet reuse, grouped exceptions and per-execution effort measurement. The existing local adapter now includes its fictional summary in the manual n8n response. It accepts the same fixed dataset selector, with no new endpoint or arbitrary-input capability.

```sh
python projects/commercial-intelligence/operational_quality.py
python -m unittest discover -s projects/commercial-intelligence/tests -v
npm test
```

The example prints a five-minute interval between a fictional capture and its supplied pause proof, one fictional opportunity without a next step, a bounded GET retry decision and a refusal to repeat a POST. It does not read the lab's main cohort or claim coverage of a real operation. These functions do not call a model, perform HTTP, send messages, change a CRM, sleep, or start a service.

| Component | What it demonstrates | Control preserved |
|---|---|---|
| `plan_response` | Reuse an exact response identity/context; reconcile changed data under the same ID | Always verify identity, meaning, pauses and affected destinations; unknown receipt time remains null |
| `review_field` | Explicit field ownership, subject-specific evidence and version checks | Existing values, paused/unknown state and manual stage decisions cannot be silently overwritten |
| `retry_plan` | At most three GET attempts with a maximum 30-second wait | POST/PATCH and permission errors are not automatically repeated; this function only plans |
| `quality_report` | Supplied pause evidence and opportunities without a next step | Missing evidence is unknown; an absent next-step property differs from explicitly confirmed null |
| `n8n/safe-error-handler.json` | Error Trigger followed by an allowlist of output metadata | No raw error body, message text, outgoing notification, model call or automatic retry |

## n8n setup and limits

The error workflow is an inactive, credential-free template. Import it into an isolated learning instance and select it as the Error Workflow of a separate synthetic test workflow. Trigger a controlled error in that test workflow and inspect the handler execution. This repository does not import, enable or attach it automatically. Code-node tests do not prove the actual Error Trigger fired. The manual ETL trigger and loopback endpoint are unchanged; its updated safety gate also checks fictional session coverage.

`n8n/safe-error-probe.json` provides an inactive webhook-to-Stop-And-Error exercise. In a loopback-only test instance, bind it to the imported handler, deliberately publish the probe, read its actual production URL from the editor, and send one empty fictional request. Confirm a failed probe execution and a successful handler execution, then unpublish the probe. Do not use manual execution alone as proof of Error Trigger behavior. No live instance IDs, bindings or execution logs are distributed with this project.

An original error can still appear in n8n's own execution history. The allowlist limits this handler's output, not all upstream logs. Use fictional inputs and the instance's normal access and retention controls.

## Recovery and measurement

The browser demonstration at `dist/applied.html` and its Node tests already exercise duplicate events, lost confirmation, destination reconciliation and preserved pauses. The Python examples add planning and reporting; they are not a second implementation of that state machine.

A workflow JSON export or Git commit is not a full instance backup. A restore exercise needs the test database, compatible version, configuration, encryption key and required binary volumes. Restore only to an isolated instance with outbound actions disabled. No real instance restore has been performed by this public example.

Compare equivalent workloads and quality checks before claiming efficiency. Execution time and payload size are not provider tokens or subscription credits. `credit_savings` stays null. A structurally valid model answer still requires semantic review. Drafting guidance is applied when a draft needs review; already reviewed text is not automatically rewritten. New demonstration drafts should avoid exclamation marks while preserving original quotations.
