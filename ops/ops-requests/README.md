# Ops requests: release, reconcile, recover (no workflow_dispatch needed)

Commit ONE new file `O-YYYYMMDD-NNN-<anything>.json` here **on main**. Workflow: `.github/workflows/omega-ops-requests.yml`.
Nothing runs unless the owner set the repository variable `OMEGA_OPS_ENABLED=true`.

## release (after a human watched the video)
```json
{"request_id": "O-20261201-001", "action": "release", "requested_by": "ChatGPT for DAAS Management",
 "content_id": "FAC-20261120-001",
 "approval": {"approved_by": "<the human's name>", "approved_at": "2026-12-01T17:30:00Z",
              "media_sha256": "<sha256 of the MP4 the human watched (record.json 'sha256')>",
              "notes": "<what was watched and checked>"}}
```
The approval is refused if the hash is not the rendered video's hash, if `approved_by` names an AI (ChatGPT, Claude, bot,
agent, ...), if the time is in the future or before the render, or without notes.

**Owner-authenticated gate (required):** the release job runs in GitHub environment `omega-release`, which must have the owner as
required reviewer (Settings -> Environments). The run pauses (unbilled) until the reviewer clicks Approve in GitHub; the job
refuses to run if the environment has no required reviewer, and stores the reviewer login and comment with the release.
A name and a hash in a committed file are never enough on their own.

**Expired artifact:** add `"archive": {"path": "media/<content_id>/"}`. The run then takes `video.mp4` + `record.json` from
branch `omega-archive` and accepts them only if they hash to the approved SHA-256 (no re-render, no new approval). The run re-checks the artifact bytes against
the hash, approves, uploads to R2 with byte read-back (one bounded retry), and records approver, time, hash, R2 URL and run in
`production_ledger.json` (`released`). The same run's cycle then schedules it.

## release_batch (one human approval for many videos)
```json
{"request_id": "O-20261201-010", "action": "release_batch", "requested_by": "ChatGPT for DAAS Management",
 "approval": {"approved_by": "<human>", "approved_at": "2026-12-01T22:30:00Z", "notes": "<what was watched and checked>"},
 "items": [{"content_id": "LUX-20261120-001", "media_sha256": "<from state.json>"},
           {"content_id": "TEC-20261120-001", "media_sha256": "<from state.json>"}]}
```
Up to 24 items. Every item must match its rendered media hash, or the whole batch is refused. The run then waits on the
`gate` job: **one** "Approve and deploy" click in GitHub covers every release in that run.

## Preservation
- Every rendered video is kept for 90 days, GitHub's maximum. Renders keep their own artifact; older renders get an
  `archive-<content_id>` copy from the daily `omega-preserve.yml` run, byte-verified against the ledger hash.
- A release falls back to that copy automatically, and the copy must still match the approved hash.

## The cycle (every ops request push, and twice daily at fixed UTC 06:17 / 18:17)
Fixed UTC: 22:17/10:17 PST, 23:17/11:17 PDT. Accepted because the cycle only reconciles and books slots; the slot times
themselves are computed in America/Los_Angeles and follow daylight saving.
1. Reconcile Buffer: SENT posts with a YouTube link become CONFIRMED (link stored); failed or missing ones are quarantined.
2. Schedule released videos, oldest delivery first. Each goes into the earliest registry slot that is free in both our
   ledger and Buffer's live queue, and only if the channel is not at its posting limit.
   - If either read fails, the channel's capacity is UNKNOWN and nothing is scheduled on that channel. Other channels continue.
   - Ambiguous Buffer responses are quarantined, never retried.

## reconcile / recover
```json
{"request_id": "O-20261201-002", "action": "reconcile", "requested_by": "ChatGPT"}
{"request_id": "O-20261201-003", "action": "recover", "requested_by": "ChatGPT", "channel_key": "MONEY-SYSTEMS",
 "content_id": "001_llc_vs_s_corp.mp4", "released_by": "<human>", "reason": "<checked Buffer and YouTube: no post exists>"}
```
`recover` only releases a QUARANTINED publish item, and only with a named human.

## Guarantees
- One ops run at a time (`omega-ops`); one ledger writer at a time across workflows (`omega-ledger-writer`); every ledger
  write is a compare-and-swap push to `omega-ledger`.
- Every request id is used once. Handled, refused and failed requests are recorded in `production_ledger.ops_requests`;
  to retry, use a new id. Failed releases are not retried automatically.
- Shared view for ChatGPT, Claude and the owner: `state.json` on `omega-ledger`. It is derived from the ledgers, carries their
  hashes, and is repaired on the next ledger push if stale.

## If the reviewed video's artifact has expired
The release fails with `ARTIFACT_UNAVAILABLE`. Re-render with `force_rerender` and a reason; the new render has a new hash,
so it needs a new approval.
