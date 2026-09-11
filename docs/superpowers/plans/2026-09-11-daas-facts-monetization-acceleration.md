# DAAS-Facts Monetization Acceleration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn DAAS-Facts from an upload pipeline into a measured monetization-growth loop that selects high-value original topics, blocks low-quality/repetitive production, and learns from post performance.

**Architecture:** Keep the proven DAAS-Facts autonomous production/publish cell, then add a monetization opportunity gate before production and an analytics feedback classifier after publication. Shorts remain discovery/subscriber tests; long-form opportunities are promoted from proven Short/topic demand rather than generated blindly.

**Tech Stack:** Python, GitHub Actions, existing CIMOS control modules, YouTube provider evidence/ledger, Google Sheets baseline analytics, pytest.

**Spec:** User-approved DAAS-Facts monetization strategy from 2026-09-11.

## Global Constraints

- Zero-budget/free tooling only.
- DAAS-Facts pilot first; do not roll this strategy to all 15 channels until verified.
- CIMOS_AV_QA_V2 and Typography V2 remain mandatory.
- Shorts target 50–60 seconds, 130–150 words, exactly 7 semantic beats, >=2 authoritative sources.
- Reject duplicate fingerprints and near-duplicate editorial angles.
- Never count workflow success as provider-verified publication.
- Every published item must feed Measure → Learn → Optimize.
- Do not mass-delete legacy videos; classify KEEP / IMPROVE / UNLIST / REPLACE.

---

### Task 1: Monetization Opportunity Gate

**Files:**
- Create: `src/cimos_control/monetization_gate.py`
- Create: `tests/test_monetization_gate.py`

**Interfaces:**
- Produces: `OpportunityEvidence`, `OpportunityDecision`, `score_opportunity(evidence)`.
- Score weights: demand 25, hook 20, utility 15, novelty 15, source authority 10, visual potential 10, channel fit 5.
- Decision: `<75 REJECT`, `75–84 BACKLOG_TEST`, `>=85 PRODUCE`.

- [ ] Write failing tests for thresholds, bounds, missing evidence and score components.
- [ ] Run targeted tests and verify RED.
- [ ] Implement immutable evidence/decision types and deterministic scoring.
- [ ] Run targeted tests and verify GREEN.
- [ ] Commit.

### Task 2: Performance Feedback Classifier

**Files:**
- Create: `src/cimos_control/performance_feedback.py`
- Create: `tests/test_performance_feedback.py`

**Interfaces:**
- Consumes post snapshots at 1h/24h/72h/7d.
- Produces `WINNER`, `NEUTRAL`, `LOSER`, or `INSUFFICIENT_DATA` plus normalized evidence and recommended next action.
- Baseline reference: 639 views, 4,795 impressions, 0.69% CTR, 31-second AVD, 1.1808 watch hours from the pre-VNext Drive export through Sep 10.

- [ ] Write failing tests for incomplete snapshots and winner/neutral/loser classification.
- [ ] Verify RED.
- [ ] Implement classifier with explicit evidence and no fabricated missing metrics.
- [ ] Verify GREEN.
- [ ] Commit.

### Task 3: Learning State and Topic Suppression

**Files:**
- Create: `src/cimos_control/monetization_learning.py`
- Create: `tests/test_monetization_learning.py`

**Interfaces:**
- Consumes originality fingerprint, editorial angle, opportunity score, performance classification.
- Produces durable topic/angle disposition: `EXPAND_NEW_ANGLE`, `HOLD`, `SUPPRESS_SIMILAR`, `PROMOTE_LONGFORM`.
- Never requests verbatim or near-duplicate scripts.

- [ ] Write failing tests for winner expansion without duplication and loser suppression.
- [ ] Verify RED.
- [ ] Implement deterministic learning rules.
- [ ] Verify GREEN.
- [ ] Commit.

### Task 4: DAAS-Facts Production Integration

**Files:**
- Modify: `.github/workflows/daas-facts-autonomous-cell.yml`
- Modify/Create regression tests under `tests/`.

**Interfaces:**
- Production requires both VNext quality PASS and monetization gate `PRODUCE` for newly generated candidates.
- Existing explicitly staged stress/certification jobs remain test fixtures and are not silently discarded.
- Publish remains blocked unless measured A/V, Typography, provider and ledger gates pass.

- [ ] Add a failing workflow contract test requiring the monetization gate for generated production.
- [ ] Verify RED.
- [ ] Wire the gate into generated-candidate selection without weakening existing A/V/provider gates.
- [ ] Verify GREEN with full hosted suite.
- [ ] Commit.

### Task 5: Monetization Measurement Ledger

**Files:**
- Create: `ops/daas_facts_monetization_baseline.json`
- Create: `ops/daas_facts_monetization_state.json`
- Add tests validating schema and baseline provenance.

**Interfaces:**
- Baseline stores the Sep-10 Drive export aggregates and top-performing content IDs/titles.
- State stores only observed provider/analytics values; missing metrics remain null, never zero-filled.

- [ ] Write failing schema/provenance tests.
- [ ] Verify RED.
- [ ] Add baseline/state files.
- [ ] Verify GREEN.
- [ ] Commit.

### Task 6: YPP Readiness and Legacy Audit Queue

**Files:**
- Create: `src/cimos_control/ypp_readiness.py`
- Create: `tests/test_ypp_readiness.py`
- Create: `ops/daas_facts_legacy_audit.json`

**Interfaces:**
- Produces progress state without claiming eligibility when subscriber/watch-hour/Short-view evidence is missing.
- Legacy inventory dispositions limited to KEEP / IMPROVE / UNLIST / REPLACE; no automatic destructive action.

- [ ] Write failing tests for missing eligibility evidence and legacy disposition validation.
- [ ] Verify RED.
- [ ] Implement readiness calculator and audit queue.
- [ ] Verify GREEN.
- [ ] Commit.

### Task 7: End-to-End Verification

**Files:**
- No feature expansion.

- [ ] Run complete pytest suite.
- [ ] Verify workflow contract still enforces AV V2, Typography V2, originality, provider verification, idempotency and monetization gate.
- [ ] Confirm stress-test publications are evaluated as tests, not automatically promoted as winners.
- [ ] Review branch diff for accidental 15-channel/global activation.
- [ ] Open PR with evidence; do not claim production deployment until merged and main CI passes.
