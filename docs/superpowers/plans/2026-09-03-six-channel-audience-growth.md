# Six-Channel Audience Growth Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add an approval-gated Ω PRIME/CIMOS audience-content control plane for Community Posts, polls, quizzes, and image posts across all six channels.

**Architecture:** Add a pure-Python audience-content contract and state machine beside the existing render and quality contracts. The control plane creates only Studio-ready drafts; a provider receipt is mandatory before PUBLISHED. Video queues remain outside its interfaces.

**Tech Stack:** Python 3.12, dataclasses, pytest, existing CIMOS control package, Google Sheets/Make Studio handoff.

**Spec:** docs/superpowers/specs/2026-09-03-six-channel-audience-growth-design.md

## Global Constraints

- Applies only to DAAS-BUSINESS, DAAS-LIVE-MEDIA-GROUP, DAAS-ANIMATIONS, DAAS-LUXURY, DAAS-CLIPS, and SIGNAL-FILES.
- Valid types: COMMUNITY_POST, POLL, QUIZ, IMAGE_POST.
- Default state is DRAFT; no automatic Community publishing.
- Video queues, scheduled videos, and legacy published videos are unchanged.
- PUBLISHED requires a non-empty provider receipt or Studio URL.
- Missing metrics remain UNKNOWN.

---

### Task 1: Audience-content contract and channel playbooks

Files:
- Create: src/cimos_control/audience_content.py
- Create: tests/test_audience_content.py

Interfaces:
- Produces: AudienceContentError, AudienceContentDraft, parse_audience_content(data).
- Consumes: allowed channel keys from render_contract.py.

- [ ] Step 1: Write a failing test that rejects a POLL with fewer than two unique options.
- [ ] Step 2: Run pytest tests/test_audience_content.py::test_poll_requires_two_to_four_unique_options -v; expected failure because module is absent.
- [ ] Step 3: Implement AudienceContentDraft with audience_content_id, channel_key, content_type, body, poll_options, image_asset_ref, cta, source_refs. Validate channel, type, non-empty body/source refs, POLL/QUIZ options, and IMAGE_POST asset reference.
- [ ] Step 4: Run pytest tests/test_audience_content.py -v; expected pass.
- [ ] Step 5: Commit with message feat: add audience content contract.

### Task 2: QA-gated audience lifecycle

Files:
- Modify: src/cimos_control/audience_content.py
- Modify: tests/test_audience_content.py

Interfaces:
- Produces: AudienceStatus and advance_audience_status(draft, status, qa, receipt=None).

- [ ] Step 1: Write a failing test proving approval_status PENDING cannot reach STUDIO_READY.
- [ ] Step 2: Run that test and confirm failure.
- [ ] Step 3: Implement only DRAFT → QA_PENDING → APPROVED → STUDIO_READY → PUBLISHED → MEASURED. Require rights_qa, policy_qa, brand_qa, approval_status all PASS before STUDIO_READY; require receipt before PUBLISHED.
- [ ] Step 4: Run pytest tests/test_audience_content.py -v; expected pass.
- [ ] Step 5: Commit with message feat: gate audience content lifecycle.

### Task 3: Measurement record and SI recommendation input

Files:
- Modify: src/cimos_control/audience_content.py
- Modify: src/cimos_control/shadow_intelligence.py
- Modify: tests/test_audience_content.py
- Modify: tests/test_shadow_intelligence.py

Interfaces:
- Produces: AudienceMeasurement and audience_recommendation(measurement).

- [ ] Step 1: Write a failing test proving an empty measurement returns HOLD.
- [ ] Step 2: Run it and confirm failure.
- [ ] Step 3: Implement impressions, votes, likes, comments, subscribers_gained as optional integers; never infer missing values. Return SCALE only against a measured channel baseline, otherwise OPTIMIZE or HOLD.
- [ ] Step 4: Run pytest tests/test_audience_content.py tests/test_shadow_intelligence.py -q; expected pass.
- [ ] Step 5: Commit with message feat: add audience measurement recommendations.

### Task 4: Studio handoff and queue schema

Files:
- Create: ops/audience_content_queue_schema.json
- Create: ops/audience_content_studio_handoff.md
- Modify: src/cimos_control/audience_content.py
- Modify: tests/test_audience_content.py

- [ ] Step 1: Write a failing test proving record_studio_receipt rejects an empty receipt.
- [ ] Step 2: Run it and confirm failure.
- [ ] Step 3: Implement receipt capture and the queue schema including all fields in the approved design. Document authorized Studio handoff and receipt capture.
- [ ] Step 4: Run pytest tests/test_audience_content.py -q; expected pass.
- [ ] Step 5: Commit with message feat: add Studio audience handoff contract.

### Task 5: Six-channel no-publish verification

Files:
- Create: ops/audience_content_six_channel_canary.json
- Modify: tests/test_audience_content.py

- [ ] Step 1: Write a failing test producing one approved channel-specific draft per allowed channel.
- [ ] Step 2: Run it and confirm failure.
- [ ] Step 3: Add original, channel-specific fixtures with full PASS QA; verify every result is STUDIO_READY and none is PUBLISHED.
- [ ] Step 4: Run pytest -q; expected pass.
- [ ] Step 5: Commit with message test: verify six channel audience drafts.

## Self-Review

- Tasks 1–2 cover content types, QA, lifecycle and safety.
- Task 3 covers evidence-based SI measurement.
- Task 4 covers queue and Studio handoff.
- Task 5 proves all six channels with no publication side effect.