# Applied learning and reliability demonstration

The portfolio links recent study to observable work, without claiming that course notes prove certification.

- **AI and agents:** deterministic triage, selective context, reuse and human review in `AI-EFFICIENCY.md`. No model training or production approval is implied.
- **RevOps and CRM:** stage definitions, explicit denominators, unknown values and follow-up responsibilities in the integrated operations lab.
- **Automation and integration:** the separate [HubSpot Academy practicum](https://github.com/igorcaldellas/igor-pereira-iwh-i-practicum) documents reading and creating Automation Playbooks through Node.js, Express, Axios and Pug in a developer test account. The official Academy fork is the starting point. The public case distinguishes the implementation from evidence documented in its README.

## Browser-only recovery scenario

For executable response planning, field ownership, bounded retries, quality indicators and an inactive n8n error-handler template, see [Operational quality](OPERATIONAL-QUALITY.md). These offline examples complement the browser scenario without accessing business accounts.

`dist/applied.html` and `dist/reliability.js` provide a separate fictional interaction:

1. Register a synthetic event, then repeat it: one record remains.
2. Reset; simulate a successful destination write followed by lost confirmation.
3. A new write is blocked while the outcome is uncertain.
4. Register a response and pause prospecting; reconcile the simulated destination.
5. One record remains and the pause remains set.

The state machine is pure and tested with Node. UI actions change memory in that tab only. It does not run the HubSpot practicum, access a CRM, prove real multichannel pauses or replace integration recovery tests. Reset discards only the fictional scenario.

## Measurement boundaries

The applied page offers optional in-memory counters for a fixed list of interaction types. They are off by default, carry no identity or URL, have no network destination and disappear on reload or opt-out. A demo start and recovered completion count at most once per scenario. These counters illustrate measurement semantics; they do not provide aggregate audience analytics. A contact-link click is not an inquiry or a qualified lead.

No production material, credentials, customer names or private operational code is used. The public website source is maintained separately from this repository; deployment and GitHub publication are verified independently.
