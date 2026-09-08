# CIMOS Self-Healing 15-Channel Fleet Design

**Date:** 2026-09-08
**Status:** APPROVED

## Objective
Make all 15 DAAS channels independently productive so one bad seed, renderer failure, provider credential context, or channel outage cannot block the remaining fleet. Preserve strict VNext/FINAL AV/compliance gates and the $0-first operating constraint.

## Governing rule
A failed method or channel is isolated; the fleet objective continues. Never weaken QA, compliance, idempotency, provider verification, or duplicate protection to recover throughput.

## Architecture

15 channel demands feed an inventory controller rather than a serial head-of-line queue. Eligible jobs are independently claimed with leases. Creative validation, render, FINAL AV QA, READY persistence, publishing, provider readback, and successor creation operate per content/channel state. Failures branch to bounded retry/quarantine/recovery rather than stopping the next eligible demand.

### Canonical flow
`CHANNEL -> INVENTORY_TARGET -> ELIGIBLE_JOB -> CLAIMED -> VALIDATED -> RENDERED -> FINAL_AV_QA_PASS -> READY -> SCHEDULED -> PROVIDER_VERIFIED -> PUBLIC -> SUCCESSOR_REQUIRED -> READY`

### Failure branch
`failure -> classify -> retry/regenerate/fallback/quarantine/channel-degraded -> release capacity -> continue other eligible channels`

## 1. Head-of-line isolation
- Claim selection must skip jobs that are already leased, quarantined, terminally failed, or channel-degraded.
- A deterministic seed-validation failure must release/reclassify the job immediately; it must not wait for the stale-claim watchdog.
- The next eligible channel is allowed to proceed in the same/next worker opportunity.
- Claim token + lease + attempt remain mandatory for idempotency.

## 2. Bounded fallback ladder
- L0 normal route.
- L1 retry same transient operation.
- L2 regenerate creative/seed for deterministic creative rejection.
- L3 use an alternate safe creative pattern while preserving channel DNA.
- L4 use an alternate authorized render execution path for infrastructure failure.
- L5 quarantine the content and create a replacement demand.
- L6 mark repeatedly failing channel `CHANNEL_DEGRADED` and remove it temporarily from normal selection.
- L7 continue the remaining fleet.
- L8 escalate to human only for credential/re-consent, legal, financial, or unavailable provider authority.

Bounded default: maximum 3 content attempts before quarantine. Infrastructure retries use classified retryability and must not create duplicate provider uploads.

## 3. Compliance false-positive repair
Compliance remains fail-closed, but avoidance/negation language is normalized before blocked-cue evaluation. Phrases such as `no flashy logo`, `avoid any logo`, `without visible trademarks`, and equivalent unambiguous avoidance wording must not themselves trigger an IP violation. Positive requests for brands, logos, protected characters, or real-person likeness remain blocked.

Tests must prove both sides: avoidance passes; actual protected-IP requests fail.

## 4. Channel-aware provider registry
Create one canonical channel registry consumed by upload, readback, PUBLIC verification, analytics, and replenishment. Each `channel_key` resolves to the same provider/channel identity throughout the lifecycle. No generic credential may verify a private/scheduled object belonging to another channel.

Registry must cover all 15 DAAS channels and may include Signal separately without changing the 15-channel acceptance count.

## 5. State-driven successor generation
A successor is created from provider truth, not Make execution success. `PUBLIC + provider_verified` transitions the channel to `SUCCESSOR_REQUIRED`; replenishment then creates an idempotent successor demand. Repeated polling must not create duplicate successors.

## 6. Inventory controller
Per channel:
- hard minimum: 1 certified READY successor ahead when operationally possible;
- target: 2 certified READY successors;
- production priority: channels below minimum first, then channels below target, then performance/economic priority.

A channel already at target must not consume scarce production capacity ahead of an empty healthy channel.

## 7. Circuit breaker
Track consecutive classified infrastructure/provider failures per channel. At 3 consecutive qualifying failures, transition to `CHANNEL_DEGRADED`, stop normal capacity consumption for that channel, and continue the other channels. A successful health probe/provider verification resets the counter and returns the channel to ACTIVE. Content-quality rejection alone does not mark the provider/channel unhealthy.

## 8. Eight PT operating windows
Primary production/publish orchestration target is eight Pacific-time windows per 24 hours: 00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00 America/Los_Angeles. Provider `publishAt` remains independently controlled. Event-driven callbacks remain event-driven. Recovery checks should be minimized for Make Free credit efficiency.

Before a window: inventory shortage detection and production priority. At a publish window: consume only certified eligible READY items. After provider state changes: verify and replenish.

## 9. Evidence and success semantics
Keep distinct:
- EXECUTION_SUCCESS: workflow ran.
- PROVIDER_SUCCESS: provider accepted/read back expected state.
- BUSINESS_SUCCESS: public output/performance/revenue objective achieved.

Green automation runs with no public/provider state transition do not count as fleet publishing success.

## 10. Acceptance
Do not declare `15/15 CONSISTENT` until every channel completes two consecutive autonomous provider-backed cycles:
`Publish A -> provider verify -> successor B -> render/QA -> Publish B -> provider verify -> successor C`

Fleet acceptance therefore requires at least 30 fresh successful provider-backed publish cycles across the 15 channels, plus a fault-injection test proving one bad seed does not block unrelated channels.

## Safety/invariants
- 1080x1920 vertical.
- duration 50-60 seconds for current Shorts contract.
- FINAL_AV_QA_PASS required.
- VNext mandatory gates remain required.
- Provider ID/idempotency checks remain required.
- No duplicate upload during retries.
- No QA/compliance weakening as fallback.
- $0-first: avoid wasteful polling and duplicated Make scenario fleets.
