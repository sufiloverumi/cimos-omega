# Final engineering execution report, 2026-11-27
Branch `agent/claude/recovery-patches-20261127`. Baseline main: 365 tests. Now: 446 pass (`python3 -m pytest -q -p no:cacheprovider`, about 20 s). Nothing enabled, published or spent; Make 6980794 untouched.

| # | Task | Implemented (module) | Tests | Before / after (measured, 2-core sandbox) | Blocker | Next action |
|---|---|---|---|---|---|---|
| 1 | Independent recovery tasks | patches 0001-0003, planner, inventory, preserve script | 365 -> 446 | n/a | none | see below |
| 2 | Alternative media retrieval | `media_fetch.py`: local inbox first, URL only if allowed, per-host circuit breaker (one DNS failure skips that host for the whole run and across assets), verifies every file, rejects HTML-as-mp4 and duplicate hashes, atomic write | 8 unit + dry run | Before: manual curl against a host that does not resolve, retried. After: 1 attempt per dead host, skip the rest. | The 7 files are not in any place I can reach | Put the MP4s in an `inbox/` folder (Buffer or Cloudflare dashboard download) |
| 3 | Minimal fallback renderer | `fallback_render.py`: existing `generate_scene_image` + approved voice WAV, mobile-safe captions, moving zoom/pan, loudnorm, H.264/AAC 1080x1920 30 fps SAR 1:1. Never synthesizes voice (Kokoro-only policy). Output is HOLD for editorial review. | 5 | 52 s video renders in 19.6 s (veryfast) | Needs an approved narration file; Kokoro not in sandbox. Test used a tone, so editorial quality is UNKNOWN | Produce Kokoro narration on an authorized runner, then render |
| 4 | Automated AV checks | `av_checks.py`: technical conformity + existing `final_av` gate (fps, LUFS -24..-8, clipping, black frames, freeze, 50-60 s, 1080x1920) -> verdict `ELIGIBLE_FOR_EDITORIAL_REVIEW` / FAIL; never auto-approves | 12 incl. black, frozen, loud, silent, no-audio, HTML | QA time 10.5 s -> 4.5 s decode for the three scans (53% faster) with identical verdicts on 4 test clips | Caption-sync and narration naturalness need a human | Editorial review of each file |
| 5 | Controller with durable checkpoints | `recovery_controller.py` + `recovery_run.py`: atomic JSON checkpoint, revision compare-and-swap, lease, skip-done resume, BLOCKED (human) vs FAILED vs QUARANTINED; mutating steps are never auto-retried; named human releases quarantine | 10 | Real run: inventory DONE (7/7 live), then paused at human step with checkpoint rev 6; after input, resumed without redoing step 1 (rev 12) | Needs your SHA256SUMS and the MP4 inbox | Run `preserve_artifacts.sh`; fill inbox |
| 6 | Duplicate prevention + publish recovery | `publish_ledger.py`: intent recorded before any provider call; blocks same content ID and same media hash on any channel; recovery asks the provider read-only, confirms or QUARANTINES, never resubmits; only a named human releases | 7 + 1 dry run (7 unique files, LLC duplicate blocked on hash, ledger = 7 items) | n/a | Provider lookup function for Buffer not wired (list-posts query UNKNOWN) | Wire `GetPost` by ID once the 8 post IDs arrive |
| 7 | Speed and resources | Fast AV scan (above). Measured: encoder preset barely changes time (medium 20.1 s vs veryfast 19.6 s) but veryfast files are 29% smaller (10.9 MB -> 7.7 MB); time is dominated by the zoom filter, not the encoder. Deps: numpy (final_av) and Pillow (local_media) are both used, nothing to remove. | equivalence test | see left | pip-cache effect not measured (needs a run) | none |
| 8 | Blocked tasks isolated | list below | | | | |

## Defects found by my own measurement and fixed before this report
First fallback render FAILED the existing gate: motion (zoom too slow, freeze detector tripped) and loudness -26.4 LUFS. Fixed with a linear zoom/pan and loudnorm; second render: 52.0 s, -16.0 LUFS, motion PASS, `ELIGIBLE_FOR_EDITORIAL_REVIEW`.

## Capacity estimate (ESTIMATE, not measured end to end)
Render 20 s + QA 5 s per 52 s video on 2 cores; with job setup about 1 minute each, 12 videos/day is roughly 15-18 runner-minutes/day, about 450-540 min/month, which is 22-27% of the 2,000 free minutes IF the plan is Free (UNKNOWN). Kokoro narration time is not measured and is likely the larger cost. The 12 videos/day target is NOT demonstrated: today there are 0 retrieved assets, 0 approved, 0 scheduled.

## Blocked, isolated
- Seven assets: need files (inbox) - human. Post-ID reconciliation: IDs not received - human.
- R2 reachability: hostname does not resolve from both AI sandboxes; use the Cloudflare dashboard. Do not retest.
- Claim endpoint empty-queue contract: 404 stays fail-closed.
- Artifacts: preserve before 2026-12-09 - human (script ready).
- Publishing: no route enabled; Make 6980794 read-only; needs explicit approval after QA.

## Rollback
Delete the branch, or revert the merge commit. No workflow was enabled; no data was written outside this folder and tests.
