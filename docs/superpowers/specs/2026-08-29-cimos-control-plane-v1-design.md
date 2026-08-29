# CIMOS Control Plane v1 — Pilot-First Recovery Design

Date: 2026-08-29
Status: Approved architecture, pre-implementation specification
Owner: Ω PRIME / CIMOS
Repository: sufiloverumi/cimos-omega
Branch: feat/cimos-control-plane-v1

## 1. Objective

Build one persistent CIMOS Control Plane that eliminates the current orchestration, state, verification, and learning gaps for a single pilot content lane before any scale-out.

The pilot must prove this closed loop repeatedly:

`IDEA -> PRODUCED -> QA_PASS -> RENDERED -> PUBLISH_REQUESTED -> PUBLIC_VERIFIED -> MEASURED -> OPTIMIZED`

No stage may be treated as complete without machine-readable evidence. Expansion remains locked until the pilot graduates.

## 2. Root Causes Addressed

1. Orchestration failure.
2. No authoritative production state.
3. TEST/PREFLIGHT deadlock.
4. Temporary rather than persistent integrations.
5. Insufficient independent verification.
6. Analytics feedback loop never closed.
7. Expansion before pilot proof.

## 3. Scope

### In scope for v1

- One pilot channel.
- One content lane.
- Authoritative finite state machine.
- Durable job orchestration.
- Bounded retries and terminal failure handling.
- Integration adapter health state.
- Independent QA gate.
- Publish request and public verification.
- Analytics ingestion for verified posts.
- Optimization decision recorded for the next content job.
- Append-only audit trail.
- Pilot graduation gate.
- Test coverage for state transitions, retry policy, QA gating, verification, analytics, and graduation logic.

### Explicitly out of scope for v1

- Multi-channel rollout.
- Large-scale scheduling optimization.
- Revenue forecasting beyond fields required for later extension.
- Replacing working media-generation providers solely for architectural purity.
- Building a complex dashboard before the control plane is proven.

## 4. Architectural Principle

CIMOS Control Plane is the system of record. External systems are adapters, never the source of truth for overall workflow state.

Every content job has exactly one canonical record and exactly one current state. External events may propose transitions, but the state machine validates and commits them.

No adapter may directly skip required gates.

## 5. Core Components

### 5.1 State Machine

Canonical states:

- `IDEA`
- `PRODUCING`
- `PRODUCED`
- `QA_PENDING`
- `QA_PASS`
- `QA_FAIL`
- `RENDERING`
- `RENDERED`
- `PUBLISH_REQUESTED`
- `PUBLISHING`
- `PUBLIC_VERIFIED`
- `ANALYTICS_PENDING`
- `MEASURED`
- `OPTIMIZED`
- `RETRY_WAIT`
- `FAILED_TERMINAL`

Each transition records:

- `content_id`
- previous state
- next state
- UTC timestamp
- actor/component
- correlation/job ID
- evidence reference
- retry count
- error code and error message when applicable

Invalid transitions are rejected.

### 5.2 Orchestrator

The orchestrator owns next-action selection. It must be idempotent: retrying the same job may not create duplicate publications or duplicate analytics records.

Responsibilities:

- dequeue eligible work
- call the adapter for the next required action
- record result
- request validated state transition
- apply retry policy on transient failure
- route permanent failure to `FAILED_TERMINAL`
- never infer success from a missing or ambiguous response

### 5.3 Retry and Error Handling

Errors are classified as:

- transient: timeout, rate limit, provider 5xx, temporary network failure
- recoverable configuration: token refresh, missing optional metadata, temporary dependency degradation
- permanent/content: policy failure, invalid asset, unsupported media, exhausted provider retry

Retry policy:

- bounded attempts per operation
- exponential backoff with jitter
- idempotency key per external mutation
- no infinite retry loops
- terminal failure after policy exhaustion

### 5.4 Persistent Integration Adapters

Adapters wrap existing services for production, rendering, storage, publishing, and analytics.

