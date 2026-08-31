# CIMOS QUALITY VNext v1.0 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Enforce CIMOS QUALITY VNext v1.0 for every newly-created DAAS/CIMOS content identity, without regenerating or duplicating grandfathered PUBLISHED, READY, or intentionally in-flight assets.

**Architecture:** GitHub becomes the deterministic quality-contract/validator layer while Make remains orchestration and external connector control. Every new Content_ID carries `quality_standard=CIMOS-QUALITY-VNEXT-1.0`; deterministic validators produce a certification object, render completion carries that evidence forward, and publishers fail closed unless a new VNext identity is both READY and VNEXT_CERTIFIED. Existing identities at cutover remain grandfathered and continue through the current safe/idempotent path.

**Tech Stack:** Python 3.12, pytest, GitHub Actions, FFmpeg/ffprobe, Make.com scenarios, Google Sheets/Drive, YouTube publishers.

**Spec:** `docs/superpowers/specs/2026-08-31-cimos-quality-vnext-v1-design.md`

## Global Constraints
- New quality standard exact value: `CIMOS-QUALITY-VNEXT-1.0`.
- New VNext publish eligibility requires `READY` and `VNEXT_CERTIFIED=true`.
- Existing PUBLISHED, READY, and intentionally in-flight identities at cutover are grandfathered and must not be regenerated solely for migration.
- Preserve one active render claim at a time and existing claim-token idempotency.
- Preserve current global TTS serialization and reconcile-before-retry doctrine.
- No paid fallback provider without explicit authorization.
- Quality failure becomes `HOLD_QUALITY`; never silently downgrade quality to keep volume moving.
- Master video remains 1080×1920, 9:16, with positive duration/file size and required audio.
- Business and all other lanes retain current anti-canary / anti-`DO NOT PUBLISH` publication protection.

---

### Task 1: Add the canonical machine-readable VNext quality contract

**Files:**
- Create: `config/cimos-quality-vnext-v1.json`
- Create: `src/cimos_control/quality_contract.py`
- Test: `tests/test_quality_contract.py`

**Interfaces:**
- Consumes: raw content-quality dictionaries from controller/render/publisher boundaries.
- Produces: `QUALITY_STANDARD`, `MANDATORY_GATES`, `QualityCertification.from_dict()`, `QualityCertification.is_certified`, `validate_quality_payload()`.

- [ ] **Step 1: Write failing tests** for exact standard value, mandatory gate names, rejection of missing/unknown/failing gates, and acceptance only when every gate is PASS.
- [ ] **Step 2: Run** `pytest tests/test_quality_contract.py -v` and verify failure because the module does not yet exist.
- [ ] **Step 3: Implement** `quality_contract.py` with immutable constants and a frozen dataclass that normalizes only explicit PASS values; absence/FAIL/UNKNOWN must certify false.
- [ ] **Step 4: Create** `config/cimos-quality-vnext-v1.json` containing the approved flow, required gates, 1080×1920/9:16 technical requirements, required script stages, and hard intent-alignment rule.
- [ ] **Step 5: Run** `pytest tests/test_quality_contract.py -v` and verify PASS.
- [ ] **Step 6: Commit** with `feat: add CIMOS VNext quality contract`.

### Task 2: Extend the render job contract without breaking grandfathered jobs

**Files:**
- Modify: `src/cimos_control/render_contract.py`
- Test: `tests/test_render_contract_vnext.py`

**Interfaces:**
- Consumes: current RenderJob payload plus optional VNext fields.
- Produces: RenderJob carrying `quality_standard`, `quality_evidence`, and `vnext_required` while preserving legacy parsing for pre-cutover jobs.

- [ ] **Step 1: Write failing tests** proving a legacy/grandfathered render payload still parses, a new VNext payload requires the exact quality standard and mandatory pre-render evidence, and malformed values fail closed.
- [ ] **Step 2: Run** `pytest tests/test_render_contract_vnext.py -v` and verify expected failures.
- [ ] **Step 3: Implement** backward-compatible optional VNext fields in `RenderJob.from_dict()`; when `quality_standard` is present it must equal `CIMOS-QUALITY-VNEXT-1.0` and be validated through `quality_contract.py`.
- [ ] **Step 4: Keep** existing allowed channel keys, publish slots, claim-token checks, scene manifest, visual profile, and positive-attempt validation unchanged.
- [ ] **Step 5: Run** `pytest tests/test_render_contract_vnext.py tests/test_quality_contract.py -v` and verify PASS.
- [ ] **Step 6: Commit** with `feat: carry VNext quality metadata in render jobs`.

### Task 3: Carry VNext evidence through renderer completion

**Files:**
- Modify: `src/cimos_control/render_cli.py`
- Create: `src/cimos_control/quality_runtime.py`
- Test: `tests/test_render_completion_vnext.py`

**Interfaces:**
- Consumes: RenderJob and FFmpeg RenderEvidence.
- Produces: completion metadata with `quality_standard`, gate evidence, deterministic FORMAT_QA/AUDIO_QA results, and `vnext_certification_candidate`.

