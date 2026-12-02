# OMEGA ONE operating state (canonical, human-readable)

Standing mandate: `omega-one/MANDATE.md` (adopted 2026-12-01). Machine state is authoritative: `production_ledger.json`, `publish_ledger.json` and the derived `state.json` on branch `omega-ledger`. This file records what those ledgers cannot: blockers, decisions and the next action. Update it only when something changes.

Last updated: 2026-12-01 17:30 PT by Claude.

## Verified state

| Metric | Value | Evidence |
|---|---|---|
| Videos produced (QA passed) | 24 | production ledger; render runs up to 46772205054 |
| Unpublished reserve | 24 (4 per channel, at cap) | `state.json` |
| Scripts prepared, not rendered | 18 (batch 24, rounds 2-4) | `omega-one/batch-24-2026-12-01/batch_24_jobs_manifest.json` |
| Editorial approvals | 24 videos + 24 batch-24 scripts, owner sufiloverumi, 2026-12-01 16:33 PT | `ops/ops-requests/O-20261202-001-release-all-24.json`, `batch-24-2026-12-01/SCRIPT_APPROVAL.json` (in the ledger after the release run) |
| Scheduled / published | 0 / 0 | publish ledger |
| Verified YouTube IDs | 0 | none |
| Spend this month | $0 metered; Actions minutes free (public repo) | GitHub billing page, owner screenshot 2026-12-01 |
| Realized revenue | $0 of $1,000,000 | no monetized channel yet |
| Live end-to-end cycles | 0 of 5 | none published |

## Persistent execution (what actually runs without a chat open)

| Mechanism | Schedule (UTC) | Gate | Status |
|---|---|---|---|
| `omega-render-requests.yml` AUTO replenish | 01:41, 13:41 | `OMEGA_AUTO_REPLENISH=true` | **off** (deliberately until first verified publication) |
| `omega-ops-requests.yml` reconcile and schedule cycle | 06:17, 18:17 | `OMEGA_OPS_ENABLED=true` + `omega-release` reviewer | **off** |
| `omega-preserve.yml` artifact archive | 15:23 daily | none | on |
| Claude scheduled task "OMEGA ONE daily operations check" | daily | reads this file; never approves | on (created 2026-12-01) |

Routine execution is deterministic GitHub Actions code. The Claude scheduled task only handles work that needs judgement: diagnosing failures, writing the next batch of scripts when fewer than 12 prepared scripts remain, analytics review, and updating this file.

## Owner-only blockers (consolidated)

1. Set `OMEGA_OPS_ENABLED=true` (repository variable).
2. Human editorial review: the 24 rendered videos plus the batch-24 scripts (`SCRIPT_REVIEW_PACKAGE.md`). Provide the approver name and approved content IDs, in chat or via ChatGPT, so a `release_batch` request can be filed.
3. Approve the `omega-release` environment when the release run asks.
4. Rotate the exposed Make webhook (`omega-one/security/MAKE_WEBHOOK_ROTATION.md`); enable Secret scanning and Push protection.
5. Check sharing on the two Drive files referenced in `ops/project2*`.
6. After the first verified YouTube ID, set `OMEGA_AUTO_REPLENISH=true`.

## Decisions and findings

- 2026-12-01: Mandate section 7 opportunity scores were added as uncalibrated priors. Batch 24 ranges 72.8 to 84.0, so nothing reaches the proposed 85 threshold. Items stay eligible, with the highest score first within each channel, until analytics allow calibration.
- 2026-12-01: Word-level synchronized subtitles are not generated yet; captions are scene-level, timed to the narration. This is a known gap against mandate section 6, item 13.
- 2026-12-01: The duplicate check replaced 2 drafts (break-even; nominal versus effective interest).

## Autonomous editorial (editorial-v1)

Engine, evidence and gated workflow jobs are built. The initial batch result is 41 AUTO_PASS and 2 ESCALATE (`omega-one/policy/EDITORIAL_EVALUATION_2026-12-01.md`). **INACTIVE** until the owner sets `OMEGA_AUTO_EDITORIAL` to the policy token shown in that report.

## Next action

Release request `O-20261202-001` (24 videos, validated offline against the live ledgers) is committed. It runs on the next ops push or cron once `OMEGA_OPS_ENABLED=true`, then waits for the owner's Approve click on `omega-release`. After that: R2 delivery, FIFO scheduling into free Buffer slots, then confirmation of YouTube IDs. The first confirmed ID is live cycle 1 of 5.
