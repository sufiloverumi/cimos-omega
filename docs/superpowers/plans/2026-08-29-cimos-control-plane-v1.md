# CIMOS Control Plane v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a durable, pilot-first CIMOS Control Plane that drives one content lane from idea through verified publication, analytics, optimization, and graduation evidence.

**Architecture:** Implement a Python 3.12 package with a versioned domain state machine, a SQLite-backed repository, idempotent orchestration, provider adapter protocols, hard QA/public-verification gates, normalized analytics, an append-only audit trail, and configurable pilot graduation logic. Provider-specific integrations remain behind interfaces so Make, Viewmax, Creatomate, Buffer, YouTube, R2, or future replacements can change without rewriting the control-plane core.

**Tech Stack:** Python 3.12, standard-library `sqlite3`, `dataclasses`, `enum`, `typing.Protocol`, `json`, `uuid`, `datetime`, `unittest.mock`; pytest 8.x for tests; GitHub Actions for CI.

**Spec:** `docs/superpowers/specs/2026-08-29-cimos-control-plane-v1-design.md`

## Global Constraints

- One pilot channel and one content lane only for v1.
- `scheduled`, `sent`, `rendered`, and `publish-requested` are never treated as `PUBLIC_VERIFIED`.
- No manual status override may bypass required evidence.
- No expansion before automated pilot graduation.
- Retries are bounded; no hidden infinite loops.
- No provider stores authoritative global workflow state.
- No success claim without evidence in the audit chain.
- No credentials or tokens committed to Git.
- Core domain modules must not import provider SDKs.
- Persistence must be replaceable behind repository interfaces.
- Graduation thresholds must be configuration values, not hard-coded policy spread across modules.

---

## Planned File Structure

- `pyproject.toml` — package metadata, Python version, pytest configuration.
- `src/cimos_control/__init__.py` — package exports/version.
- `src/cimos_control/domain.py` — canonical enums and immutable domain records.
- `src/cimos_control/state_machine.py` — legal transition table and transition validation.
- `src/cimos_control/repository.py` — repository protocol.
- `src/cimos_control/sqlite_repository.py` — SQLite schema and persistence implementation.
- `src/cimos_control/audit.py` — append-only audit event service.
- `src/cimos_control/adapters.py` — provider-neutral adapter protocols and normalized results.
- `src/cimos_control/retry.py` — error classification and retry policy.
- `src/cimos_control/qa.py` — hard QA gate and QA result model helpers.
- `src/cimos_control/verification.py` — public verification service.
- `src/cimos_control/analytics.py` — analytics normalization and ingestion service.
- `src/cimos_control/optimizer.py` — measured-evidence-to-next-decision logic.
- `src/cimos_control/graduation.py` — pilot graduation evaluation.
- `src/cimos_control/orchestrator.py` — single next-action engine.
- `src/cimos_control/cli.py` — minimal operator view: state, next action, health, graduation progress.
- `tests/` — one focused test module per component plus end-to-end fake-adapter flow.
- `.github/workflows/ci.yml` — lint-free minimal CI running Python 3.12 tests.

---

### Task 1: Package skeleton and canonical domain model

**Files:**
- Create: `pyproject.toml`
- Create: `src/cimos_control/__init__.py`
- Create: `src/cimos_control/domain.py`
- Create: `tests/test_domain.py`

**Interfaces:**
- Produces: `ContentState`, `HealthStatus`, `ErrorKind`, `ContentJob`, `StateTransition`, `QAResult`, `VerificationRecord`, `AnalyticsSnapshot`, `OptimizationDecision`, `AuditEvent`, `GraduationConfig`, `GraduationResult`.

- [ ] **Step 1: Write the failing domain tests**

```python
from dataclasses import FrozenInstanceError
from cimos_control.domain import ContentJob, ContentState, GraduationConfig


def test_new_content_job_starts_at_idea():
    job = ContentJob.new(pilot_id="pilot-1", channel_id="channel-1")
    assert job.state is ContentState.IDEA
    assert job.retry_count == 0
    assert job.content_id


def test_content_job_is_immutable():
    job = ContentJob.new(pilot_id="pilot-1", channel_id="channel-1")
    try:
        job.state = ContentState.PRODUCING
        raised = False
    except FrozenInstanceError:
        raised = True
    assert raised


def test_graduation_defaults_match_v1_policy():
    cfg = GraduationConfig()
    assert cfg.minimum_attempts == 20
    assert cfg.minimum_verified_rate == 0.95
    assert cfg.require_all_claimed_published_verified is True
```

