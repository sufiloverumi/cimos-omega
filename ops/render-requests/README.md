# Render requests (produce only)

Commit ONE **new** file `R-YYYYMMDD-NNN-<anything>.json` here **on main** to render up to `max_jobs` (1–6) videos, one at a time.
Workflow: `.github/workflows/omega-render-requests.yml`. Output: artifact `produced-<content_id>-<run_id>` (MP4 + record, 7 days).
Nothing is delivered, scheduled or published from here; the manual `omega-pilot` workflow with a named approver does that.

## Owner controls (repository variables — only repo admins can set them)
| Variable | Meaning | Unset |
|---|---|---|
| `OMEGA_RENDER_ENABLED` | `true` = renders allowed (kill switch) | nothing renders |
| `OMEGA_RENDER_MONTHLY_CAP` | max videos rendered per calendar month (UTC), counted from this workflow's run history (failed runs count too) | nothing renders |
| `KOKORO_ONNX_SHA256`, `KOKORO_VOICES_SHA256` | override the pinned model hashes | pinned defaults apply |
Each video is hard-capped at 12 minutes; real canary runs took about 2 minutes.

## Request
```json
{"request_id": "R-20261130-001", "phase": "produce", "requested_by": "ChatGPT for <owner>", "max_jobs": 1,
 "jobs": ["omega-one/batch-18-2026-11-30/jobs/FAC-20261120-001.json"]}
```
`jobs` may be `"AUTO"`: the next eligible videos from the batch-18 queue, FIFO inside each channel and balanced across
channels (fewest produced first). Ready-made requests for batch 18: `omega-one/batch-18-2026-11-30/requests/`
(kept there so merging cannot trigger them; copy one at a time into this folder on main).

## Hourly automation (ChatGPT)
Each hour, if the previous run finished and the owner variables allow it, commit a NEW file
`R-<UTC yyyymmdd>-<UTC HH>0-auto.json` with `"jobs": "AUTO"` and `"max_jobs": 1..6`. If the hour's file already exists,
use the next digit (`...-<HH>1-auto.json`). Edits to existing files never trigger anything.

## Guarantees
- Only newly added files under this folder on `main` trigger work; malformed requests are refused with reasons in the
  run summary (the `refusals` job fails visibly), and valid requests in the same push still render.
- A content_id with a successful `produce <CONTENT_ID>` job in run history (kept after artifacts expire) or a live
  `produced-*` artifact is never rendered again, unless `"force_rerender": true` with a `"rerender_reason"`.
- A video is "produced" only if the QA verification step passes: status HOLD_EDITORIAL_REVIEW, verdict
  ELIGIBLE_FOR_EDITORIAL_REVIEW, final AV PASS, audio QA PASS/WARN. Anything else uploads `failed-*` and stays eligible.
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
