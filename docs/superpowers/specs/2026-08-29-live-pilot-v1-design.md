# CIMOS Live Pilot v1 Design

## Goal
Prove one real monetizable content lane end-to-end under CIMOS Control Plane governance: Idea -> Production -> Render -> QA -> YouTube Publish -> Public Verification -> Analytics -> Optimization.

## Scope
One Project 2 canary only. No expansion to other channels or queues. Reuse existing Make connections and the working Project 2 natural-voice production path. Build isolated on-demand render/publish adapters rather than altering legacy TEST-001 scenarios.

## Live Components
- Production: `PROJECT2-W05-NATURAL-VOICE — PRODUCTION v1` (Make scenario 6073174).
- Render: new isolated on-demand Creatomate adapter using template `b6829a77-b0c5-4180-846b-19619073a876` and modification `CIMOS-Voiceover.source`.
- Publish: new isolated on-demand YouTube uploader using existing `DAAS Business — YouTube` connection.
- Verification: require a real YouTube video ID and independently reachable public URL before treating the post as verified.
- Analytics: ingest actual video metrics only after public verification.
- Optimization: produce the next structured recommendation from measured evidence.

## Safety and Governance
- One canary only.
- Idempotency key is the content ID for every mutating adapter.
- No legacy TEST-001 asset/hash gates are modified.
- No claim of publication until a real YouTube URL is verified.
- No scale unlock from this single canary; repeated successful cycles remain required.
- Content must be original, policy-compliant, not made for kids, and synthetic-media disclosure must be set accurately.

## Canary Content
Evergreen cyber-defense explainer: phone privacy settings users should review. Short-form vertical content with an original script, natural narration, clear visual treatment, captions, and educational metadata.

## Success Criteria
1. Production returns a durable narration artifact.
2. Creatomate returns a completed MP4 render.
3. QA confirms playable vertical video, audio, captions/legibility, metadata, and no obvious policy defect.
4. YouTube returns a video ID.
5. Public URL is independently reachable and channel identity matches.
6. Analytics snapshot is recorded after verification.
7. Optimization decision is recorded from measured data.
