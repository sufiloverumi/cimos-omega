# Hosted FFmpeg Renderer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a hosted GitHub Actions FFmpeg worker plus Make-side render job control so CIMOS can turn narration/render manifests into validated 1080x1920 MP4s and place them into the existing READY publish queue without Creatomate or a local computer.

**Architecture:** GitHub Actions provides ephemeral Linux compute with FFmpeg/ffprobe. Make remains the stateful bridge: it claims one render job, provides a signed job payload, accepts the completed MP4 callback, uploads the result to Drive, validates callback identity/evidence, and writes the publish queue row to READY. The existing three scheduled Make publishers remain unchanged.

**Tech Stack:** Python 3.12, standard library, FFmpeg/ffprobe on `ubuntu-latest`, pytest, GitHub Actions, Make webhooks/scenarios, Google Drive/Sheets.

**Spec:** `docs/superpowers/specs/2026-08-29-hosted-ffmpeg-renderer-design.md`

## Global Constraints

- Creatomate must not be required.
- Output must be exactly 1080x1920, H.264 video, AAC audio, with an audio stream and non-zero duration/file size.
- A render completion cannot enter READY unless measured render evidence passes validation.
- Duplicate/stale callbacks must never create duplicate READY rows or duplicate publishes.
- The existing scheduled publisher remains the only release surface.
- No active webhook URLs or shared secrets may be committed to the repository.
- Four channel profiles must remain materially differentiated; cosmetic-only clones are not allowed.
- Recurring render polling remains disabled until a controlled canary passes.

---

### Task 1: Define the render job and render evidence contracts

**Files:**
- Create: `src/cimos_control/render_contract.py`
- Create: `tests/test_render_contract.py`

**Interfaces:**
- Produces: `RenderJob.from_dict(data) -> RenderJob`, `RenderEvidence.from_ffprobe(data, output_path) -> RenderEvidence`, `RenderContractError`.
- Later tasks consume these types for validation and worker execution.

- [ ] **Step 1: Write failing tests** covering missing `content_id`, missing `claim_token`, invalid `publish_slot`, invalid channel key, and ffprobe evidence that is not 1080x1920/H.264/with-audio.
- [ ] **Step 2: Run** `python -m pytest tests/test_render_contract.py -v` and verify failure because the module does not exist.
- [ ] **Step 3: Implement** frozen dataclasses with strict input validation. `RenderJob` fields: `content_id`, `channel_key`, `voice_url`, `script`, `scene_manifest`, `visual_profile`, `title`, `description`, `publish_slot`, `attempt`, `claim_token`. `RenderEvidence` fields: `width`, `height`, `video_codec`, `audio_codec`, `has_audio`, `duration_seconds`, `file_size`, `output_path`; add `passed` property requiring 1080x1920, H.264, audio present, duration > 0, file size > 0.
- [ ] **Step 4: Run** the focused test and verify PASS.
- [ ] **Step 5: Commit** `feat: add hosted render contracts`.

### Task 2: Build deterministic FFmpeg command generation

**Files:**
- Create: `src/cimos_control/render_worker.py`
- Create: `tests/test_render_worker.py`

**Interfaces:**
- Consumes: `RenderJob`, `RenderEvidence`.
- Produces: `build_ffmpeg_command(job, voice_path, output_path) -> list[str]`, `probe_output(path) -> RenderEvidence`, `render_job(job, work_dir) -> RenderEvidence`.

- [ ] **Step 1: Write failing tests** asserting the command includes 1080x1920 scaling/padding, H.264 (`libx264`), AAC audio, 30fps, shortest duration behavior, and channel-profile-specific drawtext/background parameters.
- [ ] **Step 2: Run** `python -m pytest tests/test_render_worker.py -v` and verify failure.
- [ ] **Step 3: Implement** command construction using only validated job fields. For v1, generate deterministic backgrounds/text/caption overlays from `visual_profile` and `scene_manifest`; do not require third-party visual APIs.
- [ ] **Step 4: Add ffprobe parsing** using JSON output from `ffprobe -show_streams -show_format -of json` and map it into `RenderEvidence`.
- [ ] **Step 5: Run** focused tests and verify PASS.
- [ ] **Step 6: Commit** `feat: add ffmpeg render worker`.

### Task 3: Add a worker CLI suitable for GitHub Actions

**Files:**
- Create: `src/cimos_control/render_cli.py`
- Create: `tests/test_render_cli.py`
- Modify: `pyproject.toml`

