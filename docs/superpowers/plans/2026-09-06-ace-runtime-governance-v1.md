# ACE Runtime Governance v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the approved ACE/Ω PRIME/CIMOS governance contract executable as a fail-closed runtime gate.

**Architecture:** Add a small Python governance module that validates manifests and evidence, then connect structural CI/guards around it without disrupting existing producer/publisher logic. Provider verification remains the only basis for `PUBLISHED_VERIFIED`.

**Tech Stack:** Python 3.12, pytest, GitHub Actions, existing CIMOS control-plane.

**Spec:** `docs/superpowers/specs/2026-09-06-ace-runtime-governance-v1-design.md`

## Global Constraints
- Preserve current working production paths.
- No fake success.
- No duplicate uploads.
- QA/compliance/evidence requirements remain fail-closed.
- Resume from last verified state.

---

### Task 1: RED tests for governance runtime

**Files:**
- Create: `tests/test_ace_governance.py`

**Interfaces:**
- Consumes: governance contract fields in `config/ace-omega-cimos-governance-v1.json`
- Produces expected API: `load_governance_contract`, `validate_manifest`, `can_mark_published_verified`, `should_upload_new_provider_object`

- [ ] Write tests asserting complete-manifest acceptance, missing-field rejection, provider-proof requirement, fake-success rejection, root-cause evidence requirement, and duplicate-upload blocking.
- [ ] Run branch CI and verify RED because `cimos_control.ace_governance` does not exist.
- [ ] Commit RED tests.

### Task 2: Minimal governance implementation

**Files:**
- Create: `src/cimos_control/ace_governance.py`

**Interfaces:**
- `load_governance_contract(path: str | Path) -> dict`
- `validate_manifest(manifest: Mapping[str, object], contract: Mapping[str, object]) -> list[str]`
- `can_mark_published_verified(manifest: Mapping[str, object], evidence_source: str, contract: Mapping[str, object]) -> bool`
- `should_upload_new_provider_object(manifest: Mapping[str, object]) -> bool`

- [ ] Implement only behavior required by tests.
- [ ] Re-run CI; all new tests and existing suite must pass.
- [ ] Commit GREEN implementation.

### Task 3: Control-plane structural enforcement

**Files:**
- Modify: `control-plane/cimos_control_plane_guard.py`
- Modify: `.github/workflows/control-plane-ci.yml`

**Interfaces:**
- Guard loads `config/ace-omega-cimos-governance-v1.json` and verifies required role/evidence/idempotency fields.

- [ ] Add tests/guard checks for ACE, OMEGA_PRIME, CIMOS, CRPRA, SI, RTC_FACTS, terminal states, and provider evidence precedence.
- [ ] Enable push CI for `feat/ace-runtime-governance-v1`.
- [ ] Run full CI and verify green.

### Task 4: Merge readiness verification

- [ ] Compare feature branch against `main` and confirm only intended files changed.
- [ ] Confirm full pytest suite passes in GitHub Actions.
- [ ] Confirm control-plane guard passes.
- [ ] Only then merge/fast-forward to `main`.
