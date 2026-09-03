# Project 2 Production Control Plane Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace Project 2's static canary claim with a durable, idempotent QA-approved job ledger that renders, verifies R2, fans out to Buffer, and records route-level delivery status.

**Architecture:** Google Sheets in Make is the durable control plane and owns job/route state. GitHub Actions remains a stateless FFmpeg worker: it claims one ready record, renders only its claimed payload, verifies R2, and posts completion metadata to Make. Make owns idempotent Buffer fan-out and status recording.

**Tech Stack:** Python 3.12, pytest, GitHub Actions, FFmpeg, Cloudflare R2, Make webhooks/Google Sheets/HTTP, Buffer GraphQL API.

**Spec:** `docs/superpowers/specs/2026-09-03-project2-production-control-plane-design.md`

## Global Constraints

- Project 2 routes are YouTube, Facebook, and TikTok only; Instagram is excluded.
- Each master is 1080×1920, H.264/AAC, 30 fps, and exactly 60 seconds.
- A route publishes only after R2 public HTTP 200 verification.
- An item must have all QA gates passed before state `READY_TO_RENDER`.
- No current Buffer queued or sent post may be edited.
- `content_id + channel` is immutable and idempotent.
- Failed QA, missing source metadata, canary content, or invalid R2 evidence must fail closed.

---

## File Structure

| Path | Responsibility |
|---|---|
| `src/cimos_control/job_ledger.py` | Typed job/route state, validation, transition and idempotency helpers |
| `src/cimos_control/render_contract.py` | Render-claim and render-completion payload contracts |
| `src/cimos_control/render_worker.py` | Render callback with explicit evidence and terminal error data |
| `tests/test_job_ledger.py` | Job-state and idempotency unit tests |
| `tests/test_render_contract.py` | Claim/completion contract tests |
| `.github/workflows/hosted-renderer.yml` | Claim, render, R2 verify, completion callback |
| `docs/ops/project2-production-runbook.md` | Make scenario identifiers, Sheets schema, operator recovery procedure |
| `docs/superpowers/plans/2026-09-03-project2-production-control-plane.md` | This plan |

### Task 1: Typed production job and route state

**Files:**
- Create: `src/cimos_control/job_ledger.py`
- Create: `tests/test_job_ledger.py`
- Modify: `src/cimos_control/render_contract.py`

**Interfaces:**
- Produces: `JobState`, `RouteState`, `ProductionJob`, `RouteJob`, `claim_job(job, token, now)`, `complete_render(job, evidence, r2_url)`, `create_route_jobs(job)`.
- Consumes: `RenderEvidence` from `render_contract.py`.

- [ ] **Step 1: Write failing state-transition tests**

```python
from datetime import datetime, timezone
import pytest
from cimos_control.job_ledger import JobState, ProductionJob, claim_job

def test_claim_transitions_only_ready_job_and_sets_lease():
    job = ProductionJob.ready(content_id="P2-001", payload={"voice_url": "https://example.test/v.mp3"})
    claimed = claim_job(job, "lease-1", datetime(2026, 9, 3, tzinfo=timezone.utc))
    assert claimed.state is JobState.RENDERING
    assert claimed.claim_token == "lease-1"

def test_claim_rejects_canary_or_non_ready_job():
    job = ProductionJob.ready(content_id="CANARY-001", payload={"voice_url": "https://example.test/v.mp3"})
    with pytest.raises(ValueError, match="canary"):
        claim_job(job, "lease-1", datetime.now(timezone.utc))
```

- [ ] **Step 2: Run the tests**

Run: `pytest tests/test_job_ledger.py -v`  
Expected: FAIL because `cimos_control.job_ledger` does not exist.

- [ ] **Step 3: Implement minimal typed state model**

```python
class JobState(StrEnum):
    READY_TO_RENDER = "READY_TO_RENDER"
    RENDERING = "RENDERING"
    R2_VERIFIED = "R2_VERIFIED"
    ROUTE_PENDING = "ROUTE_PENDING"
    SENT = "SENT"
    RETRY = "RETRY"
    HOLD = "HOLD"
    DEAD_LETTER = "DEAD_LETTER"
```

Implement immutable `content_id`, canary rejection, active-lease rejection, and three independent `RouteJob` records for YouTube/Facebook/TikTok.

- [ ] **Step 4: Run the focused test suite**

