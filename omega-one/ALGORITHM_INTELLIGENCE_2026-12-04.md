# Algorithm Intelligence & Monetization Optimization: audit and implementation (2026-12-04)

Owner directive received 2026-12-04 11:07 PT ("implement, execute with immediate effect"). It enhances the existing
system; no new production line, workflow, paid service or credential. Labels: VERIFIED (evidence in the repo or the
ledger), IMPLEMENTED (code merged with tests), PREPARED (built, waiting on a stated condition), BLOCKED (owner action),
UNKNOWN (not measured).

## Audit against the directive

| § | Requirement | Before this change | Now |
|---|---|---|---|
| 1 | Trend, competitor, search-intent research before each batch | Weekly research loop (`omega-one/research/`), topic backlog, opportunity scores (uncalibrated priors) | Unchanged: already in place. Calibration waits for analytics (T11) |
| 2 | Titles, descriptions, hashtags; multiple scored title candidates; no clickbait or stuffing | `growth.lint_batch`: bare labels, generic hooks, 60-char limit, sameness | **IMPLEMENTED** `packaging_score`: 0-100 title score (length, keyword-first, payoff, spoken number, curiosity, one supported power word, clean). Blocking: a title number the narration never says, an unsupported power word ("Secret", "Hidden", "Warning"...), clickbait phrases, engagement bait. Advice: first description line carries the keyword, keyword stuffing, 2-4 relevant hashtags. Optional `title_candidates` per job; the lint fails when the chosen title is not the best accurate one |
| 3 | Premium, mood-matched music on all six channels; ducking, fades; licensed only; music vs no-music test | **Missing.** The production renderer (`produce_one` → `fallback_render`) mixed narration only | **IMPLEMENTED and ACTIVE** (experiment E6, below) |
| 4 | Retention: 1-3 s hook, no filler, pattern interrupts, readable captions; drop-off analysis | Hook rules (fact/stake/number first, ≤20 words), scene motion, safe-zone captions, E1/E2 hook experiments | **IMPLEMENTED (collector), BLOCKED (data)**: the analytics collector now also reads a retention curve (`audienceWatchRatio` by elapsed ratio) for each channel's 6 most-viewed videos; the dashboard reports % still watching at 5/25/50/90 % and the steepest drop. Values stay UNKNOWN until the owner's one-time read-only authorization |
| 5 | Natural CTAs, no bait | Generic "Follow X for more" flagged; viewer question required in each description | Engagement bait (sub4sub, "like and subscribe", giveaways) is now a **blocking** lint flag |
| 6 | Per-channel monetization dashboard, rolling YPP tracker with gaps, never feed views as qualified views, never missing = 0 | `MONETIZATION_READINESS.md` (hand-filled, mostly UNKNOWN) | **IMPLEMENTED** `channel_dashboard` → `omega-one/CHANNEL_DASHBOARD.md` + `channel_dashboard.json`: verified uploads, subscribers, net subscribers, 90-day views, engaged views, watch time, average view duration, % viewed, likes/comments/shares, subscriber conversion, Expanded/Full YPP % (binding constraint) and gaps. Public-feed views are shown separately and never used for a gap. Viewed-vs-swiped, impressions CTR and returning viewers are Studio-only (UNKNOWN) |
| 7 | Research → … → Learning → Optimization loop; systematic hypothesis tests, no conclusions from thin data | `growth.learn` (MIN_N 5, 1.5× median, +3 views), `plan_batch` winner quota 2 of 4, paired sign test | E6 music arm added to the same loop, using the arm **actually rendered** (production ledger), not the planned one |
| 8 | Monetization-first priorities | GROWTH MODE ordering | Unchanged |
| 9 | Constraints: 6 channels × 2/day, FIFO/reserve, gates, $10, no new services, no artificial engagement, ChatGPT read-only oversight | All in force | All preserved: music is generated in the existing render job (+~2 s CPU per video, $0); no new workflow, secret or provider |
| 10 | Audit, implement low-risk, regression tests, ledger evidence, December 10 review | | This file; tests in `tests/test_algorithm_intelligence.py`; results go into the Dec 10 review |

YPP thresholds re-checked on YouTube Help 72851 and 13429240 (2026-12-04): unchanged. Expanded: 500 subscribers, 3 public
uploads in 90 days, and 3M qualified Shorts views in 90 days or 3,000 long-form watch hours in 12 months. Full: 1,000
subscribers and 10M qualified Shorts views in 90 days or 4,000 long-form watch hours in 12 months.

## E6: original music bed vs narration only

- **Music source:** `cimos_control.music_bed` synthesizes every bed in-repo from sine oscillators, envelopes and a low-pass
  filter. No samples, loops or third-party audio, so nothing needs a licence and Content ID has nothing to match. Each
  render records the generator version, parameters and bed SHA-256 (licensing evidence) in `record.json` and the
  production ledger (`produced.<id>.music`).
- **Moods:** Luxury elegant-cinematic (66 bpm, extended chords, bell arpeggio); Tech futuristic-ambient (96 bpm, plucked
  arpeggio); Finance calm-confident (78 bpm, soft pulse); Business motivational-focused (104 bpm, eighth pulse); Money
  Systems reassuring (82 bpm); Facts mysterious-curious (74 bpm, minor colour, bell). The content id varies the
  progression rotation, key and arpeggio order, so no two videos share a bed (sameness policy).
- **Mix:** bed at −14 dB, side-chain ducked by the narration (ratio 10, 15 ms attack, 450 ms release), 1.5 s fade-in and
  2 s fade-out, then the existing loudness normalization (−16 LUFS, −1.5 dBTP). **Fail-closed:** if the ducked bed is
  less than 15 LU under the voice, the music is dropped and the narration-only track is used. Any music error falls back
  to narration only; it never fails a video.
- **Measured (local end-to-end, FAC-20261204-001 layout with a synthetic narration track):** music bed 22.0 LU under the
  voice; final −16.0 LUFS, clipping 0, narration audio QA PASS (SNR 29.4 dB, speech ratio 0.76), final AV QA eligible;
  render 30.6 s wall, music step about 2 s. A real Kokoro listening check happens on the first live renders.
- **Assignment:** 50 % of new renders by a stable hash of the content id (`omega-one/policy/music_policy.json`); a job can pin
  its arm with `"audio": {"music": true|false}`. Batch 31: BIZ-001, FAC-001, FAC-002 and TEC-001 render with music.
  Videos rendered before E6 are in neither arm.
- **Read:** 72 h public views per arm now (growth report with `--production`); average percentage viewed per arm once
  YouTube Analytics is authorized. Winner rule as for E1-E5. **Stop switch:** set `"enabled": false`.

## Owner actions (unchanged, now higher value)

1. **YouTube Analytics read-only authorization** (`omega-one/YOUTUBE_ANALYTICS_SETUP.md`, about 20 minutes). It unlocks
   subscribers, engaged views, YPP gaps, retention per arm and drop-off curves in the dashboard. Without it, §4 drop-off
   analysis and §6 eligibility percentages stay UNKNOWN.
2. E4 short-format activation (`OMEGA_AUTO_EDITORIAL` = `v3:f475f7378310`), if you want the length test running.

## Operator loop additions (scheduled operations run)

- After the analytics request: `python -m cimos_control.channel_dashboard --publish publish_ledger.json --analytics analytics.json --youtube youtube_analytics.json --out-md omega-one/CHANNEL_DASHBOARD.md --out-json omega-one/channel_dashboard.json`
- `growth report ... --production production_ledger.json` (adds the E6 arm).
- New batches: write 3-5 `title_candidates` per job; `growth lint` must pass (packaging blocking flags included).
