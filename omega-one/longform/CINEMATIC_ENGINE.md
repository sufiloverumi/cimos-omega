# OMEGA Cinematic: long-form engine and pilot programme (2026-12-08)

**Owner decision (coordination 20261208-2330 and owner directive 2026-12-08):**
- Pilots L1 (Money Systems), L2 (Finance) and L3 (Business) are approved, one per week.
- Higgsfield is rejected; the build uses original SVG-style vector art, Python, FFmpeg and Kokoro.
- Joint editorial review (ChatGPT + Claude) is required before any upload.
- Shorts must stay at 12/day, 48 publish-ready and 24 scripts.
- $10 shared ceiling, $0 incremental metered.

## Engine (src/cimos_control/cinema/)
| Module | What it does |
|---|---|
| character.py | Original stick-figure characters with a locked style per channel: Ledge (Money Systems, green visor), Penn (Finance, glasses), Tally (Business, tie). 12-pose library, eased pose-to-pose animation, idle breathing and blinking, talking mouth and gesture sway |
| props.py | 11 animated explainer props: title, number (count-up), equation (term reveal), bars (grow), waterfall, DSCR gauge (needle sweep), building, checklist, compare, warning, flow |
| storyboard.py | Single source of truth: scene texts are the narration. Gates: 60–130 scenes, 1,100–1,550 words, 7.5–9.6 min, chapters, 2+ sources, tier-C disclaimer, no promise language, title ≤ 70, thumbnail claim ≤ 4 words |
| render.py | 1920x1080, 30 fps, H.264. Python frames piped to one FFmpeg process; static layers cached per scene; fade/wipe transitions; burned captions; progress bar |
| production.py | Per-scene Kokoro narration (exact timing, resumable after a crash); in-repo music bed; thumbnail 1280x720; long-form QA gate; CLI |
| .github/workflows/omega-longform.yml | Produce-only review build: no secrets, no publishing. Shorts-protection guard (pauses unless Shorts ≥ 40 publish-ready and ≥ 12 scripts); one bounded retry that resumes; artifact kept 30 days |

**QA gate:**
- Video: 1920x1080, h264, 30 fps.
- Visual: no black > 0.5 s; no freeze > 2 s at −60 dB (same standard as Shorts).
- Duration: 7:30–9:58.
- Audio: loudness −16.5 to −13.5 LUFS; true peak ≤ −1 dBTP; no silence > 1.5 s (narrated render).

## Test results (2026-12-08, this session; 2-vCPU sandbox)
- Unit tests: 9 passed (tests/test_cinema.py), including crash-and-resume of narration and a 2-scene render that passes the video gate.
- **Full L1 feasibility render** (95 scenes, estimated timing, music only, no narration; Kokoro is not installable in the sandbox):

| Measure | Result |
|---|---|
| Duration | 8:58 (16,126 frames) |
| Render | 148.8 s (108 fps) |
| End to end | 230.9 s wall, 370 CPU-s |
| Peak memory | 2.26 GB |
| File size | 32.4 MB |
| QA video gates | PASS: 1920x1080, h264, 30 fps, 0 black, 0 frozen |
| Music loudness | −15.8 LUFS, TP −5.9 |

- **Defects found and fixed during testing:**
  1. Frozen-frame failures during scene holds; fixed with talking motion and gesture sway, then 0 freezes.
  2. Limbs mirrored, so "point" aimed away from the prop; facing logic fixed, verified on the character sheet.
  3. Shrug, worried and calculate poses were unreadable; redrawn.
  4. Compare-card numbers were too small; enlarged.
  5. Flow labels shrank and collided with arrows; now wrapped.
  6. The thumbnail number overflowed the frame; layout redone.
  7. The title implied a real event; changed to a method-first title.

## Cost: estimated vs actual
| Item | Estimate (review 2026-12-08) | Actual so far |
|---|---|---|
| Actions minutes per video | 20–35 | **8.6 min job** (setup 12 s with caches; produce 487 s = 95 Kokoro scenes + render 172 s at 99.5 fps + master + QA). Run 1 (48189441608) used 14.4 min because a QA FAIL triggered a needless re-render (fixed) |
| Storage per video | 150–300 MB | **30.3 MB** final MP4 (28.8 MB artifact zip) |
| Metered spend | $0 | $0 (no metered API; public-repo Actions; no new services) |

