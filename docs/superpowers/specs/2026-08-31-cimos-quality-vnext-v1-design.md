# CIMOS QUALITY VNext v1.0 — Deployment Design

## Status
APPROVED for deployment by project owner on 2026-08-31.

## Purpose
Make CIMOS QUALITY VNext v1.0 the mandatory parent quality standard for every newly-created DAAS/CIMOS autonomous content identity while preserving existing PUBLISHED, READY, and intentionally in-flight identities without regeneration or duplication.

## Canonical Flow
DISCOVER → INTENT/SEO → SCRIPT → SCRIPT QA → VOICE → VOICE QA → VISUAL PLAN → RENDER → AV QA → PACKAGE → SEO QA → RIGHTS/POLICY/ORIGINALITY QA → VNEXT_CERTIFIED → READY → PUBLISH → VERIFY → ANALYTICS → LEARN → OPTIMIZE → REPEAT

## Mandatory Standard
### Intent + SEO
- Determine viewer/search intent before scripting.
- Determine primary query/topic, semantic entities, audience problem/desire, promise, and angle.
- Spoken script, on-screen text, title, thumbnail concept, description, hashtags, and playlist/series routing must describe the same viewer intent.
- No keyword stuffing.

### Script
Required sequence:
HOOK → PROMISE → VALUE FAST → EVIDENCE → RETENTION LOOP → PAYOFF → CTA

Rules:
- Hook should establish curiosity, tension, benefit, surprise, or relevance in the opening seconds.
- No greetings, generic introductions, unnecessary setup, filler, repetition, or article-style phrasing.
- Evidence must be factual/logical/example-based where appropriate.
- Retention loop must create a legitimate reason to continue.
- Payoff must satisfy the original promise; no bait-and-switch.
- CTA must be natural and proportionate.

### Audio
- Natural, conversational, confident, expressive, human-like narration.
- Natural pauses, cadence variation, pronunciation, and strategic emphasis.
- Clearly robotic output is an automatic VOICE_QA failure.
- VOICE_QA evaluates naturalness, intelligibility, pronunciation, pacing, cadence, energy/emotional fit, topic suitability, and artifacts/noise.

### Video
- Master format: 1080×1920, 9:16 vertical.
- Mobile-safe composition.
- Use relevant B-roll, kinetic captions, diagrams/charts, motion graphics, animated highlights, zoom/pan, pattern interrupts, visual evidence, and clean story-driven transitions where useful.
- Visual changes must improve comprehension, evidence, emotion, or retention. Random filler imagery is rejected.

### Packaging
Generate before READY:
- search-aligned title
- natural description
- primary topic/query
- semantic keywords/entities
- concise relevant hashtags
- playlist/series routing where applicable
- thumbnail concept/text where applicable

Hard alignment rule:
Viewer Intent = Script Promise = Video Content = Title Promise = Thumbnail Promise

## Certification Contract
Every newly-created VNext identity must carry:
- quality_standard = CIMOS-QUALITY-VNEXT-1.0
- INTENT_QA
- SCRIPT_QA
- VOICE_QA
- VISUAL_QA
- FORMAT_QA
- CAPTION_QA
- AUDIO_QA
- SEO_QA
- METADATA_QA
- RIGHTS_QA
- POLICY_QA
- ORIGINALITY_QA
- VNEXT_CERTIFIED

VNEXT_CERTIFIED may be TRUE only when every mandatory gate is PASS.

New VNext content is publishable only when READY + VNEXT_CERTIFIED=TRUE.
Anything incomplete or failed becomes HOLD_QUALITY and must not publish.

## Scope
Applies to:
- CIMOS 6CH factory
- Project 2 new identities
- Signal Files
- DAAS Business
- DAAS LIVE Media Group
- DAAS Animations
- DAAS Luxury
- DAAS Clips
- future DAAS/CIMOS autonomous content projects unless explicitly exempted by a newer approved standard

## Grandfathering
Do not regenerate solely for VNext migration:
- existing PUBLISHED identities
- existing READY identities
- intentionally in-flight identities at cutover

TEST-001 and historical commissioning assets remain archive/reference only and are not production owners.

## Runtime Ownership
- GitHub: canonical machine-readable quality contract and deterministic validators.
- Make/CIMOS: orchestration, connector/OAuth actions, control-sheet state, publishing gates.
- Controllers: generate only new VNext identities after cutover and recover safely.
- Renderer: enforce deterministic technical AV validation and carry quality metadata/evidence forward.
- Publishers: fail closed on missing/failed VNext certification for new identities.
- Analytics: associate outcomes with quality version and feed learning into future revisions.

## Safety / Reliability Constraints
- Preserve one-claim rendering and idempotency doctrine.
- Never duplicate an existing content identity or final YouTube publication.
- Reconcile external truth before retry.
- TTS remains globally serialized according to current quota doctrine.
- Lane-specific failures must not stop healthy lanes.
- No paid fallback provider without explicit authorization.
- Quality failure is HOLD_QUALITY, not silent downgrade.

## Cutover
T0 occurs when the live implementation is enabled.
- Pre-T0 existing identities are grandfathered.
- The first newly-created identity after T0 must carry CIMOS-QUALITY-VNEXT-1.0 and pass all mandatory gates before publication.

## Version Governance
- v1.0: immutable approved baseline.
- v1.0.x: implementation/wording correction without changing quality philosophy.
- v1.x: backward-compatible quality additions.
- v2.0: material quality-contract or production-philosophy change requiring explicit approval.

Each content identity permanently records the quality version under which it was produced.