- [ ] **Step 1: Write failing tests** verifying completion metadata for VNext jobs contains the exact version and deterministic AV QA results, while grandfathered jobs preserve current metadata behavior.
- [ ] **Step 2: Run** `pytest tests/test_render_completion_vnext.py -v` and verify failure.
- [ ] **Step 3: Implement** `quality_runtime.py` functions that derive `FORMAT_QA=PASS` only for 1080×1920 H.264/AVC with positive duration/file size and `AUDIO_QA=PASS` only when audio exists with a codec.
- [ ] **Step 4: Update** `build_completion_metadata()` in `render_cli.py` so VNext metadata is appended without altering content_id/channel/publish_slot/title/description/attempt/claim_token identity fields.
- [ ] **Step 5: Run** the new tests plus existing test suite: `pytest -q`.
- [ ] **Step 6: Commit** with `feat: propagate VNext QA through render completion`.

### Task 4: Add deterministic pre-publish VNext certification validator

**Files:**
- Create: `src/cimos_control/publish_quality_gate.py`
- Test: `tests/test_publish_quality_gate.py`

**Interfaces:**
- Consumes: normalized control-row/job data and the cutover/grandfather flag.
- Produces: `PublishQualityDecision(allowed: bool, status: str, reasons: tuple[str, ...])`.

- [ ] **Step 1: Write failing tests** for: certified READY VNext allowed; READY but uncertified VNext rejected as HOLD_QUALITY; missing mandatory gate rejected; wrong quality version rejected; grandfathered pre-cutover READY allowed through existing safety gates.
- [ ] **Step 2: Run** `pytest tests/test_publish_quality_gate.py -v` and verify failure.
- [ ] **Step 3: Implement** fail-closed decision logic. Do not include YouTube/OAuth side effects in this module.
- [ ] **Step 4: Run** `pytest tests/test_publish_quality_gate.py -v` and verify PASS.
- [ ] **Step 5: Commit** with `feat: add VNext pre-publish quality gate`.

### Task 5: Add CI verification for the quality contract

**Files:**
- Create or modify: `.github/workflows/quality-vnext-ci.yml`

**Interfaces:**
- Consumes: pushes/PRs that touch `src/cimos_control/**`, `config/cimos-quality-vnext-v1.json`, tests, or renderer workflow.
- Produces: deterministic pytest verification before merge/deploy.

- [ ] **Step 1: Add** a workflow using Python 3.12 and `pip install -e '.[test]'`.
- [ ] **Step 2: Run** `pytest -q` in CI.
- [ ] **Step 3: Verify** the workflow syntax and first run result from GitHub Actions.
- [ ] **Step 4: Commit** with `ci: verify CIMOS VNext quality contract`.

### Task 6: Patch Make controller admission for all new CIMOS 6CH identities

**Runtime targets:**
- Authoritative Sheet1: `1b7amFgqP-s3h3PkjoPlJyObTMg1cPdJ3wgVRVlnBTsc`
- Render claim scenario: `6092350`
- Completion scenario: `6092351`
- TTS scenario: `6103290`
- Primary automation controller: `6a8e6e6d24f481919aae2670f6673bdb`
- OMEGA sentinel: `6a951d3c2ba8819193bf8940a23dc440`

**Interfaces:**
- Consumes: per-lane production need and cutover state.
- Produces: only new jobs marked `quality_standard=CIMOS-QUALITY-VNEXT-1.0` with intent/script/voice/visual/SEO QA state.

- [ ] **Step 1: Snapshot/read** the live controller, Sheet1 schema, render claim payload, and completion mapping before any mutation.
- [ ] **Step 2: Add** VNext fields to new content creation/admission while leaving existing identities untouched.
- [ ] **Step 3: Enforce** pre-render minimums: INTENT_QA=PASS, SCRIPT_QA=PASS, VOICE_QA=PASS, and VISUAL_QA=PASS before a new VNext claim can be staged.
- [ ] **Step 4: Preserve** one-claim rendering and max-one-new-TTS-per-controller-cycle behavior; a Gemini 429 remains no-same-cycle-retry.
- [ ] **Step 5: Verify** the current in-flight/grandfathered job is not reclassified or regenerated.
- [ ] **Step 6: Record** a cutover timestamp/state so post-cutover identities cannot be mistaken for grandfathered identities.

### Task 7: Patch completion and READY writeback

**Runtime targets:**
- Make scenario `6092351`
- Authoritative Sheet1 above

**Interfaces:**
- Consumes: renderer callback metadata and rendered video.
- Produces: one durable row containing VNext quality version, AV evidence, mandatory QA state, and final `VNEXT_CERTIFIED` result.