Run: `pytest tests/test_job_ledger.py -v`  
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/cimos_control/job_ledger.py src/cimos_control/render_contract.py tests/test_job_ledger.py
git commit -m "feat: add Project 2 production job ledger contract"
```

### Task 2: Enforce production claim and completion payloads

**Files:**
- Modify: `src/cimos_control/render_contract.py`
- Create: `tests/test_render_contract.py`

**Interfaces:**
- Consumes: `ProductionJob` payload fields.
- Produces: `RenderClaimPayload.from_dict(payload)` and `RenderCompletionPayload.from_dict(payload)`.

- [ ] **Step 1: Write failing payload validation tests**

```python
import pytest
from cimos_control.render_contract import RenderClaimPayload

def test_claim_payload_requires_qa_pass_and_metadata():
    with pytest.raises(ValueError, match="quality_gates"):
        RenderClaimPayload.from_dict({"content_id": "P2-001"})

def test_claim_payload_rejects_publish_canary():
    with pytest.raises(ValueError, match="canary"):
        RenderClaimPayload.from_dict({
            "content_id": "P2-CANARY-1",
            "voice_url": "https://example.test/v.mp3",
            "script": "valid script",
            "title": "CANARY",
            "description": "test",
            "quality_gates": {"VOICE_QA": "PASS"},
        })
```

- [ ] **Step 2: Run the tests**

Run: `pytest tests/test_render_contract.py -v`  
Expected: FAIL because `RenderClaimPayload` is missing.

- [ ] **Step 3: Implement payload contracts**

Require: `content_id`, `claim_token`, `voice_url`, `script`, `title`, `description`, `quality_gates`, and all required QA gate values `PASS`. Completion requires exact render evidence plus a public HTTPS R2 URL.

- [ ] **Step 4: Run contract and legacy render tests**

Run: `pytest tests/test_render_contract.py tests/test_render_completion_vnext.py tests/test_render_worker_v5.py -v`  
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/cimos_control/render_contract.py tests/test_render_contract.py
git commit -m "feat: validate production render claims and completions"
```

### Task 3: Build the durable Make job ledger and atomic claim

**Files:**
- Create: `docs/ops/project2-production-runbook.md`

**Interfaces:**
- Input: QA-approved Google Sheets row with `Current_State=READY_TO_RENDER`.
- Output: one JSON payload matching `RenderClaimPayload`, then same row set to `RENDERING` with `claim_token` and `claimed_at`.

- [ ] **Step 1: Create the Google Sheets tabs and headers through the existing CIMOS control workbook**

Create `MASTER_JOBS` columns: `content_id, Current_State, claim_token, claimed_at, retry_count, next_attempt_at, voice_url, script, title, description, visual_profile_json, quality_gates_json, r2_url, render_evidence_json, last_error`.

Create `ROUTE_JOBS` columns: `content_id, channel, route_state, buffer_post_id, external_link, retry_count, last_error, updated_at`.

- [ ] **Step 2: Configure a new Make webhook scenario named `PROJECT2 — PRODUCTION RENDER CLAIM v1`**

Modules:
1. Custom webhook.
2. Google Sheets search for exactly one row where `Current_State=READY_TO_RENDER` and `next_attempt_at` is empty or due.
3. Google Sheets update the selected row to `RENDERING`, with a generated `claim_token` and UTC timestamp.
4. Webhook response with the full typed claim JSON.

- [ ] **Step 3: Validate the claim with a synthetic HOLD row and one QA-approved row**

Expected behavior:
- HOLD row returns HTTP 204.
- QA-approved row returns one payload and becomes `RENDERING`.
- A second immediate claim returns HTTP 204.

- [ ] **Step 4: Record the scenario ID, webhook secret method, and exact headers in the runbook**

Document only secret *names*, never secret values.

- [ ] **Step 5: Commit runbook documentation**

```bash
git add docs/ops/project2-production-runbook.md
git commit -m "docs: add Project 2 production ledger runbook"
```

### Task 4: Replace static canary claim in GitHub Actions

**Files:**
- Modify: `.github/workflows/hosted-renderer.yml`
- Modify: `src/cimos_control/render_worker.py`
- Modify: `tests/test_render_worker_v5.py`

**Interfaces:**
- Consumes: `CIMOS_PRODUCTION_RENDER_CLAIM_URL`, `CIMOS_RENDER_SHARED_SECRET`.
- Produces: validated completion payload to `CIMOS_PRODUCTION_RENDER_COMPLETE_URL`.

- [ ] **Step 1: Write a failing workflow contract test**

```python
def test_worker_completion_includes_claim_token_and_public_r2_url():
    payload = build_completion_payload(job, evidence, "https://example.r2.dev/vnext/P2-001.mp4")
    assert payload["content_id"] == "P2-001"
    assert payload["claim_token"] == job.claim_token
    assert payload["r2_url"].startswith("https://")
```

