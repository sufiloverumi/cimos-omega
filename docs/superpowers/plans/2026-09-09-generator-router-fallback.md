# CIMOS Generator Router Fallback Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Keep creative generation running when Gemini is unavailable by failing over to OpenAI and then a deterministic CIMOS generator.

**Architecture:** Add a provider-neutral generator router in `src/cimos_control` that treats provider failures separately from channel/content attempts and always retains a deterministic zero-cost fallback. Wire Make's Gemini error handler to the existing OpenAI connection; only provider-independent validation/render paths remain mandatory.

**Tech Stack:** Python 3.12, pytest, Make.com, existing Google Sheets/producer state, existing OpenAI and Gemini connections.

**Spec:** `docs/superpowers/specs/2026-09-09-generator-router-fallback-design.md`

## Global Constraints
- No paid dependency introduced.
- Preserve CIMOS QUALITY VNext v1.0 and FINAL AV gates.
- 130-150 word scripts.
- Exactly 7 scene prompts.
- Provider errors must not consume channel attempts.
- Existing READY/provider IDs/inventory remain untouched.

---

### Task 1: Generator router contract
**Files:**
- Create: `tests/test_generator_router.py`
- Create: `src/cimos_control/generator_router.py`

**Interfaces:**
- Produces: `ProviderFailure`, `generate_with_failover(channel_key, demand_id, channel_attempt, providers)`.

- [ ] Write tests proving Gemini failure falls through to OpenAI and provider failures do not change `channel_attempt`.
- [ ] Run the tests and verify RED before implementation.
- [ ] Implement the minimal router.
- [ ] Run the tests and verify GREEN.

### Task 2: Deterministic zero-cost fallback
**Files:**
- Modify: `src/cimos_control/generator_router.py`
- Modify: `tests/test_generator_router.py`

**Interfaces:**
- Produces: `build_deterministic_seed(channel_key, demand_id)`.

- [ ] Add failing tests for both providers unavailable, 130-150 words, exactly 7 scenes, valid channel DNA, and unknown-channel fail-closed behavior.
- [ ] Implement channel-DNA-based evergreen topic/hook/template generation.
- [ ] Verify targeted tests and full pytest suite.

### Task 3: Make provider failover
**Systems:**
- Modify scenario `6092350` only after reading the latest blueprint.

- [ ] Insert OpenAI generation in Gemini's error handler using existing connection `10448972`.
- [ ] Ensure OpenAI failure reaches provider-failure recovery/deterministic path rather than consuming content/channel attempts.
- [ ] Keep Gemini success path unchanged.
- [ ] Activate only after configuration validation.
- [ ] Force Gemini-failure probe and verify OpenAI result/provider attribution.

### Task 4: Verification and incident evidence
- [ ] Run full GitHub CI on the PR.
- [ ] Verify no unrelated tests regress.
- [ ] Record Make execution IDs and provider result in Incident #32.
- [ ] Do not close #32 until live Gemini-off production continuity is proven.