- [ ] **Step 2: Run the tests and verify failure**

Run: `python -m pytest tests/test_domain.py -v`

Expected: import failure because `cimos_control.domain` does not exist.

- [ ] **Step 3: Implement the domain records**

Implement `ContentState` with exactly these values: `IDEA`, `PRODUCING`, `PRODUCED`, `QA_PENDING`, `QA_PASS`, `QA_FAIL`, `RENDERING`, `RENDERED`, `PUBLISH_REQUESTED`, `PUBLISHING`, `PUBLIC_VERIFIED`, `ANALYTICS_PENDING`, `MEASURED`, `OPTIMIZED`, `RETRY_WAIT`, `FAILED_TERMINAL`.

Implement frozen dataclasses for the records named above. `ContentJob.new()` must generate a UUID string, UTC-aware timestamps, `retry_count=0`, and `state=IDEA`. `GraduationConfig` defaults must be: `minimum_attempts=20`, `minimum_verified_rate=0.95`, `require_all_claimed_published_verified=True`, `require_no_critical_defects=True`, `require_no_avoidable_policy_violations=True`, `require_no_retry_duplicates=True`, `require_clean_reconciliation=True`.

- [ ] **Step 4: Run the domain tests**

Run: `python -m pytest tests/test_domain.py -v`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml src/cimos_control/__init__.py src/cimos_control/domain.py tests/test_domain.py
git commit -m "feat: add CIMOS control plane domain model"
```

---

### Task 2: Authoritative state machine and append-only audit trail

**Files:**
- Create: `src/cimos_control/state_machine.py`
- Create: `src/cimos_control/audit.py`
- Create: `tests/test_state_machine.py`
- Create: `tests/test_audit.py`

**Interfaces:**
- Consumes: `ContentState`, `ContentJob`, `StateTransition`, `AuditEvent`.
- Produces: `StateMachine.can_transition(from_state, to_state) -> bool`, `StateMachine.transition(job, to_state, actor, evidence_ref, correlation_id) -> tuple[ContentJob, StateTransition]`, `AuditSink.append(event) -> None`.

- [ ] **Step 1: Write failing transition tests**

```python
import pytest
from cimos_control.domain import ContentJob, ContentState
from cimos_control.state_machine import InvalidTransition, StateMachine


def test_valid_idea_to_producing_transition():
    job = ContentJob.new("pilot-1", "channel-1")
    updated, transition = StateMachine().transition(
        job, ContentState.PRODUCING, "orchestrator", "production-request", "corr-1"
    )
    assert updated.state is ContentState.PRODUCING
    assert transition.from_state is ContentState.IDEA
    assert transition.to_state is ContentState.PRODUCING


def test_invalid_idea_to_public_verified_is_rejected():
    job = ContentJob.new("pilot-1", "channel-1")
    with pytest.raises(InvalidTransition):
        StateMachine().transition(
            job, ContentState.PUBLIC_VERIFIED, "publisher", "claim", "corr-1"
        )
```

- [ ] **Step 2: Run state-machine tests and verify failure**

Run: `python -m pytest tests/test_state_machine.py -v`

Expected: import failure.

- [ ] **Step 3: Implement one explicit transition table**

Define legal forward transitions in one constant mapping. Include corrective/retry paths only where explicit: `QA_FAIL -> QA_PENDING`, transient operational states -> `RETRY_WAIT`, `RETRY_WAIT` -> the operation state captured in `current_operation`, and any non-terminal operational state -> `FAILED_TERMINAL` only through orchestrator error handling. Reject all unlisted transitions.

- [ ] **Step 4: Write and implement append-only in-memory audit sink tests**

```python
from cimos_control.audit import InMemoryAuditSink
from cimos_control.domain import AuditEvent


def test_audit_sink_preserves_insertion_order_and_does_not_mutate_events():
    sink = InMemoryAuditSink()
    event = AuditEvent.new("state_transition", "content-1", "orchestrator", {"to": "PRODUCING"})
    sink.append(event)
    assert sink.events() == (event,)
