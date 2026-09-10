# DAAS-Facts Publishing Backbone Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make a DAAS-Facts YouTube publish count as successful only after exact-channel provider readback is durably reconciled, with idempotent retry protection and no stale hard-coded canary manifest.

**Architecture:** Keep the existing VNext quality gate and direct YouTube publisher. Add a small provider-verification ledger that atomically records only provider-verified results. The workflow persists those records to the repository using the same write-back pattern already used by the durable outbox reconciler, and requires an explicit manifest path so an old canary cannot be silently reused.

**Tech Stack:** Python 3.12, pytest, GitHub Actions, YouTube Data API, existing CIMOS durable-control patterns.

**Spec:** PR #42 VNext quality recovery plus the DAAS-Facts requirement: QA → Render/R2 → YouTube provider readback → durable ledger → duplicate-safe VERIFIED.

## Global Constraints

- DAAS-Facts only for certification.
- Production voice must remain VNext-approved neural voice; eSpeak is not production-approved.
- Provider channel ID must exactly match the configured DAAS-Facts channel ID.
- `sent` is never equivalent to `verified`.
- A ledger record may be written only for `PROVIDER_VERIFIED` or `ALREADY_PROVIDER_VERIFIED` provider states.
- Replaying the same Content_ID must not create a second YouTube upload.
- Certification canary is private first.
- No public publish is part of this repair plan.

---

### Task 1: Provider Verification Ledger

**Files:**
- Create: `src/cimos_control/provider_ledger.py`
- Create: `tests/test_provider_ledger.py`

**Interfaces:**
- Consumes: provider evidence emitted by `youtube_direct.publish_from_r2` / `youtube_direct_cli`.
- Produces: `ProviderLedger.record_verified(evidence: dict) -> Path` and deterministic `CHANNEL_KEY/CONTENT_ID.json` records.

- [ ] Write tests proving unverified state, channel mismatch, and video-ID collision fail closed.
- [ ] Write tests proving first provider verification is recorded atomically and exact replay is idempotent.
- [ ] Implement the minimum ledger code to satisfy those tests.

### Task 2: Make Ledger Write Part of Publisher Success

**Files:**
- Modify: `src/cimos_control/youtube_direct_cli.py`
- Create: `tests/test_youtube_direct_cli_ledger.py`

**Interfaces:**
- Consumes: `ProviderLedger` from Task 1.
- Produces: provider evidence plus a durable ledger record; CLI exits non-zero if reconciliation cannot be completed.

- [ ] Add a regression test showing provider success without ledger persistence cannot return success.
- [ ] Add `--ledger-dir` and persist the provider result before returning exit code 0.
- [ ] Keep provider evidence available so a retry can reconcile an upload that already exists.

### Task 3: Harden Direct YouTube Workflow

**Files:**
- Modify: `.github/workflows/direct-youtube-publish.yml`

**Interfaces:**
- Consumes: explicit `manifest_path`, YouTube credentials, `YT_CHANNEL_DAAS_FACTS`.
- Produces: provider evidence artifact plus committed `ops/provider_ledger/DAAS-FACTS/<Content_ID>.json` only after provider verification.

- [ ] Remove the hard-coded 2026-09-09 manifest.
- [ ] Require an explicit manifest path and validate it is a VNext-certified DAAS-Facts item.
- [ ] Use `contents: write`, copy the verified ledger record onto `main`, and commit with `[skip ci]` using the existing durable reconciler write-back pattern.
- [ ] Fail the workflow if provider readback or durable ledger persistence fails.
- [ ] Keep provider evidence as a retained artifact for audit.

### Task 4: Verification Gate

**Files:**
- Existing test suite and GitHub Actions only.

- [ ] Run targeted provider-ledger and direct-YouTube tests.
- [ ] Run the complete pytest suite.
- [ ] Verify the Actions runner actually executes steps; a zero-step runner failure is infrastructure BLOCKED, not a code pass/fail.
- [ ] After CI is executable, use one genuinely fresh VNext DAAS-Facts manifest and PRIVATE canary.
- [ ] Verify exact channel ID, provider video ID, privacy/readback state, durable ledger record, then replay the same Content_ID and prove no duplicate upload.
