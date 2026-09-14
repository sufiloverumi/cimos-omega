# Native Route Certification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a fail-closed native routing and provider-certification layer that prevents publishing unless content, channel, provider identity, and evidence gates all match an explicit manifest entry.

**Architecture:** Add one authoritative JSON route manifest and one focused routing module. Provider-specific workflows remain responsible for transport calls, while the routing module owns pre-publish eligibility and exact identity matching. Existing provider ledgers remain the durable post-publish evidence store.

**Tech Stack:** Python 3.12, pytest, JSON, GitHub Actions, existing CIMOS provider-ledger/native transports.

**Spec:** `docs/superpowers/specs/2026-09-14-native-route-certification-design.md`

## Global Constraints

- Fail closed on missing/ambiguous route or evidence.
- VN-004-AUTO must remain held until explicitly assigned a niche-correct destination.
- Native transports are primary; Buffer/Make are not restored to the critical path.
- No public publish is introduced before provider authorization and identity verification.
- Existing DAAS-Facts provider certification must not regress.

---

### Task 1: Route manifest and eligibility gate

**Files:**
- Create: `ops/routes/publish_routes.json`
- Create: `src/cimos_control/route_certification.py`
- Create: `tests/test_route_certification.py`

**Interfaces:**
- Produces: `load_route_manifest(path)`, `get_route_for_content(manifest, content_id)`, `evaluate_route_eligibility(route, evidence)`.

- [ ] Write failing tests for valid route, missing route, duplicate route, disabled route, route-fit failure, missing required evidence, and provider identity mismatch.
- [ ] Run `pytest tests/test_route_certification.py -q` and verify RED.
- [ ] Implement minimal manifest parser/validator and eligibility evaluator.
- [ ] Run `pytest tests/test_route_certification.py -q` and verify GREEN.
- [ ] Commit.

### Task 2: Durable route/provider evidence guard

**Files:**
- Modify: `src/cimos_control/provider_ledger.py`
- Test: `tests/test_provider_ledger.py`

**Interfaces:**
- Consumes explicit route identity from Task 1.
- Produces provider ledger records that cannot certify mismatched expected/actual provider identity.

- [ ] Write failing tests proving mismatched route/provider identity cannot be recorded and matching identity remains idempotent.
- [ ] Run targeted tests and verify RED.
- [ ] Add a provider-neutral route identity guard without weakening existing YouTube validation.
- [ ] Run targeted and full provider-ledger tests; verify GREEN.
- [ ] Commit.

### Task 3: Workflow preflight integration

**Files:**
- Modify: `.github/workflows/native-facebook-reel-publish.yml`
- Modify: `.github/workflows/native-tiktok-publish.yml`
- Add/modify workflow contract tests if present.

**Interfaces:**
- Consumes route manifest + final render evidence before provider calls.
- Produces fail-closed preflight output and provider evidence artifact.

- [ ] Write/extend tests that require route preflight before native provider calls.
- [ ] Verify RED.
- [ ] Add route preflight to both native workflows; require expected provider identity and all evidence gates before publish.
- [ ] Verify GREEN and run CIMOS Control Plane/QUALITY suites.
- [ ] Commit.

### Task 4: Operational state and certification retest

**Files:**
- Modify: `ops/native_social_authorization_status.json` only if fresh probe evidence changes state.

- [ ] Re-run native credential probe.
- [ ] Confirm Royal7/Meta and millionluxury9/TikTok auth state from logs.
- [ ] Confirm VN-004 remains held if no explicit route exists.
- [ ] Run full CI, inspect failures, and repair without weakening gates.
- [ ] Open PR, review diff, merge only with fresh green evidence.
- [ ] After merge, run provider certification only for routes whose native credentials and exact identity pass.
