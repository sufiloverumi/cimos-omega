# Activation gates

Activation is HOLD. Every gate is UNKNOWN until evidence exists. A gate is PASS only with a different reviewer than its executor, and evidence the reviewer re-retrieved. `ACCEPTED_RISK` is a human-only status with written compensating controls.

| Gate | Pass condition | Default executor / reviewer |
|---|---|---|
| S1 Access | Both agents retrieve the same canonical files; blob SHAs match; actual read/write capability recorded | Claude Code / ChatGPT |
| S2 Safe write | Harmless record written and read back on the disposable branch; commit and blob SHA recorded; no production file changed; no workflow run triggered | Claude Code / ChatGPT |
| S3 Lock | Two writers share one stale SHA: exactly one write succeeds, the other is rejected and stops; duplicate claim and stale revision rejected; final state recorded | Claude Code / ChatGPT |
| S4 Protection | main and the production branch protected, OR human ACCEPTED_RISK listing compensating controls | Human or ChatGPT / other |
| S5 Budget | Current billing verified with evidence; reservation contention test passed; unknown balance fails closed | ChatGPT / Claude |
| S6 Isolation | Diff against main shows no workflow or queue change; Make 6980794 and monitor unchanged (read-only inspection) | ChatGPT / Claude |
| S7 Recovery | On fixtures: stale claim released by human, quarantined effect reconciled, rollback rehearsed | Claude Code / ChatGPT |
| S8 Cross-review | Every executor claim reviewed by someone else through independent retrieval | the other agent or human |
| S9 Approval | Explicit human authorization recorded | Executor: either agent / Reviewer: HUMAN |
| S10 Workflow trigger audit | Every workflow's `on:` triggers on all branches inventoried (push to any branch, workflow_dispatch, schedule, workflow_run, pull_request); pushes to omega-one/* and test branches trigger nothing | ChatGPT / Claude |
| S11 Identity | Distinct authenticated principals proven, or human review declared as mandatory; token scopes least-privilege; ChatGPT connector admin rights reviewed | Human / ChatGPT |
| S12 Kill switch | Documented and rehearsed on staging: activation to HOLD, tokens revoked, publisher disabled | Human / Claude |

## Order
S10 first. It is the precondition for creating other branches and for STAGING_TEST_AUTH. Then S11, S1, S2, S3, S4, S5, S6, S7, S8, S12, and finally S9.

## STAGING_TEST_AUTH (resolves the circular dependency)
A separate human authorization. It allows only harmless reads and writes (`TEST_READ`, `TEST_WRITE`) on disposable test branches and files, and only after gate S10 passes. It does NOT authorize production deployment, publishing, metered operations, Make scenario changes, protected-queue changes or credential changes. The validator rejects any other scope.

## Activation condition
ALL of S1 to S12 are PASS or ACCEPTED_RISK, AND S9 is signed by the human, AND the ACTIVATION authorization is GRANTED by the human, AND the verified available budget is known. Any FAIL, UNKNOWN or missing evidence means HOLD.

ACTIVE only permits production-namespace tasks to be claimed. Each production task still needs its own human `approval_ref` before work starts, and the first publishing pilot is a separate, explicitly approved task. ACTIVE does not mean publishing is authorized.

## Revocation
The human may set activation to HOLD or an authorization to REVOKED at any time. Agents may only move a gate backwards (to FAIL or UNKNOWN), never forwards on their own.
