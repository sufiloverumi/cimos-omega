# ElevenLabs Affiliate Layer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a fail-closed, measurable ElevenLabs affiliate layer to VNext content without creating a paid production dependency.

**Architecture:** Extend the existing VNext content contract with optional affiliate metadata and validation. Propagate approved affiliate fields through generation/control-plane records and release gates. Keep TTS provider selection independent from monetization and preserve the Gemini circuit breaker.

**Tech Stack:** GitHub/Python VNext validators, Make scenarios, Google Sheets control planes, YouTube/Buffer publishing.

**Spec:** `docs/superpowers/specs/2026-08-31-elevenlabs-affiliate-layer-design.md`

## Global Constraints
- Canonical URL: `https://try.elevenlabs.io/3ma4dc5po9aq`
- Exact disclosure: `Affiliate disclosure: I may earn a commission if you sign up through this link, at no extra cost to you.`
- No paid ElevenLabs credit use without separate explicit authorization.
- Affiliate content remains subject to all CIMOS QUALITY VNext v1.0 gates.
- Unsupported algorithm, bypass, performance, or guaranteed-income claims fail closed.

---

### Task 1: Affiliate Contract Validator

**Files:**
- Modify existing VNext quality contract/validator files discovered in the repository.
- Test existing VNext test suite with new affiliate-specific cases.

**Interfaces:**
- Consumes optional affiliate fields on a VNext content contract.
- Produces PASS for non-affiliate content; for ELEVENLABS affiliate content validates canonical URL, disclosure, provider and CTA variant.

- [ ] Add a failing test showing an ElevenLabs affiliate identity with a wrong URL is rejected.
- [ ] Add a failing test showing missing disclosure is rejected.
- [ ] Add a passing test for the canonical URL + disclosure contract.
- [ ] Implement the minimal validator extension.
- [ ] Run the VNext and control-plane CI suites and require green.
- [ ] Commit the validator change.

### Task 2: Control-Plane Metadata and Release Gate

**Files:**
- Modify CIMOS authoritative Sheet/control-plane schema only where optional monetization fields are required.
- Modify Project 2 publishing/master schema only where optional monetization fields are required.
- Modify relevant Make completion/publisher/drainer filters.

**Interfaces:**
- Consumes `monetization_type`, `affiliate_provider`, `affiliate_url`, `cta_variant`, `affiliate_disclosure`.
- Produces publish eligibility only when VNext certification and affiliate validation both pass.

- [ ] Snapshot existing Make scenarios and sheet headers before mutation.
- [ ] Add optional affiliate columns without changing grandfathered content semantics.
- [ ] Add fail-closed filter: affiliate identities require canonical destination and disclosure PASS.
- [ ] Verify non-affiliate VNext and grandfathered rows retain existing eligibility behavior.
- [ ] Verify an intentionally malformed affiliate test row cannot cross the release gate without creating a public post.

### Task 3: First Affiliate Content Identity

**Files:**
- Control-plane row/content payload only; no public publication until all gates pass.

**Interfaces:**
- Produces one new VNext affiliate identity using the approved faceless-channel Voice QA angle.

- [ ] Create a new unique Content_ID with `quality_standard=CIMOS-QUALITY-VNEXT-1.0`.
- [ ] Store the canonical ElevenLabs affiliate URL and exact disclosure.
- [ ] Use the approved safer hook and retention-first structure.
- [ ] Remove unsupported claims about YouTube penalties, filter bypasses, unverified network evidence, or guaranteed performance.
- [ ] Generate platform-native title/description/hashtags with disclosure near the affiliate destination.
- [ ] Run all pre-render VNext gates plus affiliate validation.
- [ ] If natural TTS is unavailable, hold safely; do not authorize paid ElevenLabs usage implicitly.

### Task 4: End-to-End Verification and Measurement Binding

**Files:**
- Existing analytics/control-plane fields and docs as needed.

**Interfaces:**
- Consumes the first certified affiliate identity.
- Produces durable attribution fields for views/clicks/conversions/commission where those data are actually available.

- [ ] Verify one canonical narration and one canonical render only.
- [ ] Verify VNext certification plus affiliate validation before READY.
- [ ] Verify public package contains the exact destination and disclosure if/when published.
- [ ] Persist CTA variant and affiliate provider with the content identity.
- [ ] Record only actually available click/conversion/commission evidence; never fabricate missing provider analytics.
- [ ] Run final regression verification for normal non-affiliate publishing.
