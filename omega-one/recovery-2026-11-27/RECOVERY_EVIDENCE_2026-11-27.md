# OMEGA ONE recovery evidence, 2026-11-27 (offline, read-only)
Labels: VERIFIED / HISTORICAL / PROPOSED / BLOCKED / UNKNOWN.

## P0 Renderer patch (VERIFIED offline)
- Patches: `patches/0001` (claim fix) and `patches/0002` (six-channel planner). Apply in order on main 60a6daf with `git am`.
- sha256 0001 `20f49e25...d3d3fb`; 0002 `8ae7fd4f...9b650`. Local branch `local/recovery-claim-fix` @ 461ee54 (not pushed).
- Tests: baseline 365 pass; with both patches 401 pass (13 claim + 23 planner). Command: `python3 -m pytest -q -p no:cacheprovider`.
- Files touched: `.github/workflows/hosted-renderer.yml` (claim step now `python -m cimos_control.render_claim`), `src/cimos_control/render_claim.py`, `src/cimos_control/recovery_manifest.py`, 2 test files. Rollback: `git revert` the two commits or do not apply.
- Empty-queue contract (UNKNOWN): the claim endpoint is external (`CIMOS_RENDER_CLAIM_URL` secret, Make-hosted); no server code or contract test in the repo. Zero evidence that 404 means empty, so 404 FAILS in the patch. Accepted empty signals: HTTP 204, `{}` or `{"job":null}`.
- Retry/timeouts: 3 attempts, 60 s per request, sleeps 5 s and 10 s: worst case about 195 s inside a 15-minute job. Retried: 429/5xx/network/non-JSON/invalid JSON. Fail at once: 401/403/404/other 4xx, non-object JSON, job missing content_id or claim_token.
- Claim-token validation: patch requires non-empty content_id and claim_token; `RenderJob.from_dict` also requires claim_token (render_contract.py:164). Server-side atomic claim: UNKNOWN. Duplicate render guard that exists: workflow `concurrency: cimos-hosted-renderer`, cancel-in-progress false.
- Material context: `hosted-renderer.yml` is `disabled_manually` (VERIFIED via Actions REST). The repo's newer path `hosted-producer-renderer-v1.yml` uses the repo ledger and a test asserts it has no Make claim dependency (tests/test_direct_demand_queue.py:60); it is also disabled. The patch is therefore a safety fix for a legacy path; it does not enable anything.

## P1 Seven assets (BLOCKED / UNKNOWN)
- None of the seven filenames appears on main or in any of 113 remote branches. VERIFIED by git grep.
- Surviving Actions artifacts (VERIFIED, 7 total, none `cimos-durable-outbox-*`; cause: outbox upload uses retention-days 7): project2-vnext x4 (2.5-6.9 KB, expire 2026-12-13), daas-facts idempotency/recovery (1.3-2.6 KB, expire 2026-12-09), daas-facts-private-certification-v2 (1.86 MB, expires 2026-12-09). Downloads blocked by the sandbox proxy; contents UNKNOWN. None match the seven names by artifact name.
- Consequence: `recover-buffer-youtube-r2-manifests.yml` would fail with RECOVERY_MISSING_CERTIFIED_R2_MANIFESTS because no durable-outbox artifacts remain. It is also limited to three channels.
- R2 reachability from this sandbox: BLOCKED (host not on allowlist). Chrome extension not connected.
- Manifest: `seven_assets_recovery_manifest.json` (no URL, hash or channel invented) with ordered retrieval strategy.
- CORRECTION (Directive 003): 3 artifacts expire 2026-12-09 and 4 expire 2026-12-13 (not six on 12-09). See ARTIFACT_PRESERVATION_AND_RECONCILIATION.md.

## P2 Six-channel planner (VERIFIED offline)
`recovery_manifest.py`: keys DAAS-LUXURY, DAAS-TECH, DAAS-FINANCE, DAAS-BUSINESS, MONEY-SYSTEMS, DAAS-FACTS (match config/channels and channel_dna). Statuses: READY, MISSING_IDENTITY, UNKNOWN_CHANNEL (never remapped), ALREADY_PUBLISHED, DUPLICATE_CONTENT_ID, DUPLICATE_MEDIA_HASH, ARTIFACT_EXPIRED, MEDIA_INACCESSIBLE, MEDIA_NOT_VERIFIED (no probe means HOLD), OVER_CHANNEL_CAP (24). Only a READY item reserves an identity. Pure function; `publishes` is always false. Not yet wired into any workflow.

## P3 S13 command pack (VERIFIED run, commit 5cbd8e6131b20a2b40e56d4c8ae42a1e2b8e8e0d)
```
git worktree add --detach /tmp/s13 5cbd8e6131b20a2b40e56d4c8ae42a1e2b8e8e0d
cd /tmp/s13/omega-one/collaboration-v2
python3 -I -m pytest -q -p no:cacheprovider test_validate_ledger.py   # expect: 82 passed
python3 -I validate_ledger.py TASK_LEDGER.json; echo $?               # expect: VALID, exit 0
```
Observed: `82 passed in 0.23s`; `VALID`; exit 0. File sha256 prefixes: LEDGER_SCHEMA b93c3a952f93f6de, TASK_LEDGER 0483999502e0aa1d, test_validate_ledger e20143f1ebe5b952, validate_ledger 565829ba5762ec3f. Negative check: edit one gate to PASS with a non-HUMAN signer, expect INVALID.

## S10 Actions audit evidence
- VERIFIED (REST): 45 workflows registered; 3 active, 42 `disabled_manually`. Active: `daas-cloud-pilot.yml` (workflow_dispatch only, contents: read, on main), `daas-delivery-preflight.yml`, `daas-mp4-canary.yml` (both exist on branch daas-production-prep-20261118, not on main; triggers not yet read).
- Revises my earlier "about 151 scheduled runs/day if all enabled": with 42 disabled the scheduled load is bounded by those 3, so the estimate is superseded.
- Outstanding: run history and minutes used (API blocked); triggers of the two branch workflows; plan tier; whether the 3 active ones are scheduled. Human check: `gh run list --limit 20` and Settings > Billing.

## Engineering task ledger
| # | Priority | Task | Acceptance criteria | Status |
|---|---|---|---|---|
| 1 | P0 | Confirm claim-endpoint empty-queue response | Owner supplies documented status/body; test added for it; 404 stays failing unless documented | OPEN, needs owner |
| 2 | P0 | Review and merge patches 0001/0002 via PR | 401 tests pass in CI; human reviewer; no workflow enabled | OPEN, needs approval |
| 3 | P1 | Locate seven assets | Each has URL or local file, 200/206, video/mp4, size>0, sha256, no hash duplicate | BLOCKED (access) |
| 4 | P1 | Preserve expiring artifacts (2026-12-09) | Six artifacts downloaded and hashed before expiry | OPEN, human |
| 5 | P1 | Wire planner into a manual-dispatch workflow | Read-only run emits manifest, publishes false, zero publish steps | PROPOSED |
| 6 | P2 | Fix recovery workflow for 6 channels | Uses planner; no push to main; fails clearly with no artifacts | PROPOSED |
| 7 | P2 | Read triggers of the two branch workflows | Trigger table, schedule and cost estimate recorded | OPEN |
| 8 | P3 | Render time: skip FFmpeg install when present (already done); pip cache | Measured minutes before/after on a manual run | PROPOSED, needs run approval |
| 9 | P3 | Drop unused deps | Import scan shows numpy/Pillow usage; no removal without test pass | PROPOSED |
| 10 | Gate | S10/S2/S3 | Human approval per ACTIVATION_GATES | HOLD |
