# Hosted FFmpeg Renderer Design

## Status
Approved direction from user: replace the blocked Creatomate stage with a persistent hosted renderer and connect it into CIMOS between Voice and QA/READY queue.

## Goal
Create a zero/low-vendor-cost render subsystem that runs without the user's computer, produces 1080x1920 vertical MP4s, and hands only successfully rendered/validated files into the existing Make publishing queue.

## Current verified constraints
- Creatomate is blocked by insufficient credits and must not be required.
- The proven pilot final MP4 was rendered locally, which is not a persistent runtime.
- Make publishing schedulers are already active for 09:15, 13:15, and 18:15 PT and consume READY queue rows.
- Four verified YouTube publish identities exist: DAAS-Business, DAAS LIVE Media Group LLC, DAAS-Animations, and DAAS-Luxury.
- Existing production can create narration and store it in Google Drive.
- Existing GitHub Actions infrastructure is already proven in this repository.
- Duplicate provider execution must be prevented or reconciled before retrying ambiguous failures.

## Recommended architecture
Use GitHub Actions as the hosted FFmpeg compute worker, with Make acting as the job-control and storage bridge.

Flow:

`Research -> Script -> Voice -> RENDER_PENDING queue -> Make render-claim webhook -> GitHub Actions FFmpeg worker -> Make render-complete webhook -> Drive upload -> render QA -> READY publish queue -> existing Make schedulers -> YouTube -> publish writeback`

### Why GitHub Actions
- No new rendering vendor is required.
- FFmpeg runs on hosted Linux runners, so the user's computer can remain off.
- The repository already has functioning GitHub Actions.
- FFmpeg output can be deterministic and validated with ffprobe.
- The worker can be replaced later by Cloud Run or another service without changing the Make-side render job contract.

## Job acquisition model
The GitHub Actions workflow runs on a conservative recurring schedule and asks Make for at most one eligible render job per cycle.

Make's claim endpoint must only return jobs with status `RENDER_PENDING` and must atomically move the selected job to `RENDER_CLAIMED` (or equivalent) before responding. This prevents two workers from intentionally rendering the same content ID.

If no job exists, Make returns `204`/empty response and the Actions run exits successfully with no FFmpeg work.

## Render request contract
A claimed render job contains at minimum:
- `content_id`
- `channel_key`
- `voice_url` (temporarily downloadable URL)
- `script` or caption segments
- `scene_manifest`
- `visual_profile`
- `title`
- `description`
- `publish_slot`
- `attempt`
- `claim_token`

The worker must reject malformed requests before spending render time.

## Visual/render contract
Every final video must:
- be 9:16 vertical
- be exactly 1080x1920 output
- use H.264 video and AAC audio
- preserve audible narration
- include captions or designed on-screen text
- stay within the center-safe composition area for platform UI overlays
- use the channel profile's typography, pacing, visual treatment, hook framing, and CTA
- avoid cosmetic-only clones across channels

The renderer may initially use generated geometric/background assets and supplied media references. The interface must allow later addition of B-roll/image/video asset URLs without redesigning the job protocol.

## Channel differentiation
The renderer receives a `visual_profile` rather than hard-coding one global template. Profiles remain materially distinct across:
- DAAS-Business
- DAAS LIVE Media Group LLC
- DAAS-Animations
- DAAS-Luxury

Shared facts or audio infrastructure do not permit reuse of an identical finished video across channels.

## Worker behavior
1. Validate request schema and claim token.
2. Download narration and any remote assets.
3. Generate captions/timing data when supplied by the job; do not silently fabricate timing if required data is missing.
4. Assemble scenes to match narration duration.
5. Render with FFmpeg to a temporary MP4.
6. Run ffprobe QA checks.
7. POST the completed MP4 plus metadata to the Make completion webhook.
8. Exit nonzero on render/QA/upload failure so GitHub preserves evidence in the run history.

## ffprobe QA gate
Before Make can mark a job READY, the worker must verify at least:
- width = 1080
- height = 1920
- video codec = H.264
- audio stream exists
- duration is within expected tolerance relative to narration
- output file size > 0

The completion payload includes these measured properties. Make must not trust a bare `success=true` flag without the measured evidence.

## Make completion behavior
For a valid completion callback:
1. Validate `content_id`, `attempt`, and `claim_token` against the claimed job.
2. Reject stale or duplicate callbacks without republishing.
3. Upload final MP4 to Google Drive.
4. Record Drive file ID and render evidence.
5. Set render state to `RENDERED` / QA state to `QA_PASS` when checks are valid.
6. Insert or update the existing publish queue row to `READY` with the intended `publish_slot` and `channel_key`.
7. Never publish directly from the completion webhook; existing scheduled publisher remains the only release surface.

## Failure handling
Failures must be explicit and stateful:
- request invalid -> `RENDER_REJECTED`
- worker failure -> `RENDER_FAILED`
- callback missing by timeout -> `RENDER_TIMEOUT`
- QA failure -> `QA_FAIL`
- duplicate/stale callback -> ignored and logged

Retries use the same `content_id` with incremented `attempt`, and Make must inspect current state before issuing a retry.

## Security
The two Make endpoints (claim and completion) must require a shared secret or equivalent authentication. Do not commit active webhook credentials or authentication secrets to the repository.

Because GitHub secret-management is not exposed through the current connector, one one-time human action may be required to place the generated endpoint/auth values into GitHub Actions Secrets before production activation. The implementation must remain inactive until those values are present and a controlled canary passes.

## Activation strategy
1. Build worker and unit tests on `feat/hosted-ffmpeg-renderer`.
2. Build Make claim/completion scenarios inactive.
3. Run a controlled test request using a non-publish render job.
4. Verify MP4 dimensions/codecs/audio/duration and Drive upload.
5. Verify queue transition stops at READY and does not publish immediately.
6. Run one full canary through the existing scheduler on one channel.
7. Only after public channel verification, enable recurring render polling.

## Success criteria
The subsystem is considered production-ready only when a fresh controlled canary proves:
- hosted worker runs without local computer dependency
- narration is acquired successfully
- a 1080x1920 H.264/AAC MP4 is produced
- ffprobe QA passes
- final MP4 reaches Drive
- Make moves the correct job to READY exactly once
- existing scheduled publisher consumes it on the correct channel
- publish writeback records the provider video/channel identifiers
- no duplicate render or publish occurs during the canary

## Explicit non-goals for v1
- Replacing the existing Make publisher
- Re-enabling Creatomate
- Scaling beyond the four verified pilot channels
- Generating near-identical channel clones
- Claiming end-to-end autonomy before the hosted render canary is verified