```

Implement `InMemoryAuditSink` returning a tuple from `events()` so callers cannot mutate its internal list.

- [ ] **Step 5: Run both test modules**

Run: `python -m pytest tests/test_state_machine.py tests/test_audit.py -v`

Expected: PASS.

- [ ] **Step 6: Commit**

```bash
git add src/cimos_control/state_machine.py src/cimos_control/audit.py tests/test_state_machine.py tests/test_audit.py
git commit -m "feat: add authoritative state machine and audit trail"
```

---

### Task 3: Replaceable persistence with SQLite system of record

**Files:**
- Create: `src/cimos_control/repository.py`
- Create: `src/cimos_control/sqlite_repository.py`
- Create: `tests/test_sqlite_repository.py`

**Interfaces:**
- Consumes: all core domain records.
- Produces: `ControlRepository` protocol with `create_job`, `get_job`, `save_job`, `append_transition`, `append_audit`, `save_qa_result`, `save_verification`, `save_analytics`, `save_optimization`, `list_jobs`; `SQLiteControlRepository(path: str)` implementation.

- [ ] **Step 1: Write failing persistence tests**

```python
from cimos_control.domain import ContentJob
from cimos_control.sqlite_repository import SQLiteControlRepository


def test_job_round_trip(tmp_path):
    repo = SQLiteControlRepository(str(tmp_path / "control.db"))
    job = ContentJob.new("pilot-1", "channel-1")
    repo.create_job(job)
    assert repo.get_job(job.content_id) == job


def test_duplicate_content_id_is_rejected(tmp_path):
    repo = SQLiteControlRepository(str(tmp_path / "control.db"))
    job = ContentJob.new("pilot-1", "channel-1")
    repo.create_job(job)
    try:
        repo.create_job(job)
        raised = False
    except ValueError:
        raised = True
    assert raised
```

- [ ] **Step 2: Run and verify failure**

Run: `python -m pytest tests/test_sqlite_repository.py -v`

Expected: import failure.

- [ ] **Step 3: Implement schema and repository**

Create tables for `content_jobs`, `state_transitions`, `qa_results`, `verification_records`, `analytics_snapshots`, `optimization_decisions`, and `audit_events`. Store structured payloads as canonical JSON where appropriate. Use transactions for state update + transition + audit persistence when those are invoked together by higher-level services. Never store secret values.

- [ ] **Step 4: Add append-only audit persistence test**

```python
def test_audit_events_cannot_be_updated_through_repository(tmp_path):
    repo = SQLiteControlRepository(str(tmp_path / "control.db"))
    assert not hasattr(repo, "update_audit")
    assert not hasattr(repo, "delete_audit")
```

- [ ] **Step 5: Run persistence tests**

Run: `python -m pytest tests/test_sqlite_repository.py -v`

Expected: PASS.

- [ ] **Step 6: Commit**

```bash
git add src/cimos_control/repository.py src/cimos_control/sqlite_repository.py tests/test_sqlite_repository.py
git commit -m "feat: add SQLite system of record"
```

---

### Task 4: Provider-neutral adapters, integration health, and retry policy

**Files:**
- Create: `src/cimos_control/adapters.py`
- Create: `src/cimos_control/retry.py`
- Create: `tests/test_adapters.py`
- Create: `tests/test_retry.py`

**Interfaces:**
- Produces protocols: `ProductionAdapter`, `RenderAdapter`, `PublishAdapter`, `VerificationAdapter`, `AnalyticsAdapter`.
- Produces normalized `AdapterResult`, `HealthReport`, `RetryPolicy.should_retry(kind, attempt) -> bool`, and `RetryPolicy.delay_seconds(attempt) -> float`.

- [ ] **Step 1: Write failing retry tests**

```python
from cimos_control.domain import ErrorKind
from cimos_control.retry import RetryPolicy


def test_transient_error_retries_only_within_limit():
    policy = RetryPolicy(max_attempts=3, base_delay_seconds=1.0)
    assert policy.should_retry(ErrorKind.TRANSIENT, 1)
    assert policy.should_retry(ErrorKind.TRANSIENT, 2)
    assert not policy.should_retry(ErrorKind.TRANSIENT, 3)


def test_permanent_error_never_retries():
    policy = RetryPolicy(max_attempts=3, base_delay_seconds=1.0)
    assert not policy.should_retry(ErrorKind.PERMANENT, 1)
