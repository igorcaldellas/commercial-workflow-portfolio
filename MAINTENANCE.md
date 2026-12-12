# Proportionate code maintenance

Selected practices adapted from [obra/superpowers](https://github.com/obra/superpowers), revision `522986dabe61efd8bee711a6ffe30df679cf6195`. The original MIT notice is preserved in `projects/commercial-intelligence/references/Superpowers-LICENSE.txt`. No global plugin, hook, automatic agent or new approval workflow is installed.

| Trigger | Practice | Evidence |
|---|---|---|
| Bug or inconsistent integration | Reproduce with synthetic data and investigate the cause before patching | Failure, hypothesis and relevant caller/interface |
| Multi-module change or critical contract | Write a short plan using existing components | Desired behavior, affected files, risks, tests and reversal |
| Important behavior change | Test the observable behavior and make a minimal change | Relevant failing case and passing verification |
| Critical change or integration | Review requirements, consumers, errors and data protection | Findings and resolved material defects |
| Review feedback | Check the suggestion against the implementation | Technical reason to accept or reject it |
| Completion | Verify the actual deliverable | Test output, diff and publication state |

Use the step that fits the change. Cosmetic edits do not need tests that merely repeat the implementation; small changes do not need a separate plan or agent. Reuse valid evidence and rerun checks after relevant changes. Expand testing when impact or a failure warrants it. Do not delete working code or change real data to demonstrate a failing test.

Review idempotence, null handling, duplicate identities, pauses and outbound restrictions where relevant. Reviewer suggestions are not automatically correct. An independent review may help a critical change when authorized; it is not a compulsory second agent for every task.

Keep fictional fixtures, source references and generated model experiments distinct. ETL success, contract tests, editor validation, local model quality, a Git commit and a deployed website are different claims. Never imply one proves another. Only publish reviewed public files; do not copy private exports, connection settings, logs or operational histories.

For this repository, run the applicable Python tests and `npm test` before publishing behavior changes. The main website host is separate from GitHub: a push updates the repository and runs CI, not that host. No saving percentage or quality improvement is claimed just from adopting these practices.