- [ ] **Step 1: Snapshot** the current callback parsing and Sheet1 writeback mapping.
- [ ] **Step 2: Add** VNext metadata/evidence mapping without changing content identity/idempotency keys.
- [ ] **Step 3: Compute** VNEXT_CERTIFIED only when all mandatory gates are PASS; otherwise write HOLD_QUALITY rather than READY.
- [ ] **Step 4: Verify** exactly one durable row exists after one successful callback and repeated callback reconciliation remains idempotent.
- [ ] **Step 5: Verify** render claim returns to HTTP 204 SAFE-IDLE after successful completion.

### Task 8: Patch all active CIMOS publishers to fail closed on VNext

**Runtime targets:**
- `6092203` — 09:15 6CH publisher
- `6092208` — 13:15 6CH publisher
- `6092210` — 18:15 5CH publisher
- wrappers `6092170`, `6092173`, `6092174`
- standalone Business publisher `6103255` remains deactivated

**Interfaces:**
- Consumes: eligible READY control rows.
- Produces: publication only for grandfathered existing identities or certified new VNext identities.

- [ ] **Step 1: Snapshot** each live publisher filter and current destination mappings.
- [ ] **Step 2: Preserve** current Business duration/vertical/anti-canary/anti-DO-NOT-PUBLISH filters.
- [ ] **Step 3: Add** a VNext branch requiring exact quality version + VNEXT_CERTIFIED=true for all post-cutover identities.
- [ ] **Step 4: Add** explicit grandfather handling for pre-cutover existing READY identities so migration does not strand valid inventory.
- [ ] **Step 5: Verify** an uncertified VNext test row is rejected without invoking YouTube upload.
- [ ] **Step 6: Verify** a certified VNext test row reaches the uploader mapping, then remove/neutralize the non-public test identity without publishing a dummy public post.

### Task 9: Port the common standard into Project 2 new production

**Runtime targets:**
- Project 2 authoritative spreadsheet: `1QO4U-PGcXREZD_8UQm47cHJoHTxzHVhWfEZf5xP2DnY`
- Project 2 controller automation: `6a8e5b10f89481919ce834f54b30961b`

**Interfaces:**
- Consumes: existing P3/V3 production state.
- Produces: future Project 2 identities using the same `CIMOS-QUALITY-VNEXT-1.0` contract while preserving completed/approved existing masters.

- [ ] **Step 1: Read** current Project 2 control state and controller prompt/configuration.
- [ ] **Step 2: Map** its existing V3/P3 voice/video/script/SEO requirements to the canonical VNext gate names rather than duplicating a second quality standard.
- [ ] **Step 3: Preserve** existing approved scripts/masters and historical 3-route jobs.
- [ ] **Step 4: Require** the canonical quality version for every newly-created Project 2 identity after its cutover timestamp.
- [ ] **Step 5: Verify** distribution remains exactly YouTube + Facebook + TikTok through its independent Buffer architecture.

### Task 10: Controlled end-to-end VNext proof

**Files/Runtime:**
- GitHub tests/workflows
- Make 6CH controller/TTS/render/completion/publisher chain
- authoritative Sheet1
- Drive rendered asset

**Interfaces:**
- Consumes: one genuinely new underfilled healthy lane after cutover.
- Produces: first verified VNext content identity and evidence package.

- [ ] **Step 1: Reconcile** current Sheet1, TTS history, Drive, render claim, completion history, and YouTube state before creating anything new.
- [ ] **Step 2: Select** the most underfilled healthy lane according to current allocation; do not select a lane merely for testing convenience.
- [ ] **Step 3: Create** exactly one new Content_ID carrying `CIMOS-QUALITY-VNEXT-1.0` and its SEO/intent/script fields.
- [ ] **Step 4: Generate** at most one new TTS in the controller cycle; require VOICE_QA=PASS.
- [ ] **Step 5: Stage** exactly one render claim and let the hosted renderer consume it.
- [ ] **Step 6: Verify** 1080×1920 H.264/AAC, positive duration/file size/audio, visual/metadata evidence, one READY row, and VNEXT_CERTIFIED=true.
- [ ] **Step 7: At the normal eligible publish slot**, verify returned YouTube video ID, destination channel ID, durable PUBLISHED writeback, and no duplicate identity.
- [ ] **Step 8: Record** this Content_ID as the first production proof for CIMOS QUALITY VNext v1.0.

### Task 11: Post-cutover verification and rollback safety

**Files/Runtime:** all touched GitHub and Make components.

- [ ] **Step 1: Run** full GitHub test suite and verify the VNext CI workflow is green.
- [ ] **Step 2: Inspect** live render claim and confirm SAFE-IDLE HTTP 204 when no intentional job is in flight.
- [ ] **Step 3: Verify** `6103255` remains deactivated and no duplicate production owner was introduced.
- [ ] **Step 4: Verify** one failed quality lane produces HOLD_QUALITY without stopping unrelated healthy lanes.
- [ ] **Step 5: Verify** no existing PUBLISHED/READY/grandfathered identity was duplicated or regenerated.
- [ ] **Step 6: Document** exact cutover timestamp, first VNext Content_ID, first VNext publish ID/URL, and any provider limitations encountered.