```

- [ ] **Step 2: Implement adapter protocols and normalized result types**

Each mutating adapter method must accept an `idempotency_key: str`. `health()` returns one of `HEALTHY`, `DEGRADED`, `DOWN`, `UNCONFIGURED` with checked timestamp and optional latency/error. Adapter results include `ok`, `provider_ref`, `evidence_ref`, `error_kind`, `error_code`, `error_message`.

- [ ] **Step 3: Implement bounded exponential backoff**

Use `base_delay_seconds * (2 ** (attempt - 1))` before jitter. Inject a `random_fn` dependency so tests can use `lambda: 0.5`; do not call sleep inside the policy object.

- [ ] **Step 4: Run tests**

Run: `python -m pytest tests/test_adapters.py tests/test_retry.py -v`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/cimos_control/adapters.py src/cimos_control/retry.py tests/test_adapters.py tests/test_retry.py
git commit -m "feat: add adapter contracts and bounded retry policy"
```

---

### Task 5: Hard QA gate and independent public verification

**Files:**
- Create: `src/cimos_control/qa.py`
- Create: `src/cimos_control/verification.py`
- Create: `tests/test_qa.py`
- Create: `tests/test_verification.py`

**Interfaces:**
- Produces: `QAGate.evaluate(asset: MediaAsset) -> QAResult`, `PublicVerificationService.verify(job, adapter) -> VerificationRecord`.

- [ ] **Step 1: Write failing QA tests**

```python
from cimos_control.qa import MediaAsset, QAGate


def test_blank_or_empty_media_fails_qa():
    asset = MediaAsset(
        uri="file:///video.mp4", width=1080, height=1920, duration_seconds=30,
        playable=True, has_audio=True, caption_count=12, black_frame_ratio=0.95,
        metadata_complete=True, policy_pass=True, duplicate_detected=False,
    )
    result = QAGate(max_black_frame_ratio=0.20).evaluate(asset)
    assert result.passed is False
    assert "black_frame_ratio" in result.failed_checks
```

- [ ] **Step 2: Implement QA evaluation**

Require 1080x1920 for the pilot default, playable media, positive duration, audio when configured, captions when configured, black-frame ratio at or below configured tolerance, metadata complete, policy pass, and no duplicate detection. Return all failed checks in one result.

- [ ] **Step 3: Write failing independent verification test**

```python
from cimos_control.verification import PublicVerificationService


def test_provider_publish_claim_alone_does_not_verify(fake_verification_adapter, rendered_job):
    fake_verification_adapter.visible = False
    record = PublicVerificationService().verify(rendered_job, fake_verification_adapter)
    assert record.verified is False
```

- [ ] **Step 4: Implement verification requirements**

Verification passes only when provider post ID exists, a public URL/resource identifier resolves, channel identity matches the job channel, and visibility is public. Record verification timestamp and evidence reference.

- [ ] **Step 5: Run tests**

Run: `python -m pytest tests/test_qa.py tests/test_verification.py -v`

Expected: PASS.

- [ ] **Step 6: Commit**

```bash
git add src/cimos_control/qa.py src/cimos_control/verification.py tests/test_qa.py tests/test_verification.py
git commit -m "feat: add QA and public verification gates"
```

---

### Task 6: Analytics ingestion and evidence-backed optimization

**Files:**
- Create: `src/cimos_control/analytics.py`
- Create: `src/cimos_control/optimizer.py`
- Create: `tests/test_analytics.py`
- Create: `tests/test_optimizer.py`

**Interfaces:**
- Produces: `AnalyticsService.ingest(job, adapter) -> AnalyticsSnapshot`, `Optimizer.decide(job, snapshot) -> OptimizationDecision`.

- [ ] **Step 1: Write failing analytics gate test**

```python
import pytest
from cimos_control.analytics import AnalyticsService, AnalyticsNotAllowed
from cimos_control.domain import ContentJob


def test_unverified_job_cannot_ingest_analytics(fake_analytics_adapter):
    job = ContentJob.new("pilot-1", "channel-1")
    with pytest.raises(AnalyticsNotAllowed):
        AnalyticsService().ingest(job, fake_analytics_adapter)
```

- [ ] **Step 2: Implement normalized analytics ingestion**

Accept metrics only for `PUBLIC_VERIFIED` or `ANALYTICS_PENDING` jobs. Normalize supported fields to integers/floats or `None`: views, likes, comments, shares, watch_time_seconds, retention_rate, follower_delta. Preserve provider measurement timestamp and evidence reference.

