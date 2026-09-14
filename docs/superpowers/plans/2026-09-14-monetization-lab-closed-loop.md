# DAAS-Facts Monetization Lab Closed-Loop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the DAAS-Facts loop from provider-verified YouTube publication through measured Analytics, performance classification, learning, and automatic influence on future production selection.

**Architecture:** Add a small YouTube Analytics client, a deterministic Monetization Lab evaluator/state writer, and a scheduled GitHub workflow. Feed durable learning state into the existing DAAS-Facts selector without allowing learning to bypass existing monetization/quality gates.

**Tech Stack:** Python 3.12 stdlib, YouTube Analytics API v2, GitHub Actions, existing CIMOS JSON ledgers.

**Spec:** `docs/superpowers/specs/2026-09-14-monetization-lab-closed-loop-design.md`

## Global Constraints
- DAAS-Facts only; no fleet expansion.
- Missing analytics is `INSUFFICIENT_DATA`, never zero.
- Exact channel ID must remain `UCR4q_DkHfNK6GlRFBRmjMgg`.
- Provider ledger is the source of video identity.
- Existing Monetization Gate, originality, rights, VNext, Typography V2 and A/V QA V2 remain mandatory.
- Analytics must use `yt-analytics.readonly`; missing scope fails closed.
- Durable writes must be idempotent and collision-safe.

---

### Task 1: YouTube Analytics client

**Files:**
- Create: `tests/test_youtube_analytics.py`
- Create: `src/cimos_control/youtube_analytics.py`

**Interfaces:**
- Produces: `AnalyticsSnapshot`, `query_video_analytics(...)`, `checkpoint_hours(...)`.

- [ ] Write failing tests for header-based response parsing, empty rows -> missing metrics, exact video filtering, and checkpoint selection.
- [ ] Run `pytest tests/test_youtube_analytics.py -v` and confirm failure because module is missing.
- [ ] Implement OAuth refresh reuse and Analytics v2 `reports.query` request using `views,averageViewDuration,subscribersGained` filtered by exact video ID.
- [ ] Make empty rows return `None` metrics, not zero.
- [ ] Run the test file and confirm PASS.

### Task 2: Closed-loop evaluator and durable learning state

**Files:**
- Create: `tests/test_monetization_lab_loop.py`
- Create: `src/cimos_control/monetization_lab_loop.py`

**Interfaces:**
- Consumes: `PerformanceSnapshot`, `classify_performance`, `decide_learning`.
- Produces: `evaluate_video(...)`, `merge_learning_state(...)`, `write_evidence(...)`.

- [ ] Write failing tests proving missing analytics stays insufficient, winner creates expansion/promotion signal, loser creates suppression signal, and idempotent merge rejects collisions.
- [ ] Run the focused tests and confirm RED.
- [ ] Implement minimal evaluator and deterministic JSON state/evidence writer.
- [ ] Run focused tests and confirm PASS.

### Task 3: Feed learning into DAAS-Facts selection

**Files:**
- Modify: `tests/test_daas_facts_autopilot.py`
- Modify: `src/cimos_control/daas_facts_autopilot.py`

**Interfaces:**
- Extend `select_next_job(..., learning_state=None)`.

- [ ] Add failing tests that a suppressed topic/angle is skipped, winner follow-up favors a distinct angle, and learning cannot rescue a monetization-gate HOLD.
- [ ] Run focused tests and confirm RED.
- [ ] Implement normalized suppression/preference logic after validation/monetization gate.
- [ ] Run focused tests and confirm PASS.

### Task 4: Scheduled analytics workflow and real authorization probe

**Files:**
- Create: `.github/workflows/daas-facts-monetization-lab.yml`
- Create: `ops/monetization_lab/DAAS-FACTS/learning_state.json`

**Interfaces:**
- Uses existing `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_DAAS_FACTS`, `YT_CHANNEL_DAAS_FACTS`.
- Produces durable evidence under `ops/monetization_lab/DAAS-FACTS/`.

- [ ] Add workflow with schedule + manual dispatch, exact channel validation, provider-ledger enumeration, Analytics collection, evaluator invocation, artifact upload, and safe state writeback.
- [ ] Add explicit scope/error classification so missing `yt-analytics.readonly` is reported as `ANALYTICS_SCOPE_REQUIRED`.
- [ ] Push branch and inspect GitHub Actions result.
- [ ] If Analytics authorization is valid, verify real measured evidence for provider video `CxEPsR8jbNQ`; if invalid, record the exact authorization blocker without fabricating metrics.

### Task 5: Full verification

**Files:** none unless fixes are required.

- [ ] Run full `python -m pytest -v` through repository CI.
- [ ] Confirm no regression in provider publishing, monetization gate, or A/V QA tests.
- [ ] Open PR with exact verified state and blocker, if any.