Each adapter exposes:

- `health()`
- action methods specific to its function
- normalized success/error result
- provider reference ID
- timestamp
- retryability classification

Adapters must not store global workflow state.

### 5.5 QA Gate

Publishing is impossible unless the canonical state is `QA_PASS` and render evidence exists.

Minimum QA checks:

- expected aspect ratio and media type
- non-empty playable media
- audio presence when required
- duration within configured bounds
- caption/subtitle presence when required
- no blank/black-frame failure above tolerance
- required metadata present
- policy/compliance checks passed
- duplicate-content checks where available

QA failures record machine-readable reasons and return to a corrective path rather than silently progressing.

### 5.6 Publish Verification

A successful provider publish request does not equal success.

The control plane reaches `PUBLIC_VERIFIED` only after independent verification produces:

- provider post/video ID
- public URL or resolvable public resource identifier
- channel identity match
- publication state confirmed public/visible
- verification timestamp

If verification cannot be established, the job remains unverified and follows retry/escalation policy.

### 5.7 Analytics Ingestion

Only `PUBLIC_VERIFIED` jobs may enter analytics ingestion.

Minimum normalized metrics where the platform exposes them:

- views
- likes
- comments
- shares
- watch time / retention when available
- follower/subscriber delta when available
- publish timestamp
- measurement timestamp

Analytics records are keyed to `content_id` and provider post ID. Re-ingestion updates the measurement snapshot without duplicating the content identity.

A content job reaches `MEASURED` after at least one valid analytics snapshot is stored.

### 5.8 Optimization Loop

The optimizer consumes measured records and writes a structured decision for the next iteration, such as:

- keep topic / change topic
- preserve or replace hook pattern
- preserve or change duration band
- preserve or change visual treatment
- preserve or change posting window
- confidence score
- evidence references

The optimizer does not directly publish. Its output becomes input to the next `IDEA` job.

A job reaches `OPTIMIZED` when the decision record exists.

### 5.9 Audit Trail

The audit log is append-only.

It records:

- every state transition
- external calls that mutate provider state
- retries
- QA decisions
- verification evidence
- analytics ingestion events
- optimization decisions
- graduation decisions

Audit views distinguish:

- claimed external state
- canonical system state
- independently verified state

## 6. Data Model

### ContentJob

Required fields:

- `content_id`
- `pilot_id`
- `channel_id`
- `state`
- `created_at`
- `updated_at`
- `current_operation`
- `retry_count`
- `last_error_code`
- `last_error_message`
- `render_ref`
- `provider_post_id`
- `public_url`
- `qa_result_id`
- `latest_analytics_id`
- `optimization_id`

### StateTransition

- transition ID
- content ID
- from state
- to state
- actor
- timestamp
- evidence ref
- correlation ID

### IntegrationHealth

- adapter name
- status: `HEALTHY | DEGRADED | DOWN | UNCONFIGURED`
- last checked
- latency when applicable
- last error

### QAResult

- content ID
- pass/fail
- checks
- reasons
- timestamp
- evidence refs

### VerificationRecord

- content ID
- provider post ID
- public URL/resource
- channel match
- public visibility result
- timestamp

### AnalyticsSnapshot

- content ID
- provider post ID
- metrics
- measured at
- raw/evidence reference

### OptimizationDecision

- source content ID
- recommended changes
- confidence
- evidence refs
- created at

### AuditEvent

- immutable event ID
- event type
- content ID when applicable
- actor
- timestamp
- payload/evidence reference

## 7. Control Flow

1. Create one pilot `ContentJob` in `IDEA`.
2. Orchestrator requests production.
3. Successful production -> `PRODUCED`.
4. QA executes; pass -> `QA_PASS`, fail -> `QA_FAIL` and corrective handling.
5. Render executes only after QA requirements for pre-render assets are satisfied; completed render evidence -> `RENDERED`.
6. Publisher accepts one idempotent publish request -> `PUBLISH_REQUESTED/PUBLISHING`.
7. Independent verifier confirms the actual public resource -> `PUBLIC_VERIFIED`.
8. Analytics adapter ingests valid metrics -> `MEASURED`.
9. Optimizer writes next-iteration decision -> `OPTIMIZED`.
10. A new pilot job may be created using that decision as evidence-backed input.

