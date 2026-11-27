# Test protocol S1 to S3 (and S10)

Status: PROPOSED. Nothing below has been executed. Do not record a result without the evidence listed.
Executor: Claude Code, only after STAGING_TEST_AUTH is GRANTED by the human (which itself requires S10 PASS). ChatGPT re-retrieves everything as supporting evidence; because the agents share one GitHub identity, the HUMAN signs every result.
Zero cost. No production, publishing, metered, Make, queue or credential action is permitted at any step.

## Rules for every step
- Record the actual HTTP status or command output verbatim. Never write "expected" as a result.
- Never include a token. Record the authenticated login only.
- On any surprise, stop, mark the gate UNKNOWN or FAIL, and tell the human.
- Mark a test PASS only when the reviewer has re-retrieved the evidence.

## S10 Workflow trigger audit (first, read-only; owner ChatGPT)
1. List every file under `.github/workflows/` on main and on the production branch. Record each blob SHA.
2. For each, record its `on:` block: push (branch filters), pull_request, workflow_dispatch, schedule, workflow_run, repository_dispatch, and any `paths` filters.
3. Determine whether a push to `omega-one/*` or a test branch can trigger any workflow. Schedules and workflow_dispatch run from the default branch only; push triggers need branch filters checked.
4. PASS only if no workflow can run from pushes to omega-one/* or test branches. Otherwise FAIL. S10 cannot be waived by ACCEPTED_RISK (only S4 can).

## S1 Access
1. Authenticate; record the login (`GET /user`) and the permission level on the repo, without any token.
2. Read the files on omega-one/dual-ai-staging. Record each blob SHA.
3. Record which capabilities actually exist: read, create branch, write file, open PR. Do not infer.
4. PASS evidence: blob SHAs match what ChatGPT retrieves for the same commit.

## S2 Safe write (disposable branch only)
1. Create `omega-one/test` from the staging commit (only after S10 PASS and STAGING_TEST_AUTH).
2. Write `test/TEST_LEDGER.json` (harmless fixture, copy of the shipped ledger) by CAS. Record commit SHA and blob SHA.
3. Read it back; compare bytes.
4. Diff against main: confirm only the test file changed and no workflow run started (list Actions runs for the branch; expect none).
5. PASS evidence: commit and blob SHAs, empty run list, diff showing one added file.

## S3 Lock (sequential first, simultaneous second)
Use two distinct writers (two principals if available; otherwise two sessions, flagged as L1).
1. Both GET the test ledger; record the same blob SHA S0 and revision R.
2. Writer A claims task TEST-001 (revision R+1, token A) with PUT using S0. Expect success; record status and new blob SHA.
3. Writer B claims the same task with PUT using the stale S0. Expect 409 or 422. Record the actual code and body. B must stop.
4. Re-read: token A present, generation 1, revision R+1.
5. Duplicate claim: B re-reads, sees the claim, and does not write.
6. Stale revision: submit a ledger with revision R+1 again (not R+2) using the current SHA. The validator must reject it.
7. Near-simultaneous attempt: issue both PUTs concurrently from the same S0. Exactly one must succeed. Record which.
8. PASS evidence: the failing HTTP responses, the final blob SHA, and the validator output. State plainly that this shows GitHub's behavior in these trials, not a proof.

## S13 Independent verification of the validator and its tests (before the tests above are relied on)
1. The author (Claude) does not run this step. ChatGPT or the human checks out the exact commit SHA under review in an environment the author does not control.
2. Run from the `omega-one/collaboration-v2/` directory: `python3 -B -m unittest -v test_validate_ledger` and `python3 -I validate_ledger.py TASK_LEDGER.json`. Standard library only; no installs; zero cost.
3. Record verbatim: the commit SHA tested, the Python version, the full test count and result line, and the validator output.
4. Also read the validator source against `ACTIVATION_GATES.md` and note any rule the tests do not exercise.
5. PASS evidence: recorded output at a named SHA, signed by the HUMAN (identity is shared). The unit tests are offline checks of the validator logic. They prove nothing about GitHub, permissions or CAS behavior.

## S11 note
Record the authenticated login for each agent and the human, never tokens. If the logins are identical, keep `identity_mode` L1_SHARED; the gate can PASS in that mode, but all reviews stay human.

## Reviewer checklist (ChatGPT retrieves, the human signs)
Re-fetch every commit, blob and run list. Compare to claims. Record PASS, FAIL or UNKNOWN per gate, with your own evidence references.
