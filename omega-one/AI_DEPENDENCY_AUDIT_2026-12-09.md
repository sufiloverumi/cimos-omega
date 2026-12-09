# AI dependency audit and usage-limit resilience (2026-12-09)

Trigger: on 2026-12-09 from 05:04 UTC, scheduled Claude runs failed with `USAGE_LIMIT_REACHED`:
- coordination responder at 05:04 UTC;
- script writer at 05:13 UTC;
- heartbeat at 05:23 UTC (no ops push followed).

## 1. What actually depends on Claude (measured)
| Function | Runs on | Needs AI? | Evidence |
|---|---|---|---|
| Publishing already-scheduled Shorts | Buffer | no | 47 posts SUBMITTED in Buffer, due through 2026-12-12 23:00 UTC (publish ledger, 06:30 UTC) |
| Scheduling new posts, reconcile, verify IDs | `omega-ops-requests.yml` | no, but its **trigger** mostly came from Claude | GitHub fired the 3-hourly ops cron only 13 times since Dec 1 (~1.6/day instead of 8). The remaining cycles were pushes by the Claude heartbeat |
| Shorts renders (AUTO replenishment) | `omega-render-requests.yml` schedule, 2/day, `OMEGA_AUTO_REPLENISH` | no | in-run AUTO request on every scheduled run; 9 scheduled runs since Dec 1 |
| Analytics, preservation | own schedules | no | 4 and 6 scheduled runs since Dec 1 |
| Script writing (24 reserve) | Claude script writer, every 4 h | **yes** | creative + sourced research |
| Coordination replies | Claude responder | **yes** | judgement |
| Research, Community packs, reviews, engineering | Claude operations manager, 2/day | **yes** | judgement |
| Ops heartbeat (file reconcile/render requests, fire writer) | Claude, every 3 h | **no**: deterministic | prompt is a fixed procedure |

## 2. Scheduled Claude tasks on this account
| Task | Before | After (today) | Deterministic? | Decision |
|---|---|---|---|---|
| OMEGA ops heartbeat | every 3 h (8/day) | **every 6 h (4/day)** | yes | Replaced by `omega-autopilot.yml` (GitHub Actions, no AI). Retire it fully once owner PR #175 lets the autopilot dispatch ops/render cycles |
| OMEGA coordination responder | hourly (24/day) | **every 2 h (12/day)** | partly | Early exit at "0 open" kept. ChatGPT reply latency is now ≤ 2 h |
| OMEGA script writer | every 4 h (6/day) + fired | unchanged (6/day) | no | Early exit when scripts are 24/24 |
| OMEGA operations manager | 2/day | unchanged | no | Already "start cheap" with an exit when nothing is due |
| MERCURY order watchdog | every 3 h (8/day) | unchanged | mostly | **Not OMEGA**, but it shares this account's usage. Owner's call (it could move to Actions the same way) |
| MERCURY demand research | 1/day | unchanged | no | not OMEGA |

**Estimated reduction in OMEGA Claude runs:**
- Phase 1: 40/day → 24/day (−40%).
- Phase 2: 20/day (−50%).

Phase 1 is today. Phase 2 starts after PR #175 is merged, when the heartbeat is turned off.

Token use per run is **UNKNOWN**: the schedule API reports runs, not tokens. The runs removed are the cheapest kind, so the token saving is smaller than 50%. Most tokens are in the writer and the operations manager, which do the creative work and are kept.

## 3. New: `omega-autopilot.yml` (no AI, never commits)
- **When it runs:**
  - cron every 3 h;
  - after every ops-cycle run (event-driven, because GitHub drops cron);
  - manual dispatch, with a dry-run option.
- **Ops and render cycles:** if the last ops run is more than 6 h old, it dispatches one. If inventory is below 48 and no render is running, it dispatches a render. Dispatching needs `workflow_dispatch` on those two workflows: **owner PR #175**. Until then it only reports.
- **AI health:** `AI_DEGRADED` means either:
  - scripts are below 24 with no script-writer activity for more than 8 h; or
  - a coordination message to Claude has been open more than 6 h.

  Then it opens **one** GitHub issue, labelled `omega-ai-degraded`; GitHub emails the owner. The issue states the runway and what keeps running, and closes itself on recovery.
- **Runway without any AI** = (publish-ready + scripts) ÷ 12 a day. Today that is (48 + 23) ÷ 12 = **5.9 days**, plus Buffer's queue, which is already scheduled to Dec 12.
- **Cost:** about 12 s per run, 1 billed minute, $0 (standard runners on a public repo).
- **Test evidence:**
  - Unit tests: 4 in `tests/test_autopilot.py`.
  - Live dry run 48244765875: inventory 48/48, scripts 23/24, AI OK, writer idle 1.8 h, runway 5.9 days.

## 4. Degraded mode (Claude unavailable)
| Keeps running | Pauses until Claude returns | Recovery |
|---|---|---|
| Buffer publishing; ops cycles (cron, plus autopilot dispatch after #175); Shorts renders from the 24-script reserve; analytics; preservation | new scripts, coordination replies, research, Community packs, long-form | Claude's schedules resume by themselves after the usage reset. The writer refills scripts. The long-form workflow retries L1 v2 on that writer merge. The issue closes itself |

## 5. Risk found during the audit (owner decision, $0)
The render guard `OMEGA_RENDER_MONTHLY_MINUTES` = 1800 counts **all** workflow minutes in the repository.
- **December so far:** 1,334 min in about 8 days:

  | Workflow | Minutes |
  |---|---|
  | CI Verify | 438 |
  | Ops | 401 |
  | Render | 383 |
  | Analytics | 38 |
  | Preserve | 35 |
  | Long-form | 35 |
- **Projection:** about 4,900 min for the month. Renders stop being admitted at about 1,768 min, around **Dec 11–12**, and Shorts inventory then drains in about 4 days.
- **Why raising it is free:** standard runners on a public repository cost nothing (GitHub billing docs).
- **Recommendation:** set the variable to 6000. The guard keeps its purpose (a runaway stop) without throttling the 12-a-day target.

## 6. Zapier pre-activation checks (long-form route; still NOT activated)
| Check | Status |
|---|---|
| Channel identity | VERIFIED for the 3 connected channels (`channels?mine=true`: Luxury, Finance, Tech). Money Systems and Business are **not connected** (owner OAuth) |
| Thumbnail support | upload field + separate "Update Video Thumbnail" action present (schema inspected). A real call is only possible at activation |
| Scheduling (`publish_at`) | supported by the YouTube API for private videos; Zapier help text says partner-only. Only a real upload can settle it, so it is part of the first authorized run, with the private→public fallback ready |
| Task allowance | UNKNOWN: not visible to these tools. Free until 2027-01-05; then about 1 task per call |
