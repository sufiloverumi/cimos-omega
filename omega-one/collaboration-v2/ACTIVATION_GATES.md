# Activation gates (revision 2)

Activation is HOLD. Every gate is UNKNOWN until evidence exists. Nothing is self-certified: an executor never signs its own gate.

## Signing rules
- A gate is PASS only with a reviewer different from its executor, and evidence the reviewer re-retrieved.
- While the agents share one GitHub identity (`identity_mode` L1_SHARED or UNKNOWN, the current state), every gate must be reviewed and signed by the HUMAN, and the executor must be an agent whose evidence the human reviews. An agent reviewing another agent does not count as independent when both act as the same GitHub account.
- Agents may only move a gate backwards (to FAIL or UNKNOWN).

## Which gates can be waived
`ACCEPTED_RISK` exists for exactly one gate. **Only S4 (protection) may be satisfied by ACCEPTED_RISK**, and only when the human signs it with written compensating controls. This is the single entry in `WAIVABLE_GATES` in the validator. Every other gate is a critical safety test and cannot be waived by anyone: the validator rejects ACCEPTED_RISK on them and does not count them as satisfied. Gate S11 (identity) cannot be waived either; when distinct identities cannot be proven, the ledger stays in L1_SHARED mode and the human reviews everything.

| Gate | Pass condition | Executor / reviewer today | Waivable |
|---|---|---|---|
| S1 Access | Both agents retrieve the same canonical files; blob SHAs match; actual read/write capability recorded | Claude Code / HUMAN | No |
| S2 Safe write | Harmless record written and read back on the disposable branch; commit and blob SHA recorded; no production file changed; no workflow run triggered | Claude Code / HUMAN | No |
| S3 Lock | Two writers share one stale SHA: exactly one write succeeds, the other is rejected and stops; duplicate claim and stale revision rejected; final state recorded | Claude Code / HUMAN | No |
| S4 Protection | main and the production branch protected, OR human ACCEPTED_RISK listing compensating controls (protection and rulesets returned HTTP 403 on the current plan) | ChatGPT collects facts / HUMAN | **Yes (only gate)** |
| S5 Budget | Current billing verified with evidence; reservation contention test passed; unknown balance fails closed | ChatGPT / HUMAN | No |
| S6 Isolation | Diff against main shows no workflow or queue change; Make 6980794 and monitor unchanged (read-only inspection) | ChatGPT / HUMAN | No |
| S7 Recovery | On fixtures: stale claim released by human, quarantined effect reconciled, rollback rehearsed | Claude Code / HUMAN | No |
| S8 Cross-review | Every executor claim reviewed through independent retrieval and signed by the human | an agent / HUMAN | No |
| S9 Approval | Explicit human authorization recorded | an agent prepares / HUMAN | No |
| S10 Workflow trigger audit | Every workflow's `on:` triggers on all branches inventoried (push, pull_request, workflow_dispatch, schedule, workflow_run); pushes to omega-one/* and test branches trigger nothing; the Actions run list for each branch is empty | ChatGPT / HUMAN | No |
| S11 Identity | Identity mode determined and recorded with evidence. L2_DISTINCT only if distinct authenticated principals are proven; otherwise L1_SHARED with human review of everything. Token scopes reviewed; ChatGPT connector admin rights reviewed | ChatGPT / HUMAN | No |
| S12 Kill switch | Documented and rehearsed on staging: activation to HOLD, tokens revoked, publisher disabled | Claude Code / HUMAN | No |
| S13 Test suite verified | The validator and its full unit-test suite are re-run in an environment the author does not control, at a named commit SHA, with the verbatim output recorded, and signed by the human | ChatGPT / HUMAN | No |

## Order
S10 first. It is the precondition for creating other branches and for STAGING_TEST_AUTH. Then S11, S13 (so the tooling is trusted before it is relied on), S1, S2, S3, S4, S5, S6, S7, S8, S12, and finally S9.

## STAGING_TEST_AUTH (resolves the circular dependency)
A separate human authorization. It allows only harmless reads and writes (`TEST_READ`, `TEST_WRITE`) on disposable test branches and files, and only after gate S10 passes. It does NOT authorize production deployment, publishing, metered operations, Make scenario changes, protected-queue changes or credential changes. The validator rejects any other scope.

## Activation condition (HOLD until all of this is true)
1. Gates S1 to S13 are all PASS, except S4 which may instead be a human ACCEPTED_RISK. In particular S13 must be PASS: the test suite is independently verified before activation.
2. S9 is signed by the human and the ACTIVATION authorization is GRANTED by the human.
3. `identity_mode` is L2_DISTINCT. Production authorization is refused by the validator while it is L1_SHARED or UNKNOWN.
4. The ledger's `enforcement` block shows token_least_privilege, execution_gateway and workflow_edit_restriction VERIFIED (by the human), and branch_protection VERIFIED or covered by the S4 ACCEPTED_RISK.
5. The verified available budget is known.
Any FAIL, UNKNOWN, NOT_BUILT or missing evidence means HOLD.

ACTIVE only permits production-namespace tasks to be claimed. Each production task still needs its own human `approval_ref`, and the first publishing pilot is a separate, explicitly approved task. ACTIVE does not mean publishing is authorized.

## Revocation
The human may set activation to HOLD or an authorization to REVOKED at any time.
