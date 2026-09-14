# DAAS-Facts Monetization Lab Closed-Loop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close DAAS-Facts Measure → Learn → Optimize → Repeat using real YouTube Analytics and durable learning state.

**Architecture:** Add a focused YouTube Analytics client, durable analytics/learning state manager, and scheduled GitHub workflow. Feed mature learning decisions into DAAS-Facts job selection without weakening existing production gates.

**Tech Stack:** Python 3.12 stdlib, GitHub Actions, YouTube Analytics API v2, existing Google OAuth refresh flow, pytest.

**Spec:** `docs/superpowers/specs/2026-09-14-monetization-lab-closed-loop-design.md`

## Global Constraints
- DAAS-Facts only until production proof.
- Missing analytics must fail closed and never become zero performance.
- Preserve all existing VNext, Typography V2, A/V QA V2, originality, rights, exact-channel, provider verification and idempotency gates.
- No Buffer or Make dependency.
- No automatic destructive action on existing videos.
- No YPP eligibility claim without authoritative evidence.

---

### Task 1: Analytics domain and API parsing
**Files:**
- Create: `tests/test_youtube_analytics.py`
- Create: `src/cimos_control/youtube_analytics.py`

**Interfaces:**
- Produces `AnalyticsSnapshot`, `AnalyticsAuthRequired`, `parse_analytics_rows`, `fetch_video_snapshot`.

- [ ] Write tests first for valid metrics, empty data, malformed rows, and insufficient OAuth scope.
- [ ] Verify tests fail because module is missing.
- [ ] Implement minimal stdlib client and parser.
- [ ] Verify targeted tests pass.

### Task 2: Durable checkpoint and learning state
**Files:**
- Create: `tests/test_monetization_lab_state.py`
- Create: `src/cimos_control/monetization_lab_state.py`

**Interfaces:**
- Consumes `AnalyticsSnapshot`, existing `classify_performance`, existing `decide_learning`.
- Produces atomic/idempotent analytics and learning JSON records with collision detection.

- [ ] Write failing tests for checkpoint maturity, idempotency, collisions, insufficient data, winner/loser decisions.
- [ ] Implement minimal durable state functions.
- [ ] Verify targeted tests pass.

### Task 3: Producer feedback gate
**Files:**
- Create: `tests/test_monetization_feedback_gate.py`
- Create: `src/cimos_control/monetization_feedback_gate.py`
- Modify: `src/cimos_control/daas_facts_autopilot.py`

**Interfaces:**
- Produces `should_suppress_candidate(candidate_topic, candidate_angle, learning_records)`.
- `select_next_job` receives optional learning records and skips mature loser-similar candidates while leaving insufficient analytics unchanged.

- [ ] Write failing tests.
- [ ] Implement normalized-token similarity with conservative threshold and fail-closed malformed-record handling.
- [ ] Wire selector integration without changing existing callers.
- [ ] Verify targeted tests pass.

### Task 4: Scheduled analytics workflow
**Files:**
- Create: `.github/workflows/daas-facts-monetization-lab.yml`
- Create: `ops/monetization_lab/DAAS-FACTS/status.json`

**Interfaces:**
- Uses `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_DAAS_FACTS`, `YT_CHANNEL_DAAS_FACTS`.
- Reads provider ledger and autopilot state, fetches due checkpoints, persists evidence, updates status.

- [ ] Add workflow with schedule + manual dispatch.
- [ ] Validate credentials and exact channel.
- [ ] Run focused tests before network calls.
- [ ] Detect insufficient analytics scope as `ANALYTICS_AUTH_REQUIRED` and do not write fake metrics.
- [ ] Persist evidence only for real provider-verified DAAS-Facts video IDs.

### Task 5: Verification
**Files:**
- No new production logic.

- [ ] Run all new targeted tests.
- [ ] Run full repository test suite.
- [ ] Run workflow credential/auth probe.
- [ ] If Analytics scope is already authorized, obtain one real measured checkpoint and persist learning evidence.
- [ ] If scope is missing, leave system in `READY_FOR_ANALYTICS_AUTH` with exact authorization blocker and no fabricated completion claim.
