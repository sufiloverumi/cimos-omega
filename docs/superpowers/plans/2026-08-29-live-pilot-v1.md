# CIMOS Live Pilot v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Prove one real Project 2 canary from original idea through public YouTube verification, analytics, and optimization.

**Architecture:** Reuse the working Project 2 natural-voice Make scenario, add isolated on-demand Creatomate render and YouTube publish adapters, and preserve Control Plane evidence gates. Legacy TEST-001 scenarios remain untouched.

**Tech Stack:** Make.com scenarios, Creatomate, Google Drive, YouTube Data API via Make, CIMOS Control Plane Python package, GitHub.

**Spec:** `docs/superpowers/specs/2026-08-29-live-pilot-v1-design.md`

## Global Constraints
- One canary only.
- No legacy TEST-001 mutation.
- No published status without a verified public URL.
- No scale unlock from one canary.
- Original policy-compliant content only.

---

### Task 1: Create isolated live adapters
**Files:**
- No production source-code change required for the first canary.
- Make: create `CIMOS LIVE PILOT — RENDER v1` and `CIMOS LIVE PILOT — YOUTUBE PUBLISH v1`.

**Interfaces:**
- Render consumes `content_id`, `voice_url`; produces `render_id` and render status/URL evidence.
- Publish consumes `content_id`, `render_url`, `title`, `description`; produces `video_id`, `privacy_status`, `upload_status`.

- [ ] Inspect exact module schemas and reuse existing valid connections.
- [ ] Create render adapter inactive, validate, then activate.
- [ ] Create publish adapter inactive, validate, then activate.
- [ ] Run non-publishing structural checks before the canary.

### Task 2: Produce the canary
- [ ] Write one original 130–150 word cyber-defense script with a 3-second hook, retention loop, and CTA.
- [ ] Run Project 2 natural-voice production with a unique content ID.
- [ ] Capture the durable narration URL and execution evidence.

### Task 3: Render and QA
- [ ] Submit one Creatomate render using the approved narration source.
- [ ] Poll render status until completed or failed.
- [ ] Verify MP4 URL, dimensions/orientation, duration, and non-zero file size.
- [ ] Check title, description, policy flags, and synthetic-media declaration.

### Task 4: Publish and verify
- [ ] Upload exactly one video to the DAAS Business YouTube connection.
- [ ] Capture the returned YouTube video ID.
- [ ] Construct the canonical watch URL and independently verify it is publicly reachable.
- [ ] Record public verification evidence; do not advance on provider claim alone.

### Task 5: Measure and optimize
- [ ] Fetch available real metrics after verification.
- [ ] Store a normalized analytics snapshot when metrics exist.
- [ ] Generate the first optimization decision from evidence.
- [ ] Document the canary result and remaining graduation count.

### Verification
- Each external mutation uses one unique content ID and is executed once.
- Every Make run must finish without incomplete executions.
- Public verification must be independent of the upload response.
- Failure at any gate stops forward progress and records the blocker instead of faking success.
