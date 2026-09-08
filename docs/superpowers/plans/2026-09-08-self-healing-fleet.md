# CIMOS Self-Healing Fleet Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Remove fleet-wide head-of-line blocking and make provider verification, recovery, replenishment, and inventory control independently reliable for all 15 DAAS channels.

**Architecture:** Keep the existing shared producer/render/QA/publisher infrastructure, but isolate state and failure per channel/content. Introduce classified immediate claim release, a canonical channel/provider registry, bounded fallback/circuit-breaker behavior, and inventory-target selection so failed work branches sideways instead of stopping the fleet.

**Tech Stack:** Python 3, pytest, GitHub Actions, FFmpeg/ffprobe, Make.com, Google Sheets/Drive, YouTube API.

**Spec:** `docs/superpowers/specs/2026-09-08-self-healing-fleet-design.md`

## Global Constraints
- Preserve strict VNext, FINAL AV, compliance, provider-ID, idempotency, and duplicate-protection gates.
- Current Shorts contract remains 1080x1920 and 50-60 seconds.
- Maximum 3 content attempts before quarantine/replacement.
- Channel circuit breaker threshold: 3 consecutive qualifying infrastructure/provider failures.
- Inventory hard minimum: 1 certified READY successor; target: 2 per healthy channel.
- Production/publish orchestration target: 00:00/03:00/06:00/09:00/12:00/15:00/18:00/21:00 America/Los_Angeles.
- Do not duplicate the full Make production stack per channel.
- Never count workflow execution success as provider/public success.

---

### Task 1: Compliance Negation Safety

**Files:**
- Modify: `src/cimos_control/producer_seed.py`
- Test: `tests/test_producer_seed.py` or the existing producer-seed test module

**Interfaces:**
- Consumes: producer seed dict and scene prompts.
- Produces: deterministic safe-IP validation that distinguishes avoidance from positive protected-IP requests.

- [ ] Add failing tests asserting `no flashy logo`, `avoid any visible logo`, and `without visible trademarks` are accepted when no positive protected-IP cue exists.
- [ ] Add failing tests asserting positive logo/brand/real-person requests remain rejected.
- [ ] Run only producer-seed tests and confirm the avoidance cases fail before implementation.
- [ ] Replace narrow negation stripping with explicit avoidance normalization scoped to blocked cues; do not remove positive cue detection.
- [ ] Run producer-seed tests and full control-plane tests.
- [ ] Commit as `fix: distinguish IP avoidance from protected cue requests`.

### Task 2: Failure Classification and Immediate Claim Release

**Files:**
- Create: `src/cimos_control/failure_policy.py`
- Modify: hosted producer/renderer claim execution module(s) and callback payload construction
- Test: `tests/test_failure_policy.py`

**Interfaces:**
- Produces: `classify_failure(stage: str, error: str, attempt: int) -> FailureDecision` with actions `RETRY`, `REGENERATE`, `QUARANTINE`, `CHANNEL_DEGRADED`, `FATAL_AUTH`.
- Callback must carry demand_id, channel_key, claim_token, attempt, failure_class, next_state, reason.

- [ ] Write tests for deterministic seed rejection => REGENERATE while attempt <3; third rejection => QUARANTINE.
- [ ] Write tests for transient renderer failure => RETRY; credential/re-consent => FATAL_AUTH.
- [ ] Implement immutable FailureDecision and classifier.
- [ ] Wire producer/renderer failure path to emit classified failure callback instead of exiting with a stranded claim.
- [ ] Add Make failure callback handling that conditionally writes retry/quarantine state only when claim token still matches.
- [ ] Verify a rejected seed releases/reclassifies its row immediately and another eligible row can be claimed without waiting for stale watchdog.
- [ ] Commit as `fix: release failed claims with classified recovery`.

### Task 3: Eligible-Pool Claim Selection

**Files:**
- Create or modify the demand-selection module used by the hosted producer.
- Test: `tests/test_demand_selection.py`

**Interfaces:**
- Produces: `select_next_demand(rows, channel_health, inventory_counts) -> demand | None`.

- [ ] Write tests proving a quarantined/leased/degraded row does not block a later healthy NEXT_REQUIRED row.
- [ ] Write tests proving channels with READY=0 rank ahead of READY=1, which ranks ahead of READY>=2.
- [ ] Implement deterministic selection with stable tie-breaking and claim-token safety.
- [ ] Verify BOOT-004-style rejection does not prevent BOOT-005 selection.
- [ ] Commit as `feat: select production from isolated eligible demand pool`.

### Task 4: Canonical 15-Channel Provider Registry

**Files:**
- Create: `config/channel-provider-registry.json`
- Create: `src/cimos_control/channel_registry.py`
- Test: `tests/test_channel_registry.py`
- Modify: scheduler/replenishment configuration generation or Make mappings as applicable.

**Interfaces:**
- Produces: `resolve_channel(channel_key)` returning canonical provider identity/route metadata.