- [ ] **Step 3: Write failing optimizer test**

```python
from cimos_control.optimizer import Optimizer


def test_optimizer_emits_structured_decision(measured_job, analytics_snapshot):
    decision = Optimizer().decide(measured_job, analytics_snapshot)
    assert decision.source_content_id == measured_job.content_id
    assert 0.0 <= decision.confidence <= 1.0
    assert decision.recommendations
    assert decision.evidence_refs
```

- [ ] **Step 4: Implement deterministic v1 optimizer**

Use simple configurable rules rather than an opaque model: low retention -> change hook/opening; strong retention and engagement -> preserve topic/format; low views with acceptable retention -> test discovery metadata/posting window. Emit a confidence score derived from metric completeness and sample size. Keep this behind the `Optimizer` class so a future ML/LLM implementation can replace internals without changing callers.

- [ ] **Step 5: Run tests**

Run: `python -m pytest tests/test_analytics.py tests/test_optimizer.py -v`

Expected: PASS.

- [ ] **Step 6: Commit**

```bash
git add src/cimos_control/analytics.py src/cimos_control/optimizer.py tests/test_analytics.py tests/test_optimizer.py
git commit -m "feat: close analytics and optimization loop"
```

---

### Task 7: Single orchestrator with idempotent next-action execution

**Files:**
- Create: `src/cimos_control/orchestrator.py`
- Create: `tests/fakes.py`
- Create: `tests/test_orchestrator.py`

**Interfaces:**
- Consumes: state machine, repository, adapters, QA, verification, analytics, optimizer, retry policy, audit sink.
- Produces: `Orchestrator.run_once(content_id: str) -> ContentJob` and `Orchestrator.next_action(job) -> str`.

- [ ] **Step 1: Write failing next-action tests**

```python
from cimos_control.domain import ContentJob
from cimos_control.orchestrator import Orchestrator


def test_idea_job_next_action_is_produce(orchestrator):
    job = ContentJob.new("pilot-1", "channel-1")
    assert orchestrator.next_action(job) == "produce"
```

- [ ] **Step 2: Write duplicate-publish protection test**

```python
def test_retry_does_not_publish_twice(orchestrator, repo, fake_publish_adapter, rendered_qa_pass_job):
    repo.create_job(rendered_qa_pass_job)
    orchestrator.run_once(rendered_qa_pass_job.content_id)
    orchestrator.run_once(rendered_qa_pass_job.content_id)
    assert fake_publish_adapter.publish_call_count == 1
```

- [ ] **Step 3: Implement orchestration table**

Map canonical states to exactly one next operation. Persist transition + evidence + audit after each successful operation. Derive idempotency keys as `f"{content_id}:{operation}:v1"`. If an external mutation already has a stored provider reference for that key, do not repeat it.

- [ ] **Step 4: Implement error routing**

On adapter failure, classify with `ErrorKind`; if retryable and below configured limit, increment retry count and transition to `RETRY_WAIT` while preserving `current_operation`; otherwise transition to `FAILED_TERMINAL`. Emit an audit event in both cases.

- [ ] **Step 5: Run orchestrator tests**

Run: `python -m pytest tests/test_orchestrator.py -v`

Expected: PASS.

- [ ] **Step 6: Commit**

```bash
git add src/cimos_control/orchestrator.py tests/fakes.py tests/test_orchestrator.py
git commit -m "feat: add idempotent CIMOS orchestrator"
```

---

### Task 8: Pilot graduation gate and operator visibility

**Files:**
- Create: `src/cimos_control/graduation.py`
- Create: `src/cimos_control/cli.py`
- Create: `tests/test_graduation.py`
- Create: `tests/test_cli.py`

**Interfaces:**
- Produces: `GraduationEvaluator.evaluate(jobs, config, critical_defects, avoidable_policy_violations, retry_duplicates, reconciliation_discrepancies) -> GraduationResult`.
- Produces CLI commands: `status --content-id`, `health`, `graduation`.

- [ ] **Step 1: Write failing graduation tests**

