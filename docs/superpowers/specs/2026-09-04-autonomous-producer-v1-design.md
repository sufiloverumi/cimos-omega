# Ω PRIME — CIMOS AUTONOMOUS PRODUCER v1

Date: 2026-09-04
Status: Design approved in chat; implementation pending written-spec review
Owner: DAAS LIVE Media Group / Ω PRIME

## Objective

Build the missing upstream producer that continuously converts `NEXT_REQUIRED` demand into a complete, channel-specific, policy-compliant VNext render job for all 15 canonical CIMOS YouTube channels.

The producer must create fresh scripts, scene plans/assets, expressive audio, BGM/SFX, captions, packaging, provenance/compliance evidence, and a fully formed render contract without falling back to repetitive template-card content.

## Architectural decision

Use a hybrid control plane:

- Make.com remains the orchestration/state machine and owns demand lifecycle, retries, idempotency, scheduling handoff, and cross-system telemetry.
- GitHub/Python is the deterministic creative-contract engine and validation layer.
- GitHub Actions + FFmpeg remain the zero-cost-first render path.
- Existing VNext/FINAL AV/policy gates remain fail-closed and are not bypassed.
- One central producer serves all 15 channels through per-channel DNA profiles rather than creating 15 independent generators.

## Rolling-buffer contract

Each active channel must maintain a target buffer of at least one fully rendered, QA-approved, privately uploaded/scheduled successor.

State flow:

`PUBLISHED -> NEXT_REQUIRED -> PRODUCER_CLAIMED -> CREATIVE_READY -> ASSETS_READY -> AUDIO_READY -> PACKAGING_READY -> COMPLIANCE_READY -> RENDER_PENDING -> RENDERED -> FINAL_AV_PASS -> READY_TO_SCHEDULE -> YOUTUBE_SCHEDULED -> PUBLISHED`

Publishing success creates the next demand only once. Demand rows and content IDs must be idempotent so retries cannot create duplicate videos.

## Producer stages

### 1. Demand and channel context

Input: `NEXT_REQUIRED` demand row.

Producer resolves:
- canonical channel key
- Channel DNA / genre
- current queue depth
- target publish window and stagger offset
- recent titles/topics/hooks/opening visual patterns/opening audio patterns
- recent performance signals where available
- recent series state for story/animation channels

### 2. Topic and angle selection

Generate/select a topic that:
- fits the channel genre and viewer intent
- is not a semantic duplicate of recent content
- has a distinct editorial angle
- does not depend on scraped/transcribed creator content
- has sufficient factual/source confidence for the niche

Finance, health-like, news-like, legal-like, or otherwise sensitive claims must use stronger evidence rules and avoid unsupported personalized advice.

### 3. Original script + hook

Generate an original script with channel-specific structure, pacing, and tone.

Hard requirements:
- original script evidence
- channel genre match
- unique hook family relative to recent items
- hook semantic similarity below the configured threshold
- distinct opening visual and audio pattern
- no transcript rewriting as the primary transformation
- split long narrative/animation scripts into Part 1/2/3 when required rather than compressing them unnaturally

### 4. Storyboard and scene contract

Create a timed scene manifest that maps script meaning to visuals.

For every scene:
- start/end timing
- caption text
- visual intent
- asset type
- asset provenance
- visual-match evidence
- motion/editing treatment
- optional/required SFX cue

Channel-specific visual grammar applies. Examples:
- Animations: character/action continuity, cinematic story scenes, emotional progression
- Finance: charts, numbers, contextual visuals, explanatory graphics
- Tech: UI/device/demo visuals
- Luxury: premium cinematic footage, slower elegant pacing
- Facts: rapid proof/context visuals
- Stories: narrative scenes and conflict/payoff progression

Universal colored text cards are prohibited as a default production pattern.

### 5. Scene asset acquisition/generation

Asset policy is zero-cost-first and provenance-first.

Permitted sources:
- owned/generated assets with clear provenance
- licensed assets whose license permits the intended commercial use
- public-domain assets where verified
- user-provided/authorized assets

Blocked by default:
- unlicensed logos/brand assets
- recognizable fictional characters/IP without rights basis
- scraped creator footage
- unknown-rights music/SFX/images/video
- real-person likeness/voice without required consent under strict CIMOS rules

Every asset must carry source/provenance metadata into the job evidence.

### 6. Voice, BGM, SFX and timing

Producer creates or selects:
- expressive narration appropriate to the channel
- channel-appropriate BGM
- meaningful SFX where useful
- voice/caption/scene timing map

Requirements:
- no robotic monotony
- audio layering for appropriate content
- no repeated opening audio pattern on consecutive/recent Shorts
- loudness/clipping targets remain enforced downstream
- cloned/real-person voice use is blocked unless strict consent/rights evidence is present

### 7. Caption design

Generate mobile-safe captions with channel-specific style.

Requirements:
- short readable phrases rather than paragraph cards
- safe-zone compliance
- timing aligned with spoken content
- emphasis/highlight treatment for key words
- style variation by channel DNA
- no excessive obstruction of important visuals

### 8. Packaging

Produce:
- title
- description
- primary search query
- first-frame/thumbnail promise
- relevant hashtags
- source/credit/disclosure text where required
- optional CTA

