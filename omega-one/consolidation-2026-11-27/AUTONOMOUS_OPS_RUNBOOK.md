# OMEGA ONE — Exception-only autonomous operations runbook

Status: **PREPARED, NOT ACTIVE.** Nothing here is scheduled. Activation is Phase D and requires owner approval after the
first genuine pilot is EXTERNALLY VERIFIED (published on YouTube with a video ID).

## 1. Scheduler requirements (none exist today)

| Requirement | Proposed mechanism | Why |
|---|---|---|
| Recurring trigger | GitHub Actions `schedule:` on a NEW reviewed workflow (not `omega-pilot.yml`) | Cloud-only, already the execution platform |
| Single writer | `concurrency: group: omega-ops, cancel-in-progress: false` | One active render batch globally |
| Budget cap | GitHub Billing spending limit at the account level + per-run `timeout-minutes` | Hard stop that code cannot exceed |
| Kill switch | Repo variable `OMEGA_OPS_ENABLED` must equal `true`; every job's first step exits 0 otherwise | Owner disables without a code change |
| State | `omega-ledger` branch (publish ledger, CAS by non-fast-forward push) + `batch_state.json` per batch | Durable, inspectable, resumable |

Cadence proposal: one batch every 6 h producing at most 6 items (one per channel), until measured capacity supports 12/day.

## 2. Health checks (each run, before any metered step)

1. Kill switch is `true`; otherwise exit 0.
2. Budget: month-to-date Actions minutes and storage read from billing evidence; projected cost of this batch must fit the
   remaining allowance of the $10 ceiling. **Unknown budget → no metered work.**
3. Credentials (read-only): Buffer `GetOrganizations` (no write); R2 `HeadBucket`. Failure → open the provider breaker, stop that stage only.
4. Ledger reconcile (`buffer_publish reconcile`): any QUARANTINED item is an exception for a human; it never blocks other items.
5. Inventory: count approved-and-delivered records per channel; produce only for channels below 4 reserve (max 24 total).

## 3. Execution per batch

`content_qa` lint (FAIL blocks) → narrate → render → `run_checks` (technical + final AV + audio QA) → **editorial HOLD** →
approval → deliver (R2 byte read-back) → `fifo_plan` → schedule (INTENT before call) → read-back → reconcile later.

Each item runs through `batch_runner.run_batch` with its own checkpoint:
- one item's failure never stops another;
- one retry, only for a transient error on a read-only step;
- mutating steps are never retried; ambiguity → QUARANTINED;
- two failures of the same step in one batch open its breaker; the rest of the batch is DEFERRED, and the next batch probes once.

## 4. The editorial gate (unchanged)

The mandatory human editorial approval stays. "Exception-only" means the human reviews a **queue of finished, QA-passed
videos** once or twice a day, not every stage. Proposal for owner decision (measurable alternative, not self-approved):
after 30 consecutive human approvals with zero post-publication corrections on a channel, the owner may approve sampled
review (e.g., 1 in 3) for that channel only. Until then, 100% review.

## 5. Recovery triggers and actions

| Trigger | Automatic action | Human needed? |
|---|---|---|
| Transient read-only failure | one retry | no |
| Same step fails twice in a batch | breaker OPEN, defer remaining items | only if it persists into a second batch |
| Buffer HTTP 401 on createPost | intent RELEASED (provably no post), stage stopped | rotate `BUFFER_API_KEY` |
| Buffer 403 / GraphQL auth error / timeout / 5xx on createPost | QUARANTINED, `credential_problem` flag where relevant | yes: confirm in Buffer, then `release` by name |
| Read-back mismatch | QUARANTINED, post id kept | yes |
| Mutating step interrupted | controller QUARANTINE on resume | yes |
| R2 byte mismatch | delivery fails, item FAILED | if it repeats |
| Audio/AV/content QA FAIL | item FAILED before delivery | regenerate decision |
| Missed slot | **no catch-up flood**: next free registry slot via `next_slot` | no |

## 6. Escalation

One message per batch to the owner, only when there is an exception: list of QUARANTINED / FAILED items with reason,
open breakers, budget status, and the single action required. No message when everything passed.

## 7. Budget enforcement

- Spending limit in GitHub Billing is the hard control; code-level estimates are advisory.
- No Claude/OpenAI API calls in the loop until a separate, owner-approved allocation exists (≤ $5 inside the $10 ceiling).
- Kokoro runs on the runner (no per-call cost). R2 egress is free; storage is within the free tier at this volume (verify).
- Record per batch: billed minutes, artifact bytes, R2 bytes, failed-run minutes.
