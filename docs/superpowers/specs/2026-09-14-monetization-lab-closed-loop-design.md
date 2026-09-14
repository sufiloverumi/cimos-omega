# DAAS-Facts Monetization Lab Closed-Loop Design

## Purpose
Close the DAAS-Facts pilot loop so measured YouTube performance automatically informs future production decisions without weakening any existing quality, originality, rights, or provider-verification gate.

## Scope
This design applies only to DAAS-Facts until proven in production. It does not expand to the remaining fleet.

## Existing enforced gates
- Monetization opportunity score: >=85 PRODUCE, 75-84 BACKLOG_TEST, <75 REJECT.
- Originality and duplicate blocking.
- CIMOS QUALITY VNext.
- Typography V2.
- Measured A/V QA V2.
- Source/rights QA.
- Exact-channel native YouTube publishing.
- Provider readback and idempotency ledger.

## New closed-loop architecture
1. Discover published DAAS-Facts items from durable provider/autopilot state.
2. Refresh Google OAuth using the existing YouTube client credentials and DAAS-Facts refresh token.
3. Query YouTube Analytics for each published video at maturity checkpoints: 1h, 24h, 72h, and 7d.
4. Persist immutable/durable analytics snapshots keyed by content_id + video_id + checkpoint.
5. Convert measured analytics into `PerformanceSnapshot` and classify WINNER / NEUTRAL / LOSER / INSUFFICIENT_DATA.
6. Feed classification plus original monetization/novelty evidence into `decide_learning`.
7. Persist a learning decision per content item.
8. Feed only mature learning evidence into future topic/angle selection: winners may expand a distinct angle or promote long-form; losers suppress materially similar topics/angles; neutral items remain eligible but are not promoted.
9. Fail closed on missing/invalid analytics authorization, wrong channel, mismatched provider IDs, impossible metrics, or missing provenance. Missing analytics must never be converted to zero performance.

## OAuth and authorization
The existing refresh token currently supports YouTube upload/read operations. Analytics ingestion requires authorization for the YouTube Analytics read scope. The workflow must detect insufficient scope and stop with an explicit `ANALYTICS_AUTH_REQUIRED` result rather than fabricating or silently substituting public view counts.

## Metrics
Minimum measured metrics per checkpoint:
- views
- averageViewDuration
- subscribersGained when available

Optional metrics may be added later, but classification must stay deterministic and test-covered.

## Persistence
Create durable repository state under `ops/monetization_lab/DAAS-FACTS/`:
- `analytics/<content_id>.json` for checkpoint history
- `learning/<content_id>.json` for latest classification/disposition
- `status.json` for control-plane health and last successful analytics run

Writes must be atomic/idempotent and must reject content/video identity collisions.

## Workflow
Add a scheduled/manual GitHub Actions workflow for DAAS-Facts analytics. It should run on a conservative cadence, process only known provider-verified published items, persist new checkpoints, evaluate learning decisions, and commit changed evidence back to the feature branch/main only after tests pass. It must not publish new media by itself.

## Producer feedback
The DAAS-Facts selector must consume learning evidence before choosing the next production job. It must:
- skip/suppress jobs materially similar to mature LOSER topics/angles;
- allow winner expansion only when the new angle remains distinct under existing originality thresholds;
- leave jobs unchanged when analytics are insufficient.

## YPP readiness
The first implementation should record only metrics that can be obtained authoritatively from current connected APIs. It must not claim monetization eligibility from incomplete data. A readiness record may report `UNKNOWN` for thresholds the API cannot prove.

## Success criteria
The Monetization Lab is considered closed-loop only when all of the following are verified:
- analytics OAuth succeeds for DAAS-Facts;
- at least one real provider-verified video yields a persisted measured checkpoint;
- the classifier consumes that real snapshot;
- a learning decision is persisted;
- future job selection reads that decision;
- missing analytics remains fail-closed;
- full repository tests pass;
- no existing QA/publish gate is weakened.

## Non-goals
- No 15-channel rollout.
- No automatic deletion/unlisting of existing videos.
- No fabricated YPP status.
- No Buffer/Make dependency for this loop.
