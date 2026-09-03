# Project 2 Production Control Plane Design

Date: 2026-09-03
Status: Approved design; implementation pending plan and review

## Objective

Make Project 2 continuously autonomous and fail closed:

`QA-approved job → atomic claim → FFmpeg render → R2 verification → Buffer fan-out → platform-status verification → analytics-ready record`.

No current Buffer queue item is modified by this design.

## Proven state and root cause

- A 60-second V3 master can render, upload to R2, and be accepted by Buffer.
- YouTube and Facebook received a sent post during the controlled handoff proof.
- The hosted renderer is healthy.
- The current claim endpoint, `CIMOS 6CH — RENDER CLAIM v4 ONE-SHOT`, returns an empty HTTP 204 by design. Its label identifies it as a non-publish canary. It cannot supply production work.
- The existing Project 2 V3 workflow verifies R2 media but has no automatic production callback to the Buffer fan-out routes.

## Canonical job record

Every production item must have one immutable `content_id` and one mutable state record:

| Field | Purpose |
|---|---|
| content_id | Permanent idempotency key |
| state | READY_TO_RENDER, RENDERING, R2_VERIFIED, ROUTE_PENDING, SENT, RETRY, HOLD, DEAD_LETTER |
| claim_token / claimed_at | Atomic ownership and lease |
| source metadata | voice URL, script, title, description, visual profile |
| r2_url / render_evidence | Verified delivery proof |
| route status | One independent record for YouTube, Facebook, TikTok |
| retry_count / next_attempt_at | Bounded recovery |
| Buffer post id / external link | Publishing proof |

## Production path

1. QA creates a `READY_TO_RENDER` record only after all quality gates pass.
2. The claim service returns exactly one unclaimed, eligible record and changes it to `RENDERING`.
3. GitHub Actions renders and validates 1080×1920, H.264/AAC, 30 fps, 60 seconds.
4. The renderer uploads the master to R2 and verifies public HTTP 200.
5. A completion webhook atomically records R2 proof and creates three independent route jobs.
6. Existing Buffer route modules create one post per channel, keyed by `content_id + channel`.
7. A verifier records sent/error/processing status. TikTok remains `PROCESSING` until Buffer reaches sent or error.
8. Failures never publish; they enter bounded retry or dead-letter state.

## Idempotency and safety

- Never create more than one Buffer post for the same `content_id + channel`.
- Never reclaim an active lease.
- Never post from a canary, a HOLD record, a failed QA record, or unverified R2 media.
- Existing queued or sent posts are read-only.
- Duplicate delivery callbacks are successful no-ops.

## Implementation boundary

The first production implementation is Project 2 only, using the existing YouTube, Facebook, and TikTok Buffer routes. Instagram remains excluded.