## Roadmap
| Milestone | Date | Done when |
|---|---|---|
| M1 Engine + L1 storyboard + feasibility render | Dec 8 | DONE (this PR) |
| M2 L1 narrated render in Actions (omega-longform.yml) | Dec 8 | DONE: run 48193200673, QA PASS on all gates (2nd run, after the true-peak fix) |
| M3 Joint editorial review of L1 (ChatGPT + Claude) | Dec 9–10 | Both reviewers tick STORYBOARD.md's checklist; fixes merged |
| M4 L1 upload (owner-approved route, see LONGFORM_PUBLISHING.md) | earliest Sat Dec 12, 08:00 PT | YouTube ID recorded; channel, privacy, schedule, chapters and description verified by read-back |
| M5 L2 Finance (Penn) storyboard + render | Dec 15 | Same gates |
| M6 L3 Business (Tally) storyboard + render | Dec 22 | Same gates |
| M7 Verdict | about Jan 5 | 7-day gates per pilot, both required: average percentage viewed ≥ 30% AND average view duration ≥ 2:30. Stretch target: AVD ≥ 6:00. (Corrected 2026-12-08 by Central Command review; the earlier third gate, 1 watch hour per 10 views, implied a 6:00 AVD and contradicted the 2:30 gate, so it is now the stretch target) |

## First narrated runs
| Run | Result | Cause / fix |
|---|---|---|
| 48189441608 | QA FAIL: TRUE_PEAK −0.69 dBTP (all other gates passed: 9:22, −14.72 LUFS, 0 black, frozen or silence) | Mix peaks were not limited. Fix: two-pass linear loudnorm master to −15 LUFS and −1.5 dBTP (PR #164, with test). Also, the QA FAIL had triggered a retry that re-rendered identical output; retries now happen on crashes only |
| 48193200673 | **PASS**: 9:22, −15.01 LUFS, TP −1.33, 0 black, frozen or silence; music bed 23 LU under the voice | Shorts guard saw 47/48 publish-ready and 24/24 scripts, so the run went ahead |

## Total compute (all attempts, not only the successful render)
| Item | Runs | Wall time | Billable-equivalent (per-job minutes rounded up) |
|---|---|---|---|
| L1 narrated renders | 48189441608 (FAIL, 868 s), 48193200673 (PASS, 515 s) | 1,383 s = 23.1 min | 15 + 9 = 24 min |
| CI verification of the long-form commits | 40b967a (284 s), 16a2561 (451 s), d6816d5 (265 s), 75bfdea (349 s) | 1,349 s = 22.5 min | 5 + 8 + 5 + 6 = 24 min |
| Review package (persist to R2 + transcript + frames) | 48226555997 (aids FAIL: missing dependency, 103 s), 48226874036 (aids FAIL: PyAV API, 98 s), 48227180405 (PASS, 123 s) | 324 s = 5.4 min | 3 + 3 + 3 = 9 min |
| **Total to date (2026-12-08 20:30 PT)** | 12 runs, 4 of them failed | **51.0 min** | **57 min** |
| Spend | | | **$0**: standard runners on a public repository are free; R2 holds 30.4 MB (free tier); no metered API |
Measured from the GitHub Actions API (run and job timestamps) on 2026-12-08. Sandbox feasibility renders ran outside the owner's
accounts and are not counted. Failed attempts are counted. From now on, each new run is added to this table by the session that triggers it.

## Blockers and decisions
- **Upload route:** Buffer cannot carry long-form (its help centre: YouTube Shorts only, no long-form, no custom thumbnails).
  Prepared route and its five simulations: `omega-one/longform/LONGFORM_PUBLISHING.md`. Needs owner approval (YouTube write
  through an audited uploader) and a Zapier YouTube connection for The Money Systems (none exists today).
- **Chapters:** the timestamps are only final after the narrated render (exact durations). The description is regenerated from them.
- **Kokoro sandbox limit:** narration only runs in Actions; local renders are feasibility-only by design.
