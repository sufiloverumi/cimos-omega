# DAAS-Facts Monetization Lab Closed-Loop Design

## Goal
Close the DAAS-Facts pilot loop from provider-verified YouTube publication through measured analytics, classification, learning, and automatic influence on subsequent production selection.

## Scope
This design applies only to DAAS-Facts. It does not expand publishing to the remaining 14 channels.

## Existing proven components
- Monetization opportunity gate with PRODUCE/BACKLOG_TEST/REJECT decisions.
- Script originality and novelty gating.
- CIMOS QUALITY VNext, Typography V2, measured A/V QA V2, source/rights QA.
- Native YouTube upload and provider readback verification.
- Durable provider ledger and autonomous published-state ledger.
- Performance classification and monetization learning decision functions.

## Missing link
Real YouTube Analytics data is not automatically fed into the performance classifier and learning decision engine, and learning output is not yet used to suppress or favor future jobs.

## Architecture
1. `youtube_analytics.py` refreshes OAuth, queries YouTube Analytics `reports.query`, normalizes metric headers/rows, and fail-closes on missing/unsupported data.
2. `monetization_lab_loop.py` combines provider-ledger identity, analytics snapshots, performance classification, opportunity/novelty scores, and learning decisions into durable evidence.
3. `ops/monetization_lab/DAAS-FACTS/*.json` stores per-video snapshots and latest learning disposition.
4. `ops/monetization_lab/DAAS-FACTS/learning_state.json` stores topic/angle suppression and promotion signals.
5. `daas_facts_autopilot.select_next_job()` consumes learning state: suppress jobs similar to mature loser patterns and favor new angles after winners without bypassing the monetization gate.
6. `.github/workflows/daas-facts-monetization-lab.yml` runs on a schedule and manual dispatch, reads provider-ledger videos, collects available analytics, writes evidence, and commits state back to the feature/main branch only after successful validation.

## Measurement policy
Target checkpoints: approximately 1h, 24h, 72h, and 7d after publish. YouTube Analytics data can lag; a missing row is `INSUFFICIENT_DATA`, never zero and never a loser.

Metrics for user-activity classification:
- `views`
- `averageViewDuration`
- `subscribersGained` where supported for the filtered video report

The collector uses the current YouTube Analytics API v2 endpoint and the `yt-analytics.readonly` OAuth scope. Existing upload/read OAuth credentials remain reused only if the refresh token has that scope; otherwise the workflow fails closed with `ANALYTICS_SCOPE_REQUIRED` and does not fabricate metrics.

## Learning rules
Existing rules remain authoritative:
- WINNER + opportunity >=85 + novelty >=0.85 -> `PROMOTE_LONGFORM`
- WINNER + novelty >=0.75 -> `EXPAND_NEW_ANGLE`
- LOSER -> `SUPPRESS_SIMILAR`
- Otherwise -> `HOLD`

## Production influence
- `SUPPRESS_SIMILAR`: skip candidate jobs whose normalized topic or editorial angle matches a suppressed signature.
- `EXPAND_NEW_ANGLE`: do not repeat the winning angle; prefer distinct queued angles.
- `PROMOTE_LONGFORM`: record a long-form candidate signal but do not publish long-form automatically in this phase.
- No learning signal may override Monetization Gate, originality, rights, VNext, Typography, or A/V QA.

## Safety and correctness
- Missing analytics is never converted to zero.
- Channel identity must match exact DAAS-Facts channel ID.
- Video identity must come from the provider ledger.
- Evidence writes are deterministic and idempotent.
- Provider and learning state collisions fail closed.
- Monetization/YPP status is not inferred from views alone.

## Success criteria
- Unit tests prove Analytics response normalization, missing-data handling, checkpoint selection, durable learning state, and queue suppression/preference.
- Full repo test suite passes.
- GitHub workflow can validate current credentials and either collect real DAAS-Facts analytics or return the explicit authorization blocker.
- Once valid Analytics authorization exists, a real provider-verified DAAS-Facts video receives durable measured evidence and a learning decision.