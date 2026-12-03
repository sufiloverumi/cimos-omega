# Owner dependency audit (2026-12-03)

Goal: zero routine owner intervention. Classes: **A** fully automatable · **B** automatable after a one-time policy
authorization · **C** automatable after a one-time authentication or configuration · **D** a human is required
(security, compliance, platform or financial restriction).

| # | Owner touchpoint | Class | Root cause | Permanent solution (existing infrastructure) | Status / evidence |
|---|---|---|---|---|---|
| 1 | Pre-release review of 1 in 3 finance (tier C) videos | B | editorial-v1 holds a random tier-C sample for a human, even when every check passed | **editorial-v2**: identical checks and identical escalation verdicts; tier-C samples move to the automated post-publication audit; v1 holds are re-checked under v2 | Built (PR "editorial-v2"); test proves identical verdicts for all jobs and no pre-release holds. **Activates when the owner sets the v2 token** |
| 2 | Release approvals for videos that failed a check (ESCALATE) | D | A factual, compliance or disclosure finding needs human judgement | Kept by design: escalations only, targeted (see `escalation_triggers` in editorial_policy_v2.json) | Active |
| 3 | Metadata-only fixes (e.g. missing "Education only") | A | Disclosure missing in a script before render | Prevented upstream: the batch build runs editorial evaluation with AUTO_CORRECT before render; a human release can append an allowlisted disclosure (#118) | Done (batch 30 passed pre-render) |
| 4 | Script approval before render | A | Batch 24 was owner-approved | No pre-render gate exists; editorial-v1/v2 screens every render | Done (batch 30 rendered without owner input) |
| 5 | Script writing and replenishment | A | Inventory ran low | Operator writes a 24-script batch when fewer than 12 scripts are left; render replenishment enforces budget and reserve caps (OMEGA_AUTO_REPLENISH=true) | Done (batch 30, 15 renders on 2026-12-02 without owner input) |
| 6 | Scheduling into slots, FIFO, no flooding | A | n/a | Ops cycle books only verified free Buffer slots, oldest approved first, never past slots | Done |
| 7 | Publication verification | A | n/a | Ops cycle reconciles Buffer and records YouTube IDs | Done (4 IDs verified, 0 overdue) |
| 8 | Starting cycles when GitHub's cron does not fire | A (D for the root cause) | GitHub does not deliver `schedule` events to this repository (none since 2026-09-28; owner touch did not help) | Claude scheduled task "OMEGA ONE ops heartbeat" every 3 h (acts only if no ops run in 150 min) + twice-daily operator. Root cause: GitHub Support ticket (text in CRON_RECOVERY.md) | Fallback active; ticket optional |
| 9 | Held cross-channel duplicate (LLC video on Business and Money Systems) | A | Rule said "a named human decides" | `auto_resolve_duplicates`: keep the live/queued copy, retire the held duplicate in the ledger, provider untouched, file still blocked from reuse | Built (PR "editorial-v2"); dry run on the live ledger retires exactly the Money Systems copy |
| 10 | Public analytics (views, likes, 24h/72h/7d) | A | No access path | Public channel RSS every cycle, honest milestones (#120, #121) | Done (6/6 feeds) |
| 11 | Retention, CTR, subscribers, revenue analytics | C | All YouTube OAuth refresh tokens `invalid_grant` since 2026-09-21 | One-time re-authorization; publish the Google OAuth app to Production so tokens stop expiring | Optional; deferred until public views justify it |
| 12 | Operational status questions | A | Status lived in many files | `omega-ledger/REPORT.md` rebuilt on every ledger push (#122) | Done |
| 13 | "NEXT / PROCEED" prompts | A | No persistent execution | Operator (twice daily) + heartbeat (every 3 h) scheduled tasks | Done |
| 14 | Notifications | A | — | Operator notifies only on noteworthy results; heartbeat sends none | Done |
| 15 | Legacy recovered Buffer drafts (7 HD videos, about 62 s, no source package) | B | Pre-OMEGA drafts: they exceed the 50–60 s gate and have no sources, so editorial checks cannot verify them | One-time decision: **retire** (recommended: they cannot pass automated verification) or keep for manual review | Awaiting the owner decision |
| 16 | Variables, secrets, security settings, webhook rotation | C | Owner-only by GitHub design | Done once on 2026-12-02 | Done |
| 17 | New spending, paid services, plan upgrades | D | Financial authority | Owner only; $10/month ceiling; none needed so far | By design |
| 18 | Protected Make scenario 6980794 | D | Owner protection | Read-only forever | By design |
| 19 | YouTube Partner Program application, AdSense, payout tax forms | D | Platform: only the channel owner can accept terms | Claude tracks thresholds and notifies when a channel qualifies | When eligible |

## Final activation package (one sitting, about 5 minutes)
1. **editorial-v2:** after the editorial-v2 PR is merged, set repository variable `OMEGA_AUTO_EDITORIAL` to
   `v2:fbec29816dd0` (https://github.com/sufiloverumi/cimos-omega/settings/variables/actions). This ends routine
   finance release approvals. To revert, set `v1:eeb6d2e42fe4` again.
2. **Legacy drafts:** reply "retire legacy drafts" (recommended) or "keep legacy drafts".
3. *Optional:* GitHub Support ticket (CRON_RECOVERY.md); YouTube OAuth re-authorization (item 11).

After that, owner involvement is limited to genuine exceptions: escalated content, spending, platform terms and
security incidents.