**Interfaces:**
- Consumes environment variables `CIMOS_RENDER_JOB_JSON`, `CIMOS_RENDER_COMPLETE_URL`, `CIMOS_RENDER_SHARED_SECRET`.
- Produces a rendered MP4, an evidence JSON file, and an authenticated multipart callback to Make.

- [ ] **Step 1: Write failing tests** for missing env vars, malformed job JSON, render failure exit code, QA failure exit code, and callback metadata construction.
- [ ] **Step 2: Run** `python -m pytest tests/test_render_cli.py -v` and verify failure.
- [ ] **Step 3: Implement** the CLI using standard-library `urllib.request` for downloads/callbacks and `subprocess.run` for FFmpeg/ffprobe. The callback must include `content_id`, `attempt`, `claim_token`, measured evidence JSON, and MP4 bytes. Use `Authorization: Bearer <secret>` without logging the secret.
- [ ] **Step 4: Add** a console script entry point `cimos-render-worker = "cimos_control.render_cli:main"` in `pyproject.toml`.
- [ ] **Step 5: Run** focused tests and verify PASS.
- [ ] **Step 6: Commit** `feat: add hosted render worker cli`.

### Task 4: Add the GitHub Actions hosted renderer workflow

**Files:**
- Create: `.github/workflows/hosted-renderer.yml`
- Create: `tests/test_hosted_renderer_workflow.py`

**Interfaces:**
- Consumes GitHub Actions secrets `CIMOS_RENDER_CLAIM_URL`, `CIMOS_RENDER_COMPLETE_URL`, `CIMOS_RENDER_SHARED_SECRET`.
- Produces one claimed render attempt per run; uploads debug artifacts only on failure.

- [ ] **Step 1: Write a failing workflow-structure test** that loads the YAML text and asserts `workflow_dispatch` exists, the scheduled trigger is absent or disabled for v1, `ffmpeg` is installed/available, Python 3.12 is configured, claim URL is read from secrets, and the worker command is invoked.
- [ ] **Step 2: Run** `python -m pytest tests/test_hosted_renderer_workflow.py -v` and verify failure.
- [ ] **Step 3: Implement** a manual-only `workflow_dispatch` workflow for the canary phase. The job calls the Make claim endpoint with the shared secret; if no job is returned it exits 0; otherwise exports the returned JSON as `CIMOS_RENDER_JOB_JSON` and invokes `cimos-render-worker`.
- [ ] **Step 4: Configure** failure artifact upload for worker logs/evidence while excluding secrets and media when not needed.
- [ ] **Step 5: Run** the focused workflow test and verify PASS.
- [ ] **Step 6: Commit** `feat: add github hosted renderer workflow`.

### Task 5: Add render-state helpers to the control plane

**Files:**
- Modify: `src/cimos_control/domain.py`
- Modify: `src/cimos_control/state_machine.py`
- Create: `tests/test_render_states.py`

**Interfaces:**
- Adds explicit operational render statuses without breaking the existing high-level state machine.
- Produces `RenderAttemptState` enum values: `RENDER_PENDING`, `RENDER_CLAIMED`, `RENDERED`, `RENDER_REJECTED`, `RENDER_FAILED`, `RENDER_TIMEOUT`, `QA_FAIL`.

- [ ] **Step 1: Write failing tests** for allowed render-attempt lifecycle and terminal duplicate/stale handling semantics.
- [ ] **Step 2: Run** `python -m pytest tests/test_render_states.py -v` and verify failure.
- [ ] **Step 3: Implement** the enum/data structure independently of the existing `ContentState` lifecycle so current orchestrator tests remain compatible.
- [ ] **Step 4: Run** `python -m pytest tests/test_render_states.py tests/test_state_machine.py tests/test_orchestrator.py -v` and verify PASS.
- [ ] **Step 5: Commit** `feat: model hosted render attempt states`.

### Task 6: Extend CI to cover the hosted-renderer branch

**Files:**
- Modify: `.github/workflows/control-plane-ci.yml`

**Interfaces:**
- Produces CI coverage for pushes to `feat/hosted-ffmpeg-renderer` and all pull requests.

- [ ] **Step 1: Update** the push branch list to include `feat/hosted-ffmpeg-renderer`.
- [ ] **Step 2: Keep** Python 3.12 and `python -m pytest -v` as the full-suite gate.
- [ ] **Step 3: Commit** `ci: validate hosted renderer branch`.