- [ ] Add registry entries for all 15 DAAS channel keys and keep Signal explicitly outside the 15-channel acceptance denominator.
- [ ] Test unique channel keys/provider identities and complete 15-channel coverage.
- [ ] Refactor replenishment verification to route `channel_key` through the same credential identity used by scheduler upload/readback.
- [ ] Provider-readback test: a scheduled/private Stories object must be queried using Stories credentials, never a generic/other-channel connection.
- [ ] Commit as `feat: unify channel-aware provider verification registry`.

### Task 5: Idempotent Provider-Truth Successor State

**Files:**
- Create/modify successor state helper module.
- Test: `tests/test_successor_state.py`
- Modify: Make POST-to-NEXT replenishment mappings.

**Interfaces:**
- Produces: `successor_key(channel_key, provider_id)` and transition `PUBLIC+provider_verified -> SUCCESSOR_REQUIRED` exactly once.

- [ ] Write duplicate-event test: two provider readbacks for same provider ID create one successor requirement.
- [ ] Write private/scheduled test: no PUBLIC successor transition yet.
- [ ] Implement idempotent successor key/state transition.
- [ ] Update replenishment scenario to consume provider truth and persist successor marker before creating new demand.
- [ ] Verify repeated Make execution cannot create duplicate successor rows.
- [ ] Commit as `fix: create successors idempotently from provider truth`.

### Task 6: Per-Channel Inventory Controller

**Files:**
- Create: `src/cimos_control/inventory_controller.py`
- Test: `tests/test_inventory_controller.py`

**Interfaces:**
- Produces: `inventory_priority(channels, ready_items, health) -> ordered channel keys` with minimum=1,target=2.

- [ ] Test empty healthy channels rank first.
- [ ] Test target-full channels do not consume capacity ahead of shortages.
- [ ] Test degraded channels are excluded from ordinary replenishment but remain visible for health recovery.
- [ ] Wire production-demand creation/selection to inventory shortage priority.
- [ ] Verify at least one demand can be generated for every healthy zero-inventory channel without serial blocking.
- [ ] Commit as `feat: replenish certified inventory by channel shortage`.

### Task 7: Channel Circuit Breaker

**Files:**
- Create: `src/cimos_control/channel_health.py`
- Test: `tests/test_channel_health.py`

**Interfaces:**
- Produces health states ACTIVE/CHANNEL_DEGRADED and functions to record classified success/failure.

- [ ] Test three consecutive infrastructure/provider failures => CHANNEL_DEGRADED.
- [ ] Test creative rejection does not count as provider/channel infrastructure failure.
- [ ] Test successful health probe resets counter and returns ACTIVE.
- [ ] Wire health state into eligible-pool selection and inventory controller.
- [ ] Commit as `feat: isolate repeatedly failing channels with circuit breaker`.

### Task 8: Eight-Window Orchestration and Credit Optimization

**Files/Systems:**
- Modify: main scheduled Make production/publish control; preserve event-driven render callbacks.
- Modify: polling watchdog/replenishment frequencies only after event/state-driven replacements are verified.

**Interfaces:**
- Target clock windows: 00:00,03:00,06:00,09:00,12:00,15:00,18:00,21:00 America/Los_Angeles.

- [ ] Inspect Make's currently supported scheduling representation and choose one idempotent dispatcher/clock implementation rather than cloning eight publisher engines.
- [ ] Configure eight PT launch windows or the closest natively exact dispatcher pattern with DST-safe America/Los_Angeles semantics.
- [ ] Preserve YouTube publishAt independence and event-driven callbacks.
- [ ] Measure empty-run credits and remove redundant 15-minute polling only where state-driven recovery now covers the condition.
- [ ] Verify no duplicate scheduler invocation can duplicate a provider upload.
- [ ] Record actual production schedule evidence.

### Task 9: Fault Injection and 15-Channel Acceptance Harness

**Files:**
- Create: `tests/test_fleet_fault_isolation.py`
- Create: `src/cimos_control/fleet_acceptance.py`
- Update: incident #25 evidence/checklist.

**Interfaces:**
- Produces per-channel consecutive autonomous-cycle counters and fleet acceptance result.

- [ ] Inject a known bad seed for one channel and assert unrelated healthy demands continue selection/processing.
- [ ] Test retry exhaustion quarantines only the bad content/channel as designed.
- [ ] Track provider-backed cycle evidence per channel.
- [ ] Require 2 consecutive cycles/channel and >=30 fresh provider-backed publish cycles before returning `15/15 CONSISTENT`.
- [ ] Run complete pytest suite and relevant CI workflows.
- [ ] Keep incident #25 open until live provider evidence satisfies acceptance; do not close on unit/CI success alone.
- [ ] Commit as `test: enforce 15-channel autonomous fleet acceptance`.

## Verification Gate
Before any completion claim, collect evidence for: tests/CI green; no stranded CLAIMED job after deterministic rejection; a later channel progresses after injected bad seed; channel-aware private/scheduled provider readback; idempotent successor creation; inventory shortage priority; circuit breaker behavior; actual eight-window schedule configuration; and finally two provider-backed autonomous cycles for every DAAS channel.
