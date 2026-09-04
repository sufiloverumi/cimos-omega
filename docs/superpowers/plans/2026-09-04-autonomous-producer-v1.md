# Ω PRIME — CIMOS AUTONOMOUS PRODUCER v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a reliable rolling autonomous producer that converts `NEXT_REQUIRED` demand into fresh, channel-specific, policy-compliant VNext Shorts and keeps at least one scheduled successor per active channel.

**Architecture:** Make.com remains the orchestration/state machine. GitHub/Python owns deterministic creative contracts, generation planning, packaging and compliance evidence; GitHub Actions + FFmpeg perform rendering. The existing VNext/FINAL AV/policy gates remain final fail-closed authorities.

**Tech Stack:** Python, pytest, GitHub Actions, FFmpeg, Make.com, Google Sheets/Drive, YouTube Data API.

**Spec:** `docs/superpowers/specs/2026-09-04-autonomous-producer-v1-design.md`

## Global Constraints

- All 15 canonical CIMOS YouTube channels must resolve a distinct Channel DNA producer profile.
- English-first for Producer v1.
- Minimum rolling buffer: one fully rendered, QA-approved, privately uploaded/scheduled successor per active channel.
- Never fabricate `HUMAN_REVIEWED`; automated jobs may satisfy `HUMAN_VALUE_QA` only through computed evidence.
- Existing VNext, FINAL AV, originality, AI disclosure, IP, likeness, anti-repetition, packaging and commercial disclosure gates must not be weakened.
- Zero-cost-first asset/render path.
- Community text/image/poll packages remain `READY_FOR_NATIVE_POST` until a supported provider publishing surface exists.
- Missing provenance, rights, policy evidence, channel-specific assets/audio, or packaging fails closed.
- Publish success creates exactly one successor demand; retries must be idempotent.

---

### Task 1: Producer domain model and 15-channel profiles

**Files:**
- Create: `src/cimos_control/producer_contract.py`
- Create: `src/cimos_control/producer_profiles.py`
- Test: `tests/test_producer_contract.py`
- Test: `tests/test_producer_profiles.py`

**Interfaces:**
- Consumes: `CHANNEL_DNA` from `src/cimos_control/channel_dna.py`.
- Produces: `ProducerDemand`, `ProducerContext`, `ProducerProfile`, `resolve_producer_profile(channel_key)`.

- [ ] **Step 1: Write failing tests** proving exactly 15 canonical channel profiles exist, genres match Channel DNA, each profile has distinct script structure, visual grammar, audio grammar, caption style, packaging style, allowed hook families, and publish cadence.
- [ ] **Step 2: Run** `pytest tests/test_producer_contract.py tests/test_producer_profiles.py -v` and confirm RED.
- [ ] **Step 3: Implement minimal typed dataclasses/enums and 15 profiles.** Reject unknown channels and malformed `NEXT_REQUIRED` demand.
- [ ] **Step 4: Re-run tests** and confirm GREEN.
- [ ] **Step 5: Commit** `feat: add Producer v1 domain model and channel profiles`.

### Task 2: Topic, angle, script and hook planner

**Files:**
- Create: `src/cimos_control/producer_script.py`
- Test: `tests/test_producer_script.py`
- Modify: `src/cimos_control/animation_story.py`

**Interfaces:**
- Consumes: `ProducerContext`, `ProducerProfile`, recent titles/topics/hooks/openings.
- Produces: `ScriptPlan` with `topic`, `editorial_angle`, `hook`, `hook_family`, `script`, `parts`, `viewer_intent`, `source_requirements`.

- [ ] **Step 1: Write failing tests** for semantic duplicate rejection, repeated hook-family rejection, channel-genre mismatch rejection, narrative split at >150 words for Animations, and sensitive-claim evidence requirement for Finance/news-like claims.
- [ ] **Step 2: Run** `pytest tests/test_producer_script.py -v` and confirm RED.
- [ ] **Step 3: Implement deterministic planning/validation helpers.** Planner must refuse transcript-rewrite inputs as primary source and must emit regeneration reasons rather than weak PASS states.
- [ ] **Step 4: Run tests** and confirm GREEN.
- [ ] **Step 5: Commit** `feat: add channel-specific topic script and hook planner`.

### Task 3: Storyboard, asset provenance and visual grammar

**Files:**
- Create: `src/cimos_control/producer_storyboard.py`
- Create: `src/cimos_control/asset_provenance.py`
- Test: `tests/test_producer_storyboard.py`
- Test: `tests/test_asset_provenance.py`

**Interfaces:**
- Consumes: `ScriptPlan`, `ProducerProfile`.
- Produces: timed `ScenePlan[]`, `AssetRequest[]`, provenance records and visual-match evidence.