### Task 7: Build the Make render-claim scenario, inactive

**Make scenario:** `CIMOS 4CH — RENDER CLAIM v1`

**Interfaces:**
- Trigger: authenticated generic webhook.
- Reads render-control rows.
- Claims at most one `RENDER_PENDING` job and changes it to `RENDER_CLAIMED` before returning the payload.
- Returns empty/no-job response when no eligible job exists.

- [ ] **Step 1: Use Make `app_find` and `module_spec`** for Webhook, Sheets row search/update, and webhook response modules.
- [ ] **Step 2: Create** the scenario inactive with authentication check first.
- [ ] **Step 3: Configure** selection for only `RENDER_PENDING` rows and a one-job limit.
- [ ] **Step 4: Configure** claim writeback containing `attempt`, generated/assigned `claim_token`, claimed timestamp, and status `RENDER_CLAIMED` before response.
- [ ] **Step 5: Test** with a synthetic non-publish row and verify exactly one row transitions to claimed.

### Task 8: Build the Make render-completion scenario, inactive

**Make scenario:** `CIMOS 4CH — RENDER COMPLETE v1`

**Interfaces:**
- Trigger: authenticated generic webhook accepting multipart file + metadata.
- Validates `content_id`, `attempt`, `claim_token`, dimensions/codecs/audio/duration/file size.
- Uploads valid MP4 to Drive.
- Updates the existing publish queue to `READY` exactly once.

- [ ] **Step 1: Discover/spec** webhook, Drive upload, Sheets search/update/add-row modules before creation.
- [ ] **Step 2: Create** the scenario inactive.
- [ ] **Step 3: Reject** wrong secret, unknown `content_id`, wrong attempt/token, already-completed jobs, and failed render evidence.
- [ ] **Step 4: Upload** the MP4 to Drive only after identity/evidence checks pass.
- [ ] **Step 5: Write** `drive_file_id`, render evidence, and render status to the render-control row.
- [ ] **Step 6: Upsert** one existing publish-queue row to `READY` with its original `channel_key`, `publish_slot`, title, and description. Never invoke YouTube from this scenario.
- [ ] **Step 7: Test** duplicate completion callback and verify it does not create a second READY item.

### Task 9: Controlled hosted-render canary

**Files/Systems:** GitHub Actions, Make claim/completion scenarios, Drive, publish queue.

- [ ] **Step 1: Keep recurring workflow scheduling disabled.**
- [ ] **Step 2: Add one non-publish canary render row with a known narration URL and channel visual profile.
- [ ] **Step 3: Manually dispatch** `hosted-renderer.yml` after the required GitHub secrets are present.
- [ ] **Step 4: Verify** GitHub Actions success and inspect worker evidence.
- [ ] **Step 5: Verify** Drive contains the MP4 and measured QA is 1080x1920, H.264/AAC, audio present, non-zero duration/file size.
- [ ] **Step 6: Verify** Make moved the job to READY exactly once and did not publish immediately.
- [ ] **Step 7: Only then** run one real channel canary through an existing scheduled publisher and independently verify the resulting YouTube channel/video identity.

### Task 10: Enable recurring render polling only after canary proof

**Files:**
- Modify: `.github/workflows/hosted-renderer.yml`

- [ ] **Step 1: Add** a conservative cron schedule after the full canary is verified. Use no more than one claim per workflow run.
- [ ] **Step 2: Keep** `workflow_dispatch` for controlled manual diagnostics.
- [ ] **Step 3: Run** full CI.
- [ ] **Step 4: Review** execution history for duplicate claims/callbacks and confirm none occurred.
- [ ] **Step 5: Commit** `feat: enable hosted render polling`.

### Task 11: Verification, review, and merge readiness

- [ ] **Step 1: Run** the full repository test suite in CI and require zero failures.
- [ ] **Step 2: Run** the hosted render canary and collect fresh evidence from GitHub Actions, Make, Drive, and YouTube verification.
- [ ] **Step 3: Invoke** `superpowers:requesting-code-review` and address any material findings.
- [ ] **Step 4: Invoke** `superpowers:verification-before-completion` before any claim that the end-to-end factory is autonomous.
- [ ] **Step 5: Open** a PR from `feat/hosted-ffmpeg-renderer` to `main`; do not merge until CI and canary evidence are clean.
