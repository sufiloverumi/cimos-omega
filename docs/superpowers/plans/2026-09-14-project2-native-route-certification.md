# Project 2 Native Route Certification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a fail-closed Project 2 routing and provider-certification layer that prevents publication to the wrong or unverified account.

**Architecture:** Add a route manifest and pure eligibility engine, then add an idempotent provider-evidence ledger and wire route checks into the Project 2 render/publish boundary. Native APIs remain primary; Buffer is fallback-only; Make remains outside the critical path.

**Tech Stack:** Python 3.12, pytest, JSON, GitHub Actions, existing CIMOS provider/native transport modules.

**Spec:** `docs/superpowers/specs/2026-09-14-project2-native-route-certification-design.md`

## Global Constraints

- Fail closed on missing/unknown route, content fit, credential state, provider identity, or provider verification.
- Preserve `FINAL_AV_QA_PASS`, Typography V2, source/rights requirements.
- Never infer route fit from platform availability.
- Native provider API is primary transport.
- Buffer is fallback-only when explicitly configured and quota healthy.
- Make is not production critical path.
- Do not expand beyond Wave 1 in this plan.

---

### Task 1: Route Manifest + Eligibility Engine

**Files:**
- Create: `src/cimos_control/project2_route_certification.py`
- Create: `config/project2-routes.json`
- Test: `tests/test_project2_route_certification.py`

**Interfaces:**
- Produces: `load_route_manifest(data: dict) -> dict`, `evaluate_publish_eligibility(job: dict, render_evidence: dict, route_manifest: dict, route_decision: dict, auth_state: dict) -> RouteEligibilityResult`.

- [ ] Write failing tests proving exact route/account fit passes and all missing/mismatched evidence fails closed.
- [ ] Run `pytest tests/test_project2_route_certification.py -q` and verify RED.
- [ ] Implement the minimal manifest validation and eligibility engine.
- [ ] Run the focused test and verify GREEN.
- [ ] Commit.

### Task 2: Provider Evidence Ledger Idempotency

**Files:**
- Create: `src/cimos_control/project2_provider_ledger.py`
- Test: `tests/test_project2_provider_ledger.py`

**Interfaces:**
- Produces: `ProviderPublishEvidence`, `write_provider_evidence(root: Path, evidence: ProviderPublishEvidence) -> str`.

- [ ] Write failing tests for first write, identical replay, account mismatch, and different provider-post collision.
- [ ] Run focused tests and verify RED.
- [ ] Implement atomic JSON persistence and collision rejection.
- [ ] Run focused tests and verify GREEN.
- [ ] Commit.

### Task 3: Workflow Route Hold Integration

**Files:**
- Modify: `.github/workflows/project2-v3-render.yml`
- Create: `ops/project2_route_decisions/VN-004-AUTO.json`
- Test: `tests/test_project2_route_workflow_contract.py`

**Interfaces:**
- Consumes: Task 1 eligibility engine.
- Produces: durable `publish_hold_reason` derived from route certification rather than an unconditional constant.

- [ ] Write a failing workflow contract test requiring the eligibility engine, route manifest, decision file, and fail-closed hold behavior.
- [ ] Run focused test and verify RED.
- [ ] Wire workflow route evaluation after final A/V/R2 evidence; do not call any provider transport unless eligibility is PASS.
- [ ] Configure VN-004 with explicit route decision `HOLD` until a correct Project 2 destination is provider-verified.
- [ ] Run focused test and verify GREEN.
- [ ] Commit.

### Task 4: Full Verification + Review

**Files:**
- Review all files changed in Tasks 1-3.

- [ ] Run `pytest -q`.
- [ ] Run the repository's CIMOS Control Plane/QUALITY CI via PR checks.
- [ ] Review the diff for route bypasses, implicit cross-posting, and weakened QA.
- [ ] Merge only with fresh green evidence.
- [ ] Re-run Project 2 renderer and verify VN-004 stays render-certified and publish-held for the explicit route reason until provider authorization is available.