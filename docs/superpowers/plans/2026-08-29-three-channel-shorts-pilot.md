# Three-Channel Shorts Pilot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Extend the proven Project 2 Shorts lane to three differentiated YouTube channel identities with channel-safe publishing, idempotency, scheduling, verification, and analytics comparison.

**Architecture:** Keep the existing production/publish primitives, add a channel profile layer and channel-binding validation, then add a duplicate-execution guard before batch production. Each channel receives materially different creative output while sharing research inputs.

**Tech Stack:** Make.com, YouTube API, Google Drive, CIMOS Python Control Plane, GitHub.

**Spec:** `docs/superpowers/specs/2026-08-29-three-channel-shorts-pilot-design.md`

## Global Constraints
- 9:16 vertical, 1080×1920.
- No exact finished-video reuse across channels.
- Channel match must be verified before publish success.
- Budget target ≤6 Make credits per clean Short.
- Maintain ≥25% Make-credit reserve.
- Do not scale beyond three channels before repeated verified evidence.
- Creatomate is optional while its account has insufficient credits.

---

### Task 1: Verify Available YouTube Connections
**Files:** No code changes.
**Interfaces:** Produces a verified map of Make YouTube connection IDs to channel identities.
- [ ] Read the current YouTube publish module connection list through Make module specifications.
- [ ] Confirm each available connection's channel identity with a read-only YouTube request.
- [ ] Mark unverified logical roles as `UNBOUND`; never invent a channel binding.
- [ ] Record the verified mapping in pilot evidence.

### Task 2: Add Channel Profiles
**Files:** Create `ops/channel_profiles/three_channel_pilot.json`.
**Interfaces:** Produces per-channel creative and metadata rules consumed by production.
- [ ] Define three profiles: Cyber Practical, AI & Tech Explainers, Consumer Tech Tips.
- [ ] Give each profile unique hook, tone, scene, typography, pacing, CTA, title, description, and hashtag rules.
- [ ] Include account binding only when Task 1 verifies it.
- [ ] Validate the JSON and commit.

### Task 3: Close Live Duplicate-Execution Gap
**Files:** Modify/create CIMOS idempotency integration evidence/config as appropriate.
**Interfaces:** Consumes `content_id`; produces one accepted production execution per channel/content variant.
- [ ] Define variant key `<topic_id>:<channel_profile>:v1`.
- [ ] Reject/reconcile repeated production requests using the same variant key before paid/provider work.
- [ ] Test the guard with a duplicate request and confirm only one provider-side production occurs.
- [ ] Record the result.

### Task 4: Produce First Differentiated Batch
**Files:** Create batch evidence under `ops/canaries/`.
**Interfaces:** Consumes one topic brief; produces up to three distinct Shorts, one per bound channel.
- [ ] Generate channel-specific scripts rather than text substitutions.
- [ ] Generate/assign narration treatment per profile.
- [ ] Render independent scene systems.
- [ ] Run QA independently for each output.
- [ ] Create independent SEO metadata.

### Task 5: Schedule and Verify
**Files:** Update batch evidence under `ops/canaries/`.
**Interfaces:** Consumes QA-approved MP4 + metadata + verified channel binding; produces scheduled/public YouTube post evidence.
- [ ] Upload approved assets.
- [ ] Schedule posts in advance at the approved pilot slots.
- [ ] Read back YouTube status after publish.
- [ ] Verify video ID, channel ID, privacy/public state, and URL.
- [ ] Do not mark `PUBLIC_VERIFIED` when channel identity mismatches.

### Task 6: Compare Analytics and Gate Expansion
**Files:** Create/update analytics evidence under `ops/canaries/`.
**Interfaces:** Consumes per-channel analytics; produces next-batch optimization decision.
- [ ] Capture views, likes, comments, and available retention/watch signals per channel.
- [ ] Compare hook/style/topic response.
- [ ] Choose `hold`, `iterate`, or `scale` per profile from evidence.
- [ ] Keep total active pilot channels ≤3 until repeated proof.
