# Render requests (produce only)

Commit ONE **new** file `R-YYYYMMDD-NNN-<anything>.json` here **on main** to render up to `max_jobs` (1–6) videos, one at a time.
Workflow: `.github/workflows/omega-render-requests.yml`. Output: artifact `produced-<content_id>-<run_id>` (MP4 + record, 7 days),
and a durable entry in `production_ledger.json` on branch `omega-ledger` (content_id, script SHA-256, media SHA-256, run, request).
Nothing is delivered, scheduled or published from here. To deliver one, run `omega-pilot` phase `deliver` with
`produce_run_id=<run id>` and `content_id=<content id>` and a named approver.

## Owner controls (repository variables — only repo admins can set them)
| Variable | Meaning | Unset |
|---|---|---|
| `OMEGA_RENDER_ENABLED` | `true` = renders allowed (kill switch) | nothing renders |
| `OMEGA_RENDER_MONTHLY_MINUTES` | Actions minutes this repository may have used this calendar month (UTC) before renders stop | nothing renders |
| `KOKORO_ONNX_SHA256`, `KOKORO_VOICES_SHA256` | override the pinned model hashes | pinned defaults apply |

Minutes used are **measured** at the start of every run from the Actions API: every job of every workflow in this repository
created this month, whatever its conclusion (failed, cancelled and re-run attempts included; running jobs count up to now),
each rounded up to a whole minute as GitHub bills. A video is admitted only if `used + 12 (run overhead) + 12 × videos` fits.
Canary evidence: about 2 billed minutes per video, so the reservation is about 6× the expected cost.
This is a workflow guard. **The only hard financial cap is the GitHub spending limit** (Settings → Billing → Spending limit for
Actions), which the owner must set to keep total spend inside the $10 ceiling.

## Request
```json
{"request_id": "R-20261130-001", "phase": "produce", "requested_by": "ChatGPT for <owner>", "max_jobs": 1,
 "jobs": ["omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json"]}
```
`jobs` may be `"AUTO"`: the next eligible videos from the batch-18 queue, only for channels whose unpublished reserve
(produced in the ledger, not SUBMITTED/CONFIRMED in the publish ledger) is below 4, never above 24 in total; smallest
reserve first, FIFO inside each channel. Ready-made requests for batch 18: `omega-one/batch-18-2026-11-30/requests/`
(kept there so merging cannot trigger them; copy one at a time into this folder on main).

## Hourly automation (ChatGPT)
Each hour, commit a NEW file `R-<UTC yyyymmdd>-<UTC HH>0-auto.json` with `"jobs": "AUTO"` and `"max_jobs": 1..6`. If the
hour's file already exists, use the next digit (`...-<HH>1-auto.json`). A request id is used once: a handled or refused id is
never evaluated again, so fix a refused request by committing it under a new id.

## Guarantees
- Every run evaluates **all** request files the ledger has not closed, so a run GitHub cancels while pending loses nothing.
  Malformed requests are refused with reasons (the `refusals` job fails visibly) and recorded as REFUSED; valid requests
  in the same run still render. Requests skipped for budget stay open and render on a later push when minutes allow.
- A content_id in the production ledger (or with a live `produced-*` artifact) is never rendered again, unless
  `"force_rerender": true` with a `"rerender_reason"`. A render whose media SHA-256 already belongs to another content_id
  is not recorded and the `record` job fails visibly.
- A video is "produced" only if the QA verification step passes: status HOLD_EDITORIAL_REVIEW, verdict
  ELIGIBLE_FOR_EDITORIAL_REVIEW, final AV PASS, audio QA PASS/WARN. Anything else uploads `failed-*`; the request is closed
  with the video listed as `not_rendered` (never retried automatically) and the video stays eligible for a new request.
- One active render in the repository: this workflow and `omega-pilot` produce share concurrency group `omega-render`.
- No Buffer, R2 or YouTube dependency: a channel's publishing problem never blocks its video production.

## Recovery procedure
| Failure (see the failed-* artifact `checkpoint.json`) | Action |
|---|---|
| `narrate`: KOKORO_NOT_READY / model hash mismatch | Do not retry. Check the release asset; if the publisher changed it, the owner reviews and updates the hash variables. |
| `narrate`: VOICE_DURATION outside 50–59 s after the automatic speed retry | Edit the script length (130–150 words) in a PR; new request. |
| `narrate`: VOICE_QA_FAILED | Listen to the failed MP4/record; fix the script text (abbreviations, symbols); new request. |
| `render` / encode error | One new request (transient runner issue). If it fails again, open an issue with the log; do not loop. |
| QA: FAIL_FINAL_AV / FAIL_AUDIO_QA | Inspect the evidence summary; fix the cause (script, visuals); new request with `force_rerender` only if a produced copy exists. |
| Many videos fail the same step in one run | Circuit open: stop committing requests, set `OMEGA_RENDER_ENABLED=false`, investigate. |
| Delivery (R2) failure | Handled in `omega-pilot` deliver; production is unaffected. |
