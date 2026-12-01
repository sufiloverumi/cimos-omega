# Policy-based editorial approval: design (P1, NOT ACTIVE)

Status: **design only.** Nothing here changes the current gate. Every release still requires a named human approver in the `release`/`release_batch` request and the owner's Approve click on the `omega-release` environment. A trial needs explicit management authorization **and** at least one verified live publication first.

## Problem

Human review of every rendered video is the slowest step. At 12 videos a day, per-video review of finished media will not keep up. Most of the editorial risk sits in the **script and its sources**, which are fixed before rendering. The rendered video adds narration, visuals and technical-quality risk, which can largely be measured automatically.

## Proposal: approve scripts once, then verify the render matches

1. **Consolidated script approval (human).** A reviewer approves a batch's scripts and sources in one sitting, using the generated review package (see `omega-one/batch-24-2026-12-01/SCRIPT_REVIEW_PACKAGE.md`). The approval record stores, per content ID: approver, timestamp, and the **script hash** (`job_spec.script_hash`).
2. **Hash binding (automatic).** At release time, the job's current script hash must equal the approved hash, and the rendered media's `produce_one` record must cite the same hash. Any edit to the script, even one word, voids the approval.
3. **Automated media checks (automatic, already built).** The render pipeline's existing technical QA (duration 50–60 s, 1080×1920 H.264/AAC, audio level and silence, black and frozen frames). Caption-to-narration sync is not yet measured automatically and would need to be added before a trial. Any failure blocks release.
4. **Risk tiers (automatic routing).**
   - Tier A — DAAS-Facts, DAAS-Tech, DAAS-Luxury: script approval + passing media QA is sufficient.
   - Tier B — DAAS-Business: as Tier A, plus a human 10-second spot check of the first video of each batch per channel.
   - Tier C — **DAAS-Finance and The Money Systems (stricter):** every finished video still gets a human watch before release, until 30 consecutive Tier C videos pass with no correction. Even then, keep a 1-in-3 random spot check. Scripts must keep the "education, not advice" line and must not promise returns.
5. **Random spot checks (human, sampled).** 1 in 5 Tier A/B releases, chosen by a seeded random draw recorded in the publish ledger, so the sample cannot be cherry-picked.
6. **Escalation.** Any viewer report, factual correction, platform warning or failed spot check suspends the policy for that channel. The channel returns to full per-video human review until the owner re-enables it.

## What stays human, always

- Approving scripts and sources (step 1); no AI-named approver is accepted (`ops_request` already refuses them).
- The owner's environment Approve click for each release run.
- Tier C per-video review until the evidence threshold is met.
- Re-enabling a suspended channel.

## Measures for the trial (to decide whether it works)

Corrections per 100 published videos by tier, spot-check failure rate, review minutes per video, and time from render to publish. Compare a 2-week trial against the current fully manual baseline before any wider rollout.

## Engineering needed when authorized (not built yet)

- `script_approvals` section in the publish ledger: `{content_id: {script_sha256, approved_by, approved_at}}`, written by a new `approve_scripts` ops action that sits behind the same `omega-release` gate.
- `release_batch` check: refuse when the job's script hash differs from the approved hash, or when a Tier C item lacks a per-video approval.
- Seeded spot-check selection recorded in the ledger.
