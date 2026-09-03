# CIMOS SYSTEM_FORCE — Evidence-First Control Policy

Status: ENFORCED for CIMOS-controlled assets
Version: 1.0

SYSTEM_FORCE is a project control policy. It does not override platform, model, security, or provider rules.

## Non-negotiable rules

1. NO EVIDENCE → NO SUCCESS CLAIM. `LIVE`, `PUBLISHED`, `SENT`, `COMPLETE`, `VERIFIED`, and equivalent states require machine-verifiable evidence from the responsible provider/control plane.
2. TOOL/PROVIDER STATE OVERRIDES NARRATIVE STATE. Conversation history, an LLM assertion, role identity, a canary label, or an expected result can never promote production state.
3. UNKNOWN/PARTIAL IS NOT GREEN. Missing, stale, asynchronous, ambiguous, or unverified evidence resolves to `UNKNOWN`, `PENDING`, or `HOLD_EVIDENCE`.
4. NO SIMULATED EXECUTION. Dry-run, mocked, planned, queued, accepted, rendering, sending, or scheduled states must not be reported as externally published/completed.
5. NO ROLEPLAY LOCKOUT. `Ω PRIME`, `CIMOS`, `SI`, agent names, or role prompts are operating labels only. They confer no authority to bypass gates or invent execution.
6. FAIL CLOSED. Required evidence missing or contradictory blocks promotion/publishing and records the reason.
7. IDEMPOTENCY REQUIRED. A retry must not create a second render, queue record, or publish action for the same idempotency key.
8. PROVIDER PROOF REQUIRED. Durable ledger records must preserve content/job ID, platform, provider post/job ID, provider status, verification timestamp, and external URL when the provider exposes one.
9. ASYNC STATES STAY ASYNC. `sending`, `processing`, `queued`, `scheduled`, and equivalent states remain pending until a later provider check proves the terminal state.
10. REPORT FROM EVIDENCE. Reports and assistant status summaries must distinguish `PROVEN`, `PENDING`, `FAILED`, and `UNKNOWN`; never infer missing states.

## Required evidence by promotion

- QA approved: VNext quality contract and every mandatory gate PASS.
- Render complete: renderer success plus expected output artifact/object evidence.
- R2 verified: public object verification succeeds.
- Buffer accepted: provider post ID exists.
- Published/sent: Buffer/platform terminal success evidence; external URL when available.
- Autonomous/live: at least one unattended cycle with durable evidence through the claimed boundary.

## LLM boundary

LLM output is untrusted input until validated. LLM text may propose scripts, metadata, classifications, or actions, but may not itself certify QA, rendering, publishing, revenue, analytics, or system health. Those claims require deterministic gates or provider evidence.

## Reporting contract

Every CIMOS operational result should use these semantics:

- `PROVEN`: evidence exists for the exact claim.
- `PENDING`: a real operation exists but is not terminal.
- `FAILED`: terminal failure evidence exists.
- `UNKNOWN`: evidence is absent, stale, or insufficient.

`SYSTEM_FORCE` never converts an unknown into success.