- [ ] **Step 1: Write failing tests** requiring scene timing, short captions, channel-specific visual grammar, no universal text-card fallback, provenance on every asset, blocked unknown-rights assets, blocked recognizable fictional IP/unlicensed logos, and stricter Animations continuity/SFX coverage.
- [ ] **Step 2: Run** related pytest files and confirm RED.
- [ ] **Step 3: Implement storyboard and provenance contracts.** Allow owned/generated/licensed/public-domain/permission bases only.
- [ ] **Step 4: Re-run tests** and confirm GREEN.
- [ ] **Step 5: Commit** `feat: add storyboard and provenance contracts`.

### Task 4: Voice, BGM, SFX and stylish caption package

**Files:**
- Create: `src/cimos_control/producer_audio.py`
- Create: `src/cimos_control/producer_captions.py`
- Test: `tests/test_producer_audio.py`
- Test: `tests/test_producer_captions.py`

**Interfaces:**
- Consumes: script/scene plan and channel profile.
- Produces: `AudioPlan` and `CaptionPlan` with timing, voice style, BGM/SFX cues, opening audio pattern, caption tokens/styles and safe-zone metadata.

- [ ] **Step 1: Write failing tests** for expressive voice requirements, audio layering, no repeated opening audio pattern, caption phrase-length limits, voice/caption timing coverage, safe-zone rules and per-channel style differences.
- [ ] **Step 2: Run** related tests and confirm RED.
- [ ] **Step 3: Implement plan builders and validators.** Real/cloned voice requires consent/rights evidence.
- [ ] **Step 4: Re-run tests** and confirm GREEN.
- [ ] **Step 5: Commit** `feat: add Producer v1 audio and caption planning`.

### Task 5: Packaging and compliance-evidence builder

**Files:**
- Create: `src/cimos_control/producer_packaging.py`
- Create: `src/cimos_control/producer_compliance.py`
- Test: `tests/test_producer_packaging.py`
- Test: `tests/test_producer_compliance.py`
- Integrate: `src/cimos_control/youtube_policy.py`
- Integrate: `src/cimos_control/human_value_ip.py`

**Interfaces:**
- Consumes: topic/script/storyboard/audio/caption plans and provenance.
- Produces: title, description, search query, first-frame promise, hashtags, disclosure decision and raw compliance evidence.

- [ ] **Step 1: Write failing tests** for title-pattern diversity, non-misleading first-frame promise, hashtag restraint, realistic-AI disclosure decision, rights/IP/likeness checks, human-value evidence, anti-mass-production similarity, and sponsored disclosure evidence.
- [ ] **Step 2: Run** tests and confirm RED.
- [ ] **Step 3: Implement builders.** Return raw evidence only; do not permit producer-authored PASS overrides for recomputed downstream policy gates.
- [ ] **Step 4: Re-run tests** and confirm GREEN.
- [ ] **Step 5: Commit** `feat: add packaging and compliance evidence builder`.

### Task 6: Complete VNext ProducerJob assembler and render handoff

**Files:**
- Create: `src/cimos_control/autonomous_producer.py`
- Modify: `src/cimos_control/render_contract.py`
- Modify: `src/cimos_control/render_cli.py`
- Test: `tests/test_autonomous_producer.py`
- Test: `tests/test_producer_render_handoff.py`

**Interfaces:**
- Consumes: all Producer v1 stage plans.
- Produces: a complete dict accepted by `RenderJob.from_dict()` without manual field edits.

- [ ] **Step 1: Write failing end-to-end contract tests** for at least DAAS-BUSINESS, DAAS-FINANCE and DAAS-ANIMATIONS. Verify invalid rights/disclosure/duplicate cases stop before render.
- [ ] **Step 2: Run** tests and confirm RED.
- [ ] **Step 3: Implement assembler** with bounded regeneration states and durable blocked reasons.
- [ ] **Step 4: Run full relevant unit suite** and confirm GREEN.
- [ ] **Step 5: Commit** `feat: assemble complete autonomous VNext render jobs`.

### Task 7: GitHub Actions Producer workflow

**Files:**
- Create: `.github/workflows/cimos-producer-v1.yml`
- Create: `src/cimos_control/producer_cli.py`
- Test: `tests/test_producer_cli.py`

**Interfaces:**
- Consumes: one serialized `NEXT_REQUIRED` demand/context payload.
- Produces: `producer-job.json`, telemetry summary and nonzero exit on fail-closed rejection.

- [ ] **Step 1: Write failing CLI tests** for valid output, malformed demand, blocked policy case and deterministic idempotent content ID.
- [ ] **Step 2: Run** tests and confirm RED.
- [ ] **Step 3: Implement CLI/workflow** with artifact emission and no publishing side effect.
- [ ] **Step 4: Run CI locally through pytest and GitHub Actions validation**; confirm GREEN.
- [ ] **Step 5: Commit** `ci: add CIMOS Autonomous Producer v1 workflow`.

### Task 8: Live Make demand claim, dispatch and completion wiring

**Systems:**
- `ProductionDemand` Google Sheet
- Make scenario `6157903` rolling replenishment
- New or dedicated Producer v1 dispatch scenario if separation is cleaner
- Existing render-completion scenario `6092351`

**Interfaces:**
- Consumes: `NEXT_REQUIRED` rows.
- Produces state transitions: `PRODUCER_CLAIMED -> ... -> RENDER_PENDING`, GitHub dispatch correlation, durable blocked reason, and exactly-once replacement demand.

- [ ] **Step 1: Add explicit demand columns** for claim token, producer run ID, producer stage, attempts, blocked reason, generated content ID, render handoff ID and scheduled video ID.
- [ ] **Step 2: Patch Make with an idempotent claim filter**: only claim `NEXT_REQUIRED` when queue depth is below target and no active claim exists for the channel/demand key.
- [ ] **Step 3: Dispatch Producer workflow** and persist correlation IDs.
- [ ] **Step 4: Ingest producer completion** and advance only valid jobs to renderer; failures persist reasons and bounded retry count.
- [ ] **Step 5: Controlled live test** with one seeded channel; prove no duplicate demand/job is produced on rerun.
- [ ] **Step 6: Commit/config snapshot evidence** and record scenario IDs/execution IDs.

### Task 9: Rolling one-video-ahead replenishment and scheduling proof

**Systems/Files:**
- Modify producer/replenishment tests as needed.
- Make `6157903` or successor production scenario.
- Native YouTube scheduler `6132075`.

**Interfaces:**
- Consumes: provider-confirmed public/scheduled status.
- Produces: exactly one replacement demand and maintains target buffer 1.

- [ ] **Step 1: Test state-machine rules** for scheduled buffer, publish decrement, exactly-one replacement, and no overproduction.
- [ ] **Step 2: Run controlled provider-state test** for one non-animation channel.
- [ ] **Step 3: Verify next compliant video reaches YouTube privately scheduled** with real provider video ID/publishAt.
- [ ] **Step 4: Verify public transition creates one successor demand.**
- [ ] **Step 5: Expand demand coverage to all 15 active channels only after one-channel proof passes.**

### Task 10: DAAS Animations production proof

**Systems/Files:**
- Producer v1 animation path.
- Existing dedicated animation renderer.
- Make render completion/publisher gates.

**Interfaces:**
- Consumes: Animations `NEXT_REQUIRED`.
- Produces: real story-scene media with synchronized voice/captions, BGM/SFX and series segmentation metadata.

- [ ] **Step 1: Generate one real animation job** with 6+ story-matched scenes and required provenance.
- [ ] **Step 2: Render it through the production renderer.**
- [ ] **Step 3: Measure FINAL AV and semantic/story asset coverage.**
- [ ] **Step 4: Schedule privately on DAAS Animations only if every gate passes.**
- [ ] **Step 5: Verify provider ID and publishAt; do not reactivate the old static claim generator.**

### Task 11: Full regression, policy failure tests and production rollout

**Files/Systems:**
- Entire pytest suite and all CI workflows.
- Make production scenarios and inventory/demand sheets.

**Interfaces:**
- Consumes: completed tasks 1-10.
- Produces: evidence-backed Producer v1 production release.

- [ ] **Step 1: Run full pytest suite** and require zero failures.
- [ ] **Step 2: Run CIMOS Control Plane CI, QUALITY VNext CI and Canary** on the release branch.
- [ ] **Step 3: Execute negative tests** for duplicate hook, template-only editing, unknown rights, missing AI disclosure decision, real-person likeness without consent, and sponsored content without disclosure; each must stop before render/publish.
- [ ] **Step 4: Controlled production rollout** first to one non-animation channel plus DAAS Animations; verify no duplicate posting.
- [ ] **Step 5: Expand to all 15 channels** only when the controlled proof is green.
- [ ] **Step 6: Record final business assertions:** demand claimed, content ID, stage, render ID, YouTube video ID/publishAt, scheduled-buffer depth and replacement-demand state.

## Self-review results

- Spec coverage: every design section maps to Tasks 1-11; no omitted publishing, compliance, language, observability or failure-state requirement.
- Placeholder scan: no TODO/TBD implementation placeholders.
- Type/interface consistency: Task outputs feed the next task explicitly; final assembler targets existing `RenderJob.from_dict()`.
- Safety: rollout is staged; no direct publisher bypass; no fake human review; no community-post provider claims.
