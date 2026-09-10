# CIMOS VNext Quality Recovery Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Prevent robotic/generic DAAS-Facts output from reaching YouTube by enforcing neural-voice-only production, stronger visual-quality gates, and provider/ledger reconciliation.

**Architecture:** Keep the existing Make-independent CIMOS producer/render/R2/direct-YouTube backbone, but move quality enforcement ahead of publish. Production voice generation must use an approved neural/local TTS route; eSpeak may remain installed only as a diagnostic dependency but can never satisfy production VOICE_QA. Visual manifests must prove scene relevance/variety, and direct YouTube readback must persist provider truth into the durable control record before a cycle is considered complete.

**Tech Stack:** Python 3.12, pytest, FFmpeg, GitHub Actions, Cloudflare R2, YouTube Data API v3.

**Spec:** Approved in chat as `CIMOS VNext Quality Recovery` on 2026-09-10.

## Global Constraints

- Zero out-of-pocket cost.
- No Make dependency for the DAAS-Facts direct path.
- Robotic voice = HOLD; never publish.
- Generic/low-quality visuals = HOLD; never publish.
- 9:16, 1080x1920, 50–60 seconds for Shorts.
- FINAL AV QA remains fail-closed.
- Provider readback is required before publication success is recorded.
- Duplicate content IDs/uploads are forbidden.
- Quality takes priority over hourly quantity.

---

### Task 1: Enforce production voice policy

**Files:**
- Modify the production quality-policy module(s) under `src/cimos_control/` that evaluate voice/TTS metadata.
- Test in `tests/` alongside existing quality tests.

**Interfaces:**
- Consumes: render payload TTS provider/engine and voice-QA metadata.
- Produces: deterministic PASS/HOLD decision and explicit failure reason such as `VOICE_ENGINE_NOT_PRODUCTION_APPROVED` or `VOICE_NATURALNESS_FAIL`.

- [ ] Write a failing test proving `espeak` / `espeak-ng` cannot pass production VOICE_QA.
- [ ] Run the focused test and verify RED.
- [ ] Implement the minimal production-engine allowlist/policy.
- [ ] Add a failing test that missing neural/naturalness evidence yields HOLD rather than fallback publication.
- [ ] Implement the minimal fail-closed behavior.
- [ ] Run focused and full quality tests.
- [ ] Commit.

### Task 2: Enforce visual relevance and scene-variety gates

**Files:**
- Modify scene/final-AV quality-policy modules under `src/cimos_control/`.
- Test in `tests/`.

**Interfaces:**
- Consumes: scene manifest including `visual_intent`, scene identities/assets, captions, motion/coverage metadata.
- Produces: `VISUAL_RELEVANCE_PASS`, `SCENE_VARIETY_PASS`, and HOLD reasons.

- [ ] Write failing tests for duplicated/generic scene manifests.
- [ ] Verify RED.
- [ ] Implement minimum scene-specific relevance/variety checks without changing the healthy renderer architecture.
- [ ] Add tests for first-scene hook visual and caption/readability evidence where represented in payloads.
- [ ] Run quality tests and commit.

### Task 3: Add one publish-readiness aggregate gate

**Files:**
- Modify direct-publish preparation logic under `src/cimos_control/`.
- Test direct-publish behavior in `tests/test_youtube_direct.py` or adjacent focused tests.

**Interfaces:**
- Consumes: content package + voice gate + visual gates + FINAL_AV_QA.
- Produces: publishable package only when all mandatory gates pass.

- [ ] Write failing test: valid MP4 with robotic voice metadata must not enter YouTube upload.
- [ ] Verify RED.
- [ ] Implement aggregate fail-closed publish-readiness check.
- [ ] Write failing test: generic/repetitive visual package must not enter upload.
- [ ] Implement and verify GREEN.
- [ ] Run full direct-publisher tests and commit.

### Task 4: Persist YouTube provider truth into durable CIMOS evidence

**Files:**
- Modify `src/cimos_control/youtube_direct.py` / CLI or adjacent reconciliation module.
- Add/update durable evidence schema tests.

**Interfaces:**
- Consumes: YouTube provider readback (`video_id`, `channel_id`, privacy, processing/upload state, title/content marker).
- Produces: durable reconciliation record keyed by `content_id`.

- [ ] Write failing test proving provider-verified upload must emit a durable reconciliation record.
- [ ] Verify RED.
- [ ] Implement minimal atomic evidence persistence.
- [ ] Add idempotent replay test for the same `content_id`/video ID.
- [ ] Verify GREEN and commit.

### Task 5: Gate the DAAS-Facts workflow on the new policy

**Files:**
- Modify the DAAS-Facts/direct-publish GitHub Actions workflow(s) only after code-level tests pass.

**Interfaces:**
- Consumes: certified package and direct YouTube OAuth secrets already configured.
- Produces: provider evidence only for packages that pass the new aggregate quality gate.

- [ ] Ensure workflow invokes new quality/publish-readiness check before upload.
- [ ] Ensure no fallback path can publish with eSpeak production audio.
- [ ] Ensure provider evidence artifact is still uploaded on successful readback.
- [ ] Run CI.
- [ ] Commit.

### Task 6: Fresh DAAS-Facts acceptance canary

**Files:**
- No source change unless a defect is discovered.

**Interfaces:**
- Input: one fresh unique DAAS-Facts content identity.
- Output: either a genuinely quality-certified provider-backed upload or a truthful HOLD with exact gate failure.

- [ ] Produce one fresh identity.
- [ ] Verify neural voice evidence and visual gates.
- [ ] Verify 9:16 / 1080x1920 / 50–60s / FINAL_AV_QA.
- [ ] Stage durably to R2.
- [ ] Direct-upload to the verified DAAS-Facts channel only if all gates PASS.
- [ ] Require YouTube provider readback and durable ledger/evidence reconciliation.
- [ ] Confirm zero duplicate upload.
- [ ] Report IMPLEMENTED / EXECUTED / PROVIDER_VERIFIED / PUBLIC separately.

### Task 7: Regression and company-outcome acceptance

- [ ] Run full repository CI relevant to control plane, VNext, Make-OFF continuity, and direct YouTube publishing.
- [ ] Confirm existing healthy routes are not broken.
- [ ] Confirm eSpeak cannot satisfy production quality even if installed in CI.
- [ ] Confirm a failed voice or visual gate preserves the job for deterministic recovery.
- [ ] Open PR with evidence and request review before merge.
