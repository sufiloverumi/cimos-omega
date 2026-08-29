# CIMOS Four-Channel Onboarding Gate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the legacy CH-002-only onboarding assumption with an evidence-based four-channel mandatory admission gate and run all four pilot channels through it without publishing media.

**Architecture:** Keep Make scenario 5955487 as the canonical onboarding preflight, but separate its four-channel identity verification from normal content execution. Store the approved registry in the repository and use explicit `ONBOARDED/HOLD/BLOCKED` results as the downstream admission contract. Identity checks are read-only YouTube calls; onboarding writes state/evidence only.

**Tech Stack:** Make.com, YouTube Data API via existing Make connections, GitHub JSON configuration/documentation, existing CIMOS control-plane conventions.

**Spec:** `docs/superpowers/specs/2026-08-29-four-channel-onboarding-gate-design.md`

## Global Constraints

- Onboarding must not upload or publish media.
- Exact expected YouTube channel ID must match observed identity.
- OAuth existence alone is insufficient for `ONBOARDED`.
- Unknown mandatory policy values fail closed into `HOLD` rather than silently passing.
- One channel failure must not block already-onboarded peers.
- Existing scheduled publishing scenarios remain untouched during onboarding migration.

---

### Task 1: Create the approved onboarding registry

**Files:**
- Create: `ops/onboarding/four_channel_registry.json`

**Interfaces:**
- Produces: four channel records with `channel_key`, `youtube_connection_id`, `expected_channel_id`, `expected_title`, `expected_handle`, `profile_key`, and initial `onboarding_state`.

- [ ] **Step 1: Write the registry with all four verified identities**
- [ ] **Step 2: Validate JSON syntax and uniqueness of channel keys, connection IDs, and expected channel IDs**
- [ ] **Step 3: Commit the registry**

### Task 2: Build an evidence-only four-channel Make preflight

**Files:**
- Modify Make scenario: `5955487` only after preserving its existing normal-content route.

**Interfaces:**
- Consumes: four registry identities and existing YouTube connections `10596993`, `10664338`, `10745496`, `10745509`.
- Produces: observed identity evidence for each channel; no media side effects.

- [ ] **Step 1: Read the current scenario and exact module mappings before editing**
- [ ] **Step 2: Replace the CH-002-only onboarding identity branch with four independent read-only YouTube identity branches**
- [ ] **Step 3: Gate each branch on its exact expected channel ID and connection**
- [ ] **Step 4: Ensure no onboarding branch contains an upload/publish module**
- [ ] **Step 5: Keep the scenario inactive until configuration validation passes**

### Task 3: Run the formal onboarding evidence pass

**Files:**
- Create: `ops/onboarding/2026-08-29-four-channel-onboarding-evidence.json`

**Interfaces:**
- Consumes: observed YouTube identity results from Task 2.
- Produces: one final `ONBOARDED`, `HOLD`, or `BLOCKED` state per pilot channel with reason and timestamp.

- [ ] **Step 1: Activate/run the preflight only when its trigger/configuration is valid**
- [ ] **Step 2: Inspect the execution module-by-module and capture observed IDs/titles/handles**
- [ ] **Step 3: Verify no YouTube upload/publish operation occurred**
- [ ] **Step 4: Classify each channel using the mandatory gates from the spec**
- [ ] **Step 5: Commit the evidence file**

### Task 4: Enforce onboarding admission in repository configuration

**Files:**
- Modify: `ops/channel_profiles/three_channel_pilot.json` or replace with a four-channel canonical profile file if the existing shape cannot safely represent all four channels.
- Create/modify tests under `tests/` if the control-plane config loader already validates channel admission.

**Interfaces:**
- Consumes: onboarding final states.
- Produces: a canonical four-channel profile where production eligibility is explicit and only `ONBOARDED` channels are eligible.

- [ ] **Step 1: Add a failing validation test for a non-onboarded channel being production-eligible**
- [ ] **Step 2: Run CI and confirm the new test fails for the intended reason**
- [ ] **Step 3: Update the canonical channel profile/admission configuration**
- [ ] **Step 4: Run full CI and require green**
- [ ] **Step 5: Commit the admission-gate configuration**

### Task 5: Verify downstream safety before declaring onboarding complete

**Files:**
- No new production files unless verification exposes a defect.

**Interfaces:**
- Consumes: formal onboarding evidence and existing scheduled publisher scenarios.
- Produces: completion evidence that onboarding did not disturb the live scheduler.

- [ ] **Step 1: Re-read scheduled publisher scenarios 6092203, 6092208, and 6092210 and confirm they remain active with their existing slot/channel routing**
- [ ] **Step 2: Confirm onboarding execution history contains no media upload/publish side effect**
- [ ] **Step 3: Confirm all four final onboarding states from fresh evidence**
- [ ] **Step 4: Run repository CI on the feature branch and require success**
- [ ] **Step 5: Report exact channel-by-channel onboarding outcome and any HOLD/BLOCKED reason; do not call the factory fully autonomous merely because onboarding passed**