Packaging must pass:
- channel fit
- non-misleading title/first-frame promise
- title-pattern diversity
- no generic hashtag stuffing
- no deceptive metadata
- no repetitive portfolio-wide packaging formula

### 9. Platform/policy/compliance evidence

Producer must submit raw evidence, not self-declared PASS flags. The existing render boundary recomputes pass/fail.

Required evidence covers:
- originality/authenticity
- reuse/transformation
- realistic AI/altered-content disclosure decision
- misleading-content safety
- mass-production/repetition risk
- human-value/editing variation
- IP rights/provenance
- likeness/voice consent where applicable
- paid/sponsored disclosure where applicable

YouTube upload uses the computed `contains_synthetic_media` value. Clearly unrealistic animation/fantasy or production-assistance-only AI is not automatically marked realistic synthetic media; realistic generated/altered people, places, or events require the appropriate disclosure decision.

For paid/sponsored content, CIMOS internal policy requires an early, high-contrast visual disclosure lasting at least 3 seconds and an audible disclosure when the endorsement is spoken. This is an internal deterministic standard, not a claim that the FTC universally mandates an exact three-second duration.

`HUMAN_REVIEWED` must never be fabricated. Automated jobs may pass `HUMAN_VALUE_QA`; `HUMAN_REVIEWED` is reserved for a real human action.

### 10. Render handoff

Only a complete VNext job reaches the renderer.

The job must include, at minimum:
- content/channel identifiers
- script
- hook/channel DNA evidence
- recent-hook/opening history
- voice URL
- scene manifest and asset URLs
- BGM/SFX data where applicable
- caption/timing data
- title/description/SEO/thumbnail promise
- provenance/policy/human-value evidence
- publish slot
- claim token / attempt

The existing render contract and downstream Make publisher remain the final authority. Missing/invalid evidence fails closed.

## Queue/replenishment rules

1. Maintain minimum `1 scheduled successor` per active channel.
2. Never create more demand when a channel already has enough eligible/scheduled inventory.
3. A publish event decrements the buffer and creates one replacement demand.
4. Failed creative/assets/compliance jobs regenerate within bounded retry rules; they do not advance to render.
5. Persistent failure writes a durable blocked reason rather than looping indefinitely.
6. Once the one-ahead system is stable, buffer target may be increased to 2 or 3 without redesign.

## Multi-format boundary

Producer v1 focuses on YouTube Shorts as the fully automated publishable format.

The same topic/Channel DNA engine may also create `COMMUNITY_TEXT`, `COMMUNITY_IMAGE`, and `POLL` packages, but those remain in `READY_FOR_NATIVE_POST` until a supported YouTube Community publishing surface is available. The system must never report these as posted without provider proof.

## Language scope

V1 is English-first for production safety and consistency.

Localization is a downstream expansion path: proven English winners may be adapted into Spanish and other languages only after performance evidence and a localization-specific originality/voice/cultural QA layer are implemented. V1 must not multiply the 15-channel workload by translating every item automatically.

## Observability and business assertions

Every run must report business-level state, not only scenario success:
- demand claimed
- channel/content ID
- producer stage reached
- regeneration/blocked reason
- assets produced/resolved
- compliance outcome
- render handoff ID
- scheduled YouTube video ID and publish time when available
- replacement demand created after publish

A `SUCCESS` execution with no eligible output is not considered production success.

## Failure and safety model

Fail closed on:
- missing provenance or rights basis
- repetitive/near-duplicate hook/topic/opening patterns
- template-only editing
- missing required AI disclosure decision
- misleading metadata
- likeness/voice consent problems
- unresolved sensitive factual claims
- missing channel-specific visuals/audio
- missing packaging/compliance evidence

No direct/manual publisher may bypass Producer v1 + VNext + FINAL AV + policy gates.

## Success criteria for v1

Producer v1 is considered operational only when all of the following are demonstrated with evidence:

1. All 15 canonical channels can resolve a Channel DNA producer profile.
2. A seeded `NEXT_REQUIRED` demand can generate a complete valid job without hand-editing fields.
3. At least one non-animation channel completes demand -> producer -> render -> FINAL AV -> YouTube scheduled.
4. DAAS Animations completes the same flow using real story-scene assets, synchronized voice/captions, BGM and SFX rather than text cards.
5. A publish event creates exactly one successor demand for that channel.
6. Duplicate/repetitive/IP/disclosure failures are demonstrated to stop before render/publish.
7. CI and controlled production tests are green.
8. No old static claim generator or direct bypass is reactivated.

## Implementation boundaries

Producer v1 will not claim:
- autonomous YouTube Community-post publishing where the supported API action does not exist
- fake human review
- perfect autonomous fact verification for all possible sensitive claims
- 100% autopilot until the end-to-end successor loop is externally proven on production content

## Planned code/system touchpoints

Expected implementation areas:
- new producer modules under `src/cimos_control/`
- channel producer profiles building on existing `channel_dna.py`
- producer job/asset/packaging/compliance contracts
- tests written before implementation (TDD)
- GitHub Actions producer workflow
- Make demand-claim / producer-dispatch / completion-state wiring
- `ProductionDemand` and inventory metadata mapping
- existing renderer/publisher integration only through current fail-closed contracts

No existing quality/policy gate will be weakened to make Producer v1 pass.