```python
from cimos_control.domain import GraduationConfig
from cimos_control.graduation import GraduationEvaluator


def test_graduation_fails_below_minimum_attempts(verified_jobs):
    result = GraduationEvaluator().evaluate(
        verified_jobs[:19], GraduationConfig(), 0, 0, 0, 0
    )
    assert result.passed is False
    assert "minimum_attempts" in result.failed_criteria


def test_graduation_passes_when_all_v1_criteria_pass(graduation_ready_jobs):
    result = GraduationEvaluator().evaluate(
        graduation_ready_jobs, GraduationConfig(), 0, 0, 0, 0
    )
    assert result.passed is True
```

- [ ] **Step 2: Implement graduation calculations**

Compute attempted count, `PUBLIC_VERIFIED` rate, published-claim verification completeness, analytics coverage, and defect/policy/duplicate/reconciliation criteria. Return a result object containing `passed`, `metrics`, and `failed_criteria`.

- [ ] **Step 3: Implement minimal CLI views**

`status` prints content ID, canonical state, next action, retry count, last error, provider post ID, public URL, and analytics freshness. `health` prints each adapter status. `graduation` prints each criterion with PASS/FAIL and overall gate status. The CLI must never print secret config values.

- [ ] **Step 4: Run graduation/CLI tests**

Run: `python -m pytest tests/test_graduation.py tests/test_cli.py -v`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/cimos_control/graduation.py src/cimos_control/cli.py tests/test_graduation.py tests/test_cli.py
git commit -m "feat: add pilot graduation and operator status views"
```

---

### Task 9: End-to-end fake pilot, CI, and extension seams

**Files:**
- Create: `tests/test_end_to_end_pilot.py`
- Create: `.github/workflows/ci.yml`
- Modify: `README.md`

**Interfaces:**
- Validates the complete v1 contract without live provider credentials.

- [ ] **Step 1: Write an end-to-end fake-adapter pilot test**

```python
def test_full_pilot_reaches_optimized_without_manual_state_edits(pilot_harness):
    job = pilot_harness.create_job()
    for _ in range(20):
        job = pilot_harness.orchestrator.run_once(job.content_id)
        if job.state.value == "OPTIMIZED":
            break
    assert job.state.value == "OPTIMIZED"
    assert job.public_url
    assert job.provider_post_id
    assert job.latest_analytics_id
    assert job.optimization_id
    assert pilot_harness.audit_events_for(job.content_id)
```

- [ ] **Step 2: Run the full suite before CI changes**

Run: `python -m pytest -v`

Expected: PASS.

- [ ] **Step 3: Add GitHub Actions CI**

Create `.github/workflows/ci.yml` triggered on pull requests and pushes to `main`, using Python 3.12, `python -m pip install -e .[test]`, and `python -m pytest -v`.

- [ ] **Step 4: Update README with operator and extension documentation**

Document the canonical state sequence, local test command, pilot-only policy, how to implement a new adapter by conforming to the protocol, how to replace SQLite through `ControlRepository`, how to adjust `GraduationConfig`, and the explicit rule that provider success does not equal public verification.

- [ ] **Step 5: Run the final verification suite**

Run: `python -m pytest -v`

Expected: all tests PASS with zero manual state edits.

- [ ] **Step 6: Commit**

```bash
git add tests/test_end_to_end_pilot.py .github/workflows/ci.yml README.md
git commit -m "test: prove CIMOS pilot control loop end to end"
```

---

## Execution Acceptance Gate

Implementation is acceptable only when all of the following are true:

- A new job can traverse the full canonical sequence through the orchestrator with fake adapters and no direct state edits.
- Illegal transitions fail closed.
- Retry exhaustion reaches `FAILED_TERMINAL` rather than looping.
- QA failure prevents publication.
- A provider publish response alone cannot create `PUBLIC_VERIFIED`.
- Analytics ingestion is blocked before independent verification.
- Optimization records evidence references from measured analytics.
- Audit history is append-only through the repository API.
- Graduation cannot pass below configured thresholds.
- All thresholds and provider choices remain replaceable/configurable for future revisions.
- GitHub Actions runs the complete test suite on Python 3.12.

## Self-Review Result

- Spec coverage: all design sections are mapped to Tasks 1–9.
- Placeholder scan: no deferred implementation placeholders are present.
- Type/interface consistency: shared types originate in `domain.py`; provider boundaries originate in `adapters.py`; orchestration depends only on those stable interfaces.
- Future-change room: repository, adapters, optimizer internals, retry thresholds, QA thresholds, and graduation policy are explicit seams rather than embedded provider assumptions.
