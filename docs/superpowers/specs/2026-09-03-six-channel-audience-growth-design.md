# Ω PRIME / CIMOS Six-Channel Audience Growth Module

## Purpose
Add a controlled audience-growth lane for every active CIMOS channel:
DAAS Business, DAAS Live Media Group, DAAS Animations, DAAS Luxury, DAAS Clips, and Signal Files.

The module produces and measures four content types:
- Community Post
- Poll
- Quiz
- Image Post

It supplements, and never alters, the existing video render, scheduling, or publishing lanes.

## Safety and Authority
- Default state is DRAFT.
- Every item requires approval, rights, policy, and brand checks before it is eligible for publishing.
- No post is automatically published through an unsupported or unofficial API.
- Final YouTube Community publishing is executed only through an authorized YouTube Studio session.
- Video queue, scheduled videos, and published legacy videos are immutable to this module.
- Each final published post must record its Studio URL or provider identifier before it becomes PUBLISHED.

## Control-Plane Contract
Each item has:
`audience_content_id`, `channel_key`, `content_type`, `body`, `image_asset_ref`,
`poll_options`, `cta`, `source_refs`, `rights_qa`, `policy_qa`,
`brand_qa`, `approval_status`, `publish_status`, `published_url`,
`published_at`, `impressions`, `votes`, `likes`, `comments`,
`subscribers_gained`, and `learning_status`.

Valid lifecycle:
`DRAFT → QA_PENDING → APPROVED → STUDIO_READY → PUBLISHED → MEASURED`.

A missing final Studio receipt keeps an item at `STUDIO_READY`.

## Channel Strategy
- DAAS Business: practical operator questions, checklists, and decision polls.
- DAAS Live Media Group: creator-business lessons and operating-system polls.
- DAAS Animations: character choices, story forks, and approved original stills.
- DAAS Luxury: taste, craftsmanship, design preference polls, and rights-safe images.
- DAAS Clips: satisfying-system comparisons and simple choice polls.
- Signal Files: mystery prompts, audience theories, and narrative-choice polls.

## Publication Cadence
Initial safe cadence: up to three approved audience items per channel per week, with no more than one item per channel in 24 hours. SI adjusts only after measured evidence exists.

## Verification
A six-channel dry run must prove:
1. an incomplete item cannot reach STUDIO_READY;
2. a fully approved item produces a channel-specific Studio-ready draft;
3. a published receipt is captured before status becomes PUBLISHED;
4. SI receives measurement fields without fabricating metrics.

## Delivery Sequence
1. Add the queue/schema and QA contract.
2. Add six channel playbooks and draft generation.
3. Add Studio handoff and receipt capture.
4. Run one no-publish dry run per channel.
5. Enable controlled publishing and measurement.
