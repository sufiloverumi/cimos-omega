# ACE Runtime Governance v1 Design

## Goal
Wire the approved ACE → Ω PRIME → CIMOS governance model into the existing CIMOS runtime without replacing working production paths.

## Architecture
Add a focused runtime-governance module under `src/cimos_control/` that loads the committed governance contract, validates resumable execution manifests, enforces evidence precedence, blocks fake success states, and decides whether a publishing state may advance. Existing producer/publisher code remains responsible for media work; the new layer acts as a fail-closed gate.

## Core Rules
- RTC Facts evidence precedence: `PROVIDER_API > EXECUTION_ARTIFACT > SYSTEM_STATE > AGENT_INTERPRETATION > PREDICTION`.
- Every governed operation carries `MISSION_ID`, `JOB_ID`, `CONTENT_ID`, `AGENT_RUN_ID`, `ATTEMPT_ID`, `STATE`, `NEXT_ACTION`, `PROVIDER_ID`, `EVIDENCE_REF`, `LAST_VERIFIED_AT`.
- `PUBLISHED_VERIFIED` requires provider evidence and a non-empty provider ID.
- `BLOCKED_ROOT_CAUSE_VERIFIED` requires explicit root-cause evidence.
- `UNKNOWN`, `LOST`, `STUCK_FOREVER`, and `FAKE_SUCCESS` are never accepted terminal states.
- Resume from the last verified state; never blindly re-upload when an existing provider ID is present.
- QA, compliance, evidence requirements, and duplicate protection remain fail-closed.

## Components
1. `src/cimos_control/ace_governance.py`: contract loader, manifest validation, evidence ranking, advancement/terminal-state decisions, duplicate-upload guard.
2. `tests/test_ace_governance.py`: unit tests for provider-proof success, fake-success rejection, manifest completeness, resumability, and duplicate protection.
3. `.github/workflows/control-plane-ci.yml`: include the ACE feature branch for push validation so RED/GREEN can be observed before merge.
4. `control-plane/cimos_control_plane_guard.py`: extend structural guard to verify the ACE contract exists and contains required roles/rules.

## Data Flow
Worker/producer creates or loads a manifest → ACE governance validates identity/state/evidence → operation proceeds only when allowed → provider result is reconciled → manifest records provider ID/evidence → only provider-confirmed public state may become `PUBLISHED_VERIFIED`.

## Error Handling
Validation returns explicit reasons rather than silently coercing bad state. Missing evidence or identity fields fail closed. Existing provider IDs force reconciliation instead of re-upload.

## Testing
TDD is mandatory. First commit tests that fail because `ace_governance` does not exist. Then add the minimal implementation and re-run branch CI. Existing full pytest suite must remain green before merge.

## Non-Goals
This change does not fabricate external provider state, bypass Make/YouTube permissions, or claim that repository governance alone proves a real-world post is public.