- [ ] **Step 2: Run the test**

Run: `pytest tests/test_render_worker_v5.py -v`  
Expected: FAIL because production completion builder is missing.

- [ ] **Step 3: Implement the smallest worker and workflow change**

- Replace `CIMOS_RENDER_CLAIM_URL` use with the production claim secret.
- Preserve HTTP 204 only for a truly empty ledger.
- Render only a validated `RenderClaimPayload`.
- Upload and verify R2 before callback.
- Send completion only after public R2 HTTP 200.
- Include `content_id`, `claim_token`, exact evidence, metadata, and `r2_url`.

- [ ] **Step 4: Run tests**

Run: `pytest tests/test_render_worker_v5.py tests/test_render_contract.py -v`  
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add .github/workflows/hosted-renderer.yml src/cimos_control/render_worker.py tests/test_render_worker_v5.py
git commit -m "feat: connect hosted renderer to production claim ledger"
```

### Task 5: Build idempotent Buffer fan-out and status verification

**Files:**
- Modify: `docs/ops/project2-production-runbook.md`

**Interfaces:**
- Input: valid render-completion JSON.
- Output: exactly three `ROUTE_JOBS`; each has `PENDING → PROCESSING → SENT|RETRY|DEAD_LETTER`.

- [ ] **Step 1: Configure a Make webhook scenario named `PROJECT2 — PRODUCTION RENDER COMPLETE v1`**

Modules:
1. Custom webhook receiving completion JSON.
2. Validate content ID, claim token, R2 URL, 1080×1920, H.264/AAC, 30fps, 60-second evidence, and every QA pass.
3. Update `MASTER_JOBS` to `R2_VERIFIED`.
4. Search `ROUTE_JOBS` for each `content_id + channel`; create only if absent.
5. Reuse the existing authenticated Buffer HTTP configuration for YouTube, Facebook, and TikTok.
6. Persist returned Buffer post IDs and mark each route `PROCESSING`.

- [ ] **Step 2: Configure `PROJECT2 — BUFFER ROUTE VERIFIER v1`**

For every PROCESSING route:
- Query Buffer by stored post ID.
- Record `SENT` only on Buffer `sent`.
- Retain TikTok `sending` as `PROCESSING`.
- Store the platform error and bounded retry time on `error`.

- [ ] **Step 3: Prove idempotency**

Send the same completion payload twice.  
Expected: only three Buffer posts total; second delivery only updates the existing route records.

- [ ] **Step 4: Record scenario IDs and recovery rules in the runbook**

Include: 429 backoff, max retry count, dead-letter recovery, and an operator rule that retries never create a new Buffer post ID.

- [ ] **Step 5: Commit runbook changes**

```bash
git add docs/ops/project2-production-runbook.md
git commit -m "docs: define Project 2 Buffer fan-out recovery"
```

### Task 6: Controlled production proof and graduation

**Files:**
- Modify: `docs/ops/project2-production-runbook.md`

**Interfaces:**
- Input: one QA-approved, non-canary job.
- Output: recorded proof for claim, render, R2, all three Buffer posts, and final route states.

- [ ] **Step 1: Insert one QA-approved production row**

Use a new, never-published `content_id`; do not reuse VN-001 or any existing Buffer asset.

- [ ] **Step 2: Trigger the hosted renderer once**

Expected evidence:
- one row transitions `READY_TO_RENDER → RENDERING`;
- workflow performs actual render rather than a skipped job;
- R2 returns HTTP 200 for the output key.

- [ ] **Step 3: Verify Buffer fan-out**

Expected evidence:
- exactly one YouTube, one Facebook, and one TikTok Buffer post;
- all post IDs persisted in `ROUTE_JOBS`;
- no modification to previous queue entries.

- [ ] **Step 4: Verify terminal states**

YouTube/Facebook must reach `SENT`. TikTok remains `PROCESSING` until its Buffer post becomes `sent` or `error`.

- [ ] **Step 5: Run the full Python suite**

Run: `pytest -q`  
Expected: PASS.

- [ ] **Step 6: Commit graduation evidence and update the runbook**

```bash
git add docs/ops/project2-production-runbook.md
git commit -m "docs: record Project 2 production proof"
```

## Self-review

- Spec coverage: Tasks 1–2 cover typed states and QA gates; Task 3 covers atomic durable claim; Task 4 covers render/R2 completion; Task 5 covers three-route idempotent Buffer fan-out and verification; Task 6 covers end-to-end graduation.
- Placeholder scan: no deferred implementation markers or unnamed interfaces.
- Type consistency: `content_id`, `claim_token`, `r2_url`, and route states are used consistently across all tasks.