No component can jump directly from render completion to measured/optimized status.

## 8. TEST/PREFLIGHT Deadlock Prevention

Preflight is a bounded operation, not a persistent workflow state.

Every preflight check returns exactly one of:

- `PASS`
- `FAIL` with machine-readable reason

A passing preflight immediately releases the job to the next canonical stage. A failing preflight must attach the blocking reason and owner/action. There is no indefinite `TESTING` or `PREFLIGHT` state.

Previously proven static checks are not rerun unless their dependency, configuration, or relevant asset changed.

## 9. Pilot Graduation Gate

Scale remains disabled until all configured graduation criteria pass.

Initial v1 criteria:

- at least 20 consecutive pilot content jobs attempted through the full lane
- >=95% reach `PUBLIC_VERIFIED` without manual publication
- 100% of jobs reported as published have independent verification evidence
- all `PUBLIC_VERIFIED` jobs obtain at least one valid analytics snapshot within the configured measurement window, unless the provider explicitly withholds metrics
- no unresolved critical orchestration defects
- no avoidable compliance/policy violation in the graduation window
- no duplicate publication caused by retries
- audit reconciliation shows no unexplained canonical-vs-verified discrepancy

Graduation is a recorded decision, not an assumption.

## 10. Scale Policy

After pilot graduation:

1. Increase volume on the same lane.
2. Verify reliability again under higher load.
3. Clone the proven lane to one additional channel.
4. Repeat graduation checks.
5. Continue controlled expansion only while reliability and quality remain within thresholds.

## 11. Security and Secrets

- No credentials are committed to Git.
- Environment/config references are used for secrets.
- Logs and audit records must redact secrets and access tokens.
- Provider identifiers may be stored; secret material may not.
- External mutations use least-privilege credentials where supported.

## 12. Testing Strategy

Required automated tests:

- valid state transitions accepted
- invalid state transitions rejected
- retries bounded and classified correctly
- idempotent publish behavior
- QA gate prevents publication on failure
- public verification required before `PUBLIC_VERIFIED`
- analytics cannot ingest for non-verified content
- duplicate analytics snapshots do not create duplicate content identities
- optimization requires measured evidence
- graduation fails when any mandatory criterion fails
- graduation passes when all criteria are satisfied
- audit event emitted for every critical transition/action

Integration tests use fakes/mocks first. Live-provider canaries are separate and explicitly marked.

## 13. Observability

Minimum operational outputs:

- current canonical state per content ID
- next required action
- retry count
- last error
- integration health
- publish verification status
- analytics freshness
- audit reconciliation status
- pilot graduation progress

No dashboard is required for v1 if these outputs are available through a simple CLI/API/log view.

## 14. Definition of Done for Control Plane v1

Control Plane v1 is done when:

- the state machine is implemented and tested
- the orchestrator can drive one pilot job through the canonical sequence
- retries are bounded and idempotent
- integration adapters expose normalized health/results
- QA is a hard gate
- publication cannot be called successful without independent verification
- verified posts produce analytics records
- measured data produces an optimization decision
- an append-only audit trail covers critical actions
- pilot graduation logic is automated
- CI passes
- at least one end-to-end pilot canary is demonstrated without manually editing state

## 15. Non-Negotiable Governance Rules

1. `scheduled`, `sent`, `rendered`, and `publish-requested` are not synonyms for `PUBLIC_VERIFIED`.
2. No manual status override may bypass required evidence.
3. No expansion before pilot graduation.
4. No hidden infinite retries.
5. No provider becomes the authoritative global state store.
6. No success claim without evidence in the audit chain.
