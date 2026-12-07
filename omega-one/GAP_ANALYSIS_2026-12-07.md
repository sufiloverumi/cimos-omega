# OMEGA ONE gap analysis and roadmap (2026-12-07)

Owner directive "Master Enhancement & Monetization" (2026-12-07). Every status below comes from repository code, a
merged PR, a workflow run or a ledger record. Statuses:
- **OPERATIONAL**: running automatically in production, with evidence.
- **PARTIAL**: part of it runs.
- **TESTING**: an experiment is collecting data.
- **MISSING**: not built.
- **BLOCKED**: waits on an owner action.

## A. Capability audit

| # | Capability | Status | Evidence | Gap |
|---|---|---|---|---|
| 1 | Niche-specific music with commercial rights | **TESTING** (E6) | `music_bed.py`, PR #132. 37 renders since Dec 4: 17 with music, 20 narration only (production ledger). Beds are synthesized in the repo: no third-party audio, no Creator Pool share loss (YouTube Help 12504220) | Arm results land Dec 10. Not universal until it wins |
| 2 | Original scripts, strong hooks, storytelling | **OPERATIONAL** | Batches 32-34 (36 scripts) written by the operations run. `growth.lint_batch` blocks generic, greeting or label hooks | Hook effect is measured on views only; retention per hook type comes with analytics (now live) |
| 3 | SEO package (title, description, keywords, hashtags, cover frame) | **PARTIAL** | `packaging_score`: title candidates, 40-char keyword, 125-char description, 2-4 hashtags, keyword-stuffing check. All 36 new jobs carry `title_candidates` | **Cover frame: no explicit control.** Scene 1 echoes the hook, but no frame is chosen or verified as the thumbnail |
| 4 | Audience psychology, curiosity gaps, retention | **PARTIAL** | Fact, stake or number in the first sentence; payoff titles; drop-off curves collected (`analytics_collect`) | YouTube returns curves only above its audience threshold (1 video so far). Not yet fed back into scripts automatically |
| 5 | Dynamic visuals, pattern interrupts | **PARTIAL** | 7 scenes per video (about 8 s each), continuous motion, diagram build-ups (`av_render_v2`) | No visual change every 2-3 s. Proposed experiment E8 |
| 6 | Natural narration, pacing, emphasis | **PARTIAL** | Kokoro TTS. Automatic speed fit 0.80-1.10 to the duration gate. Voice QA (`audio_qa`) | One voice per channel, no emphasis or pause control. Luxury and Tech hold only 16-18 % average viewed |
| 7 | Word-level synchronized captions | **MISSING** | Captions are scene-level phrases timed to detected pauses (`scene_timing.scene_durations`) | Kokoro can return word timestamps. Roadmap R2 |
| 8 | Replay loops and contextual CTAs | **TESTING** (E7) + **OPERATIONAL** (CTAs) | Batches 32-34: 18 loop endings, 15 questions, 3 payoffs. `classify_cta` follows YouTube's fake-engagement policy (PR #133) | E7 verdict needs n ≥ 5 per arm with 72 h data |
| 9 | Controlled duration experiments | **BLOCKED** | E4 pilots prepared (`omega-one/experiments/E4_SHORT_FORMAT.md`) | Needs the owner to set `OMEGA_AUTO_EDITORIAL` = `v3:f475f7378310` |
| 10 | Competitor intelligence, trend discovery | **OPERATIONAL** (weekly) | `omega-one/research/LATEST.md` (2026-12-03). The operations run refreshes it weekly (next due Dec 10) | Weekly cadence; uses public signals only |
| 11 | Monetization-focused opportunity scoring | **PARTIAL** | `content_intel.opportunity_score` (weights are priors) | Not calibrated. Recalibration is proposed at 10 videos per channel with 72 h data |
| 12 | Automated analytics and learning | **OPERATIONAL** | 6/6 channels authenticated (PR #135/#136). Daily collection. `growth report` + `channel_dashboard` regenerated Dec 6. Winner quota in `plan_batch` | The daily 06:47 PT schedule is sometimes delayed by GitHub; the operations run files a fallback request |
| 13 | Copyright, originality, accuracy, advertiser-suitability screening | **OPERATIONAL** (was PARTIAL) | Originality: duplicate audit + sameness lint. Accuracy: every source fetched, Tier-C .gov sources. Rights: in-repo visuals and music. **Advertiser suitability added today** (`advertiser_suitability.py`, PR #145): all 114 jobs pass | Lexical screen: it finds candidates and does not judge context |
| 14 | Inventory replenishment, self-healing | **OPERATIONAL from PR #145** (was PARTIAL) | Root cause below. Self-healing evidence: 3 render defects fixed by the operations run without the owner (#139, #141, #143) | Verify that the inventory reaches 48 |

## Root cause: "reserve 0/24"

- **The reserve counted the wrong thing.** It counted rendered-but-unscheduled videos, but every ops cycle schedules each released video into the next free slot. That count is therefore always about 0, even with 2.5 days of rendered stock scheduled.
- **Rendering had no target above publishing pace.**
  - Cron replenishment runs at most 6 per run and 2 runs a day, which is 12 a day: exactly the consumption rate.
  - The operator added renders only when coverage fell under 48 h.
  - Missed runs were never made up: no schedule events on Dec 3, and one failed run each on Dec 4, Dec 5 and Dec 6.
- **Fix (PR #145):**
  - Inventory now means rendered and not yet published (scheduled ahead counts). AUTO fills toward 8 per channel, 48 in total.
  - `render_request plan` gives a read-only decision.
  - The 3-hourly heartbeat files up to 2 AUTO requests whenever inventory is under 48 (up to 8 heartbeats a day, each capped by the resolver).
  - The operator writes scripts until 24 remain unrendered.
  - REPORT.md shows publish-ready vs target and raises LOW INVENTORY under 24.

## B-F. Roadmap (improvements beyond the audit)

| ID | Deficiency | Solution | Benefit | Complexity | Cost | Risk / compliance | Priority | Verification |
|---|---|---|---|---|---|---|---|---|
| R1 | Inventory not refilled (#14) | PR #145 + heartbeat plan step | Steady 12/day with a 48-video buffer | Low | $0 (public-repo Actions) | None: resolver caps and minute budget unchanged | **P0, done today** | REPORT publish-ready reaches 48 within 24 h |
| R2 | Captions not word-level (#7) | Kokoro word timestamps, highlight the current word inside the existing caption block; staged as experiment E9 (half of renders) | Readability and retention on muted autoplay | Medium (renderer) | $0 | Caption safe-zone gate stays; no re-render of approved videos | P1 | Caption-sync QA per word; % viewed per arm |
| R3 | Weak retention on Luxury and Tech (16-18 % viewed vs 36-48 % elsewhere) | Channel-specific hook rewrite and pacing rules; shorter scene 1 (≤3 s), first visual change by 2 s | Biggest measured gap | Low (scripts and render params) | $0 | Lint keeps accuracy and no clickbait | **P1** | Average % viewed for Luxury/Tech at 7 d vs the Dec 7 baseline |
| R4 | No cover-frame control (#3) | Render scene 1 as a readable title card for the first 0.5 s; record the frame hash | Better feed and search click-through | Low | $0 | Must match the content (no misleading frame) | P2 | Frame present in QA; views at 72 h |
| R5 | Visual cadence about 8 s (#5) | E8: 10-12 shorter scenes vs 7 | Pattern interrupts | Medium | $0 | None | P2 (after E6/E7 verdicts) | % viewed by arm |
| R6 | Duration test blocked (#9) | Owner sets `OMEGA_AUTO_EDITORIAL` to v3 (one variable) | Finds the best length per niche | Owner action | $0 | Editorial policy remains the owner's | P1 (owner) | E4 paired test |
| R7 | Opportunity score uncalibrated (#11) | Fit weights to the 7-day engaged views/retention per topic once n ≥ 10 per channel | Topic selection by evidence | Low | $0 | Correlation labelled | P2 (data-gated, about Dec 14) | Holdout comparison |
| R8 | One narration voice style (#6) | Per-channel Kokoro voice + speed profile (already in Kokoro); A/B per channel | Less robotic, more channel identity | Low | $0 | Voice QA gate unchanged | P2 | Voice QA + % viewed |
| R9 | Publishing windows untested | Rotate one slot per channel ±3 h for 2 weeks | Time-of-day effect | Low | $0 | Buffer schedule changes are in the authorized scope | P3 | Views at 24 h by window |
| R10 | Revenue paths not tracked | Monetization roadmap per channel: YPP gap tracking (live), affiliate/sponsor opportunity log only, no commitments | Path to realized revenue | Low | $0 | No new commitments or spend without the owner (FTC disclosure for any affiliate later) | P2 | Dashboard section + owner decision list |

## D. Monetization status (2026-12-06 analytics)

- **Realized revenue:** $0 / UNKNOWN. No channel is in YPP, and the monetary scope is not requested.
- **Estimated revenue:** not estimated. No RPM data exists for these channels, so any estimate would be invented.
- **Operating expenses:** $0 metered. Repository Actions minutes are free (public repo); Buffer and Make are on existing plans.
- **Net profit:** $0.
- **YPP gap:** every channel needs about 500 subscribers and about 3M engaged Shorts views in 90 days for Expanded YPP (`omega-one/CHANNEL_DASHBOARD.md`). Facts is closest on views (189 engaged in 90 days); Business and Money Systems each have 1 subscriber.
- **Honest outlook:** at current engagement, monetization depends on retention and subscriber conversion improving by orders of magnitude, not on volume. R2, R3 and the experiment loop target exactly that.

## Next verification points
- **Within 24 h of PR #145:** publish-ready inventory ≥ 40, rising to 48. Unrendered scripts ≥ 24.
- **Dec 10:** review with E6/E7 verdicts or INSUFFICIENT_DATA, plus the first retention-by-arm data.
