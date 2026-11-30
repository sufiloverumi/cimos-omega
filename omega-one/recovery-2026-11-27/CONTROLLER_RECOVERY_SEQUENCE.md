# Execution-controller recovery (P2)

## Why scheduled ChatGPT execution stops at connector discovery: UNKNOWN
I have no ChatGPT run logs, automation transcript or connector configuration; nothing in the handovers describes the stall. These are hypotheses, each falsifiable by reading one failed run:
- H1: the hourly instruction begins with open-ended "discover connectors/tools", and in an unattended run that step waits for a tool-selection or approval that no one gives. Test: the failed run's last event is a discovery or approval prompt.
- H2: a connector token (GitHub, Buffer, Cloudflare) expired, so discovery returns nothing usable. Test: the same call fails when run manually.
- H3: discovery succeeds but the run budget or time limit is consumed before the first provider call. Test: elapsed time and step count in the log.
Evidence I can already cite (VERIFIED): 42 of 45 workflows are disabled, so the GitHub-side automation is mostly off and the controller has little to drive; Make is read-only by order.

## Minimal recovery sequence (no discovery; fixed provider calls)
Each step has a checkpoint written to the ledger (`ops/` or the collaboration ledger) and a stop condition. Stop and report on any failure; never retry a mutation.
| # | Provider call (exact) | Checkpoint | Acceptance |
|---|---|---|---|
| 0 | none: read last checkpoint | CP0 start | Previous run finished or its lease expired |
| 1 | GitHub REST `GET /repos/sufiloverumi/cimos-omega/actions/artifacts?per_page=100` | CP1 inventory | total_count equals artifact_inventory.json, else report drift |
| 2 | Human downloads 7 artifacts (or host allowlisted) and records sha256 | CP2 preserved | 7 hashes present before 2026-12-09 |
| 3 | Buffer GraphQL `GetOrganizations`, then `GetChannels(organizationId)` (queries already in `three_channel_buffer_launch.py`) | CP3 identity | DAAS-Business and The Money Systems channel IDs found by exact match; read-only |
| 4 | Buffer `GetPost(id)` for each known post ID (query exists in repo); list-posts query is UNKNOWN and needs Buffer API docs | CP4 buffer state | Each of the 7 files has post ID, status, media URL, or is marked MISSING |
| 5 | R2 `HEAD`/GET on each candidate URL (human curl or authorized runner) | CP5 reachability | 200/206, video/mp4, size>0, then sha256 recorded |
| 6 | Run `recovery_manifest.build_manifest` offline on CP4+CP5 data | CP6 manifest | READY only with probe evidence; duplicates held; LLC duplicate held |
| 7 | Human decision on READY items; publishing via the single existing route only | CP7 approval | Explicit yes per batch; no Make 6980794 |
| 8 | Publish via the approved route (out of scope here) then `GetPost` read-back | CP8 verified | Provider ID and public status confirmed, not just API success |
Order of value: steps 1-6 recover the existing media; none builds infrastructure. Replace the hourly "discover" instruction with this fixed list and a one-line failure report.
