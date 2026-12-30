# OMEGA ONE — GROWTH MODE (permanent)

Activated 2026-12-03 by owner directive. Priority: subscribers, qualified (engaged) views, retention and monetization
readiness over raw volume. Same six channels, same slots, same editorial gates, same $10/month ceiling, no paid tools,
no artificial engagement, no misleading clickbait (every hook's payoff is delivered in the video).

## 0. Current direction (owner decision 2026-12-23; overrides anything below that conflicts)

Why: the six channels had 6 subscribers and 7,767 views in 90 days (YouTube Analytics, collected 2026-12-22). Median views
per video: 12. The limit is audience, not publishing capacity.

1. **All six channels produce again (owner decision 2026-12-30).** It replaces the 2026-12-23 pause of DAAS-BUSINESS and MONEY-SYSTEMS,
   and any scheduled-task text that still says they are paused. Both run the 30-day program in section 0a.
2. **Topics:** at least half of each batch follows the four best videos (44 % of all views). This is a small sample, a direction
   and not proof:
   - Facts: something the viewer can see outside this week, or a dated sky event ("Autumn Leaves Were Yellow All Summer" 988;
     Geminid peak night 854).
   - Finance: a new-year official limit with the number in the title ("How Much Can You Gift in 2026? $19,000" 993).
   - Luxury: how a watch or gem measure works (watch power reserve 685).
   - Tech: no clear winner (best 214, storage sizes). Prefer everyday device numbers people search for.
3. **Infrastructure freeze:** fix only what stops publishing or puts a channel at risk. No new tools, platforms or dashboards.
   Owner-approved exception 2026-12-30: the direct YouTube route (`omega_direct`, YOUTUBE_DIRECT_SETUP.md).
4. **Decision date 2027-01-31, per channel:** continue only if its 28-day views are at least double the 2026-12-22 value
   (Facts 2,687; Luxury 1,725; Finance 1,417; Tech 812). The owner confirms any stop.
5. NIRVANA WITHIN product sales come before OMEGA growth when time or attention is limited.

### 0a. 30-day program for Business and Money Systems, and the 70/20/10 mix (owner decision 2026-12-30)

**Period:** 2027-01-01 to 2027-01-30, judged on 2027-01-31 with the other channels. **Pace:** one video a day per channel until direct
publishing is proven there and stock is at target; two a day only after that (`config/omega_direct_v1.json`).

**Starting point** (public feed and YouTube Analytics, 2026-12-30): Business 374 views in 28 days, median 9 a video, 187 from the Shorts
feed. Money Systems 48 views in 28 days, median 1, **6 from the Shorts feed**. Money Systems has a distribution problem first
(reviews/MONEY_SYSTEMS_P0_2026-12-09.md): better scripts may not be enough, and that is a finding to report, not to hide.
**Success:** 28-day views at least double (Business 748, Money Systems 96), and for Money Systems at least 60 Shorts-feed views (from 6).

**Do not write again for these two channels:** procedure and rule explainers ("X Rules", "X Explained", deadline and form walk-throughs),
bare labels, or any topic already published there. Four queued scripts of that kind are held (`render_request.HELD_SCRIPTS`).

**Mix per batch, all six channels.** Label every script in BATCH_NOTES.md as PROVEN, VARIATION or EXPERIMENT:
- **70 % proven:** a format that already did at least three times its channel's median. Today, all from small samples: something the viewer
  can see outside this week or a dated sky event (Facts); a new-year official limit with the figure in the title (Finance); how a watch or gem
  measure works (Luxury); why a device number looks wrong (Tech).
- **20 % variation:** one of those with exactly one thing changed (hook, length, visual or ending), and the change named.
- **10 % experiment:** a new format, one idea per script.
- A channel with no proven format of its own borrows one from another channel and labels it VARIATION, not PROVEN. Business: what a changed 2027
  number costs or saves a small firm; why something normal in business works the opposite way (its best video: "Why Employers Pay FUTA Tax and
  Workers Never Do", 63 views). Money Systems: two real prices side by side with one calculation (its best: "$4.80 vs. $6", 104 views).
- Move a format to PROVEN, or out of it, only in the weekly review with n of at least 5 at equal video age. Otherwise write INSUFFICIENT_DATA.
- First length to test, within E4's own rules (experiments/E4_SHORT_FORMAT.md): 30-45 s. It led at 24 h (median 16 vs 9, n=11), too few to settle it. Every existing gate still applies.

Weekly reviews (YouTube Analytics, last complete day 2026-12-24; correlations, not proof):
- 2026-12-28: active-channel views Dec 18-24 = 534 vs 2,004 for Dec 11-17 (Facts 39 vs 1,050; Luxury 160 vs 545; Finance 232 vs 52;
  Tech 103 vs 357); net subscribers 0 (total 6). Posting is back to 6-7 days of 7 per active channel since Dec 22. Title frame and
  hook type: NO_CLEAR_DIFFERENCE at 24 h and 72 h (contrast leads only at 7 d, n=12); E4 short format 2 pairs, INSUFFICIENT_DATA;
  E6 music 17 pairs, p=0.79, NO_CLEAR_DIFFERENCE. Tech scam-alert vs device topics at 72 h: median 19.5 (n=4) vs 21 (n=18), no
  difference. **No change this week: evidence too thin; keep items 1-5.** The 12-23 topic direction is too young to judge (its Facts
  sky-event videos publish Jan 1 and Jan 3); judge it on 2027-01-04 by 72 h views of winner-style vs other videos per channel.

## 1. Measured baseline (public feed, 2026-12-03 20:25 UTC)

- OMEGA publications: 13 verified at 20:25 UTC; on the public feed they total 63 views and 2 likes (about 4.8 views
  each). Owner-reported, consistent with the feed.
- 13 of the 14 uploads since 2026-12-02 use **bare topic-label titles** ("Sinking funds", "Contribution margin"):
  average 4.3 views. The 41 older channel videos with **specific titles** ("$4.80 vs. $6: Which Grocery Pack Is Cheaper
  per Ounce?", "Your Eyes Saw It, Your Brain Deleted It") average 20.6 (median 8); older bare-label titles average 6.6.
  Confounded by age and sample size: a hypothesis, not proof.
- Batch 24: 18/24 hooks are the same "question? answer." shape, 21/24 titles are bare labels, 24/24 end on
  "Follow <channel> for more" (`python -m cimos_control.growth lint`).

## 2. Diagnosis

1. **The seed test is failing in the first seconds.** Shorts are tested on a small feed audience first. Feed viewers
   decide in about one second, and the question-then-answer opener gives no reason to stay.
2. **Titles carry no promise.** Bare labels say nothing to feed or search viewers.
3. **Sameness is a policy risk.** YouTube's inauthentic-content policy (renamed July 2025, clarified July 2026) targets
   "AI-generated content made with generic or unoriginal templates giving the impression of mass production". The rule
   is about sameness, not the AI voice, so hook, title and CTA shape must vary across each batch.

## 3. Rules every new batch must meet (enforced by `cimos_control.growth.lint_batch`)

- **First read section 0a:** the 70/20/10 mix and labels apply to every batch, and Business and Money Systems have formats not to repeat.

- Narration length is checked, not only words: every script must be estimated at 46-66 s (`spoken.estimate_seconds`; lint
  `NARRATION_TOO_LONG` / `NARRATION_TOO_SHORT`). Long dollar figures are slow to say: speak the three or four that matter
  and put the rest on screen.
- First sentence is the surprising fact, the stake, or the concrete number, at most 20 words; never a bare
  "Why/How/Is…?" question without a number. Scene 1's on-screen text echoes it.
- Title: keyword first, at most 60 characters, states the payoff or the surprising number; never a 1-4 word label.
- **Mandatory (owner rule 2026-12-23): every title carries a true `$` amount, number, days, "million" or a strong keyword**
  (secret, hidden, never, mistake, warning, deadline, limit...), and so do the first 125 characters of every description.
  `TITLE_NO_VIRAL_HOOK` / `DESC_NO_VIRAL_HOOK` fail ids dated from 2026-12-24. Prefer `$` and big numbers when the source has
  them. The figure or word must be true to the script: `NUMBER_NOT_IN_SCRIPT` and `POWER_WORD_UNSUPPORTED` still block.
- **Mandatory: one emoji in every title and at the start of every description.** `title_style` adds it when the post is created, so
  write titles without one (at most 60 characters). A title with its own fitting emoji is kept as written; never more than one.
- **Title frameworks (owner approved 2026-12-23).** Write each title in one of these, with the hook in the first 30 characters:
  - *Contrast:* two real figures or a flipped belief ("HSA Limits 2027: $4,500 Alone vs $9,000 for Family").
  - *Stakes or warning:* what goes wrong, or "never/stop/don't" ("Never Delete Photos Before an iPhone Trade-In").
  - *Curiosity:* open a question the video answers ("The Real Reason a Ball Drops on New Year's Eve").
  - *Number first:* the figure is the story ("Klarna to Pay $16 Million Over Buyer Protection").
  Keep the search keyword in the first 40 characters. Start from the stake or the figure, never from a dry label ("X Explained", "X Rules").
  Never write first-person stories ("How I made...", "I tried... for 30 days"): the narrator is AI (`TITLE_FAKE_FIRST_PERSON`).
  No framework in more than half a batch (`TITLE_FRAME_MONOCULTURE`); the growth report compares views per `title_frame`.
- No hook type, title style or CTA line in more than half the batch.
- Editorial requires the channel follow line ("Follow <channel>"). Make it specific ("Follow DAAS Facts for the science behind
  the season"), never the bare "Follow X for more."; no ending in more than half the batch.
- The follow reason names a concrete theme the channel keeps covering (T22: `CTA_VAGUE` fails "for clear money rules"
  in ids dated after 2026-12-12). Never use the same follow line twice in a batch. Prefer the theme of that channel's next queued scripts, and
  never promise a specific video or date, because FIFO order can change.
- Descriptions: first line = keyword plus the claim; then sources; 2-4 hashtags.
- Packaging (`packaging_score`, enforced by `growth.lint_batch`): every number in a title is spoken in the narration; a power word
  (Secret, Hidden, Warning, Mistakes...) only when the script supports it; no clickbait phrases, no engagement bait; write 3-5
  `title_candidates` per job and ship the best accurate one. Hashtags 2-4 and description keyword-first are advice.
- CTAs (`packaging_score.classify_cta`, YouTube fake-engagement policy 3399767): specific, context-aware asks are encouraged;
  generic "like and subscribe" is allowed but advised against; incentivized engagement, sub4sub and giveaways block the batch.
- Finance and Money Systems: narrator explains sourced facts, never a persona giving advice (policy names
  "AI podcast host offering financial guidance" as ineligible).

`build_batch.py` for batch 31 onward runs `growth.lint_batch` and `growth.check_plan(jobs, growth.plan_batch(findings))`,
and fails on any batch-level warning, `TITLE_BARE_LABEL`, `HOOK_GENERIC_QUESTION` or `PLAN_MISMATCH`. That is how measured
winners reach production automatically.

## 4. Experiments

| ID | Variable | Arms | Status | Read at |
|---|---|---|---|---|
| E1 | Title style + hook | bare label / question hook (batch 24 + first 12 of batch 30) vs payoff or number title + fact/stake hook (12 rewritten batch-30 jobs) | **RUNNING**: 12 unrendered jobs rewritten 2026-12-03, no re-render | 24 h and 72 h, 5+ per arm |
| E2 | Hook type | number / stakes / contrast / question-with-number, rotated within each channel | batch 31 | 24 h / 72 h |
| E3 | Ending | payoff line vs channel-specific follow reason vs generic follow | batch 31 | subscribers gained (needs YouTube Analytics) and 72 h views |
| E4 | Length | 30-45 s vs 50-60 s, paired by channel and day | **PREPARED + VALIDATED OFFLINE** (6 wave-1 jobs, fail-closed). Starts when the owner sets `OMEGA_AUTO_EDITORIAL` to `v3:f475f7378310`; see `omega-one/experiments/E4_SHORT_FORMAT.md` | sign test, at least 10 pairs at the same milestone |
| E5 | Topic cluster | seasonal (year-end tax deadlines, holiday scams, winter science) vs evergreen | batch 31 | 72 h / 7 d |
| E6 | Music bed | original in-repo synthesized, mood-matched, ducked bed vs narration only (50/50 by content-id hash, `omega-one/policy/music_policy.json`) | **RUNNING** from the next render (2026-12-04); arm recorded in the production ledger | 72 h views now; % viewed per arm with YouTube Analytics |
| E7 | Ending | loop (the last content sentence calls back to the hook) vs payoff vs question; measured by `growth.ending_type` | **MEASURING**: batches 24/30/31 are 59 payoff, 1 loop. Batch 32+ writes 1 loop ending per channel (content-true, before the required follow line) | 72 h views and, with YouTube Analytics, % viewed (>100 % = replays) |

Not tested: publishing time. YouTube says time of day does not matter for Shorts except news, so the slots stay fixed.

A winner needs 5 or more videos in each arm, a median 1.5 times or more the next arm, and a gap of at least 3 views.
A winner is used in 2 of the 4 scripts per channel. The other 2 keep exploring, so one lucky result can't lock the
factory into a new template.

## 5. Measurement

- `public_metrics` (every ops cycle) freezes views and likes at **24 h, 72 h and 7 d** per video.
- `python -m cimos_control.growth report` joins them with the publish ledger and the job specs, tags each video's
  arms and writes `omega-one/GROWTH_REPORT.md` + `omega-one/growth_findings.json`.
- **30-day views, retention ("stayed to watch"), average percentage viewed and subscribers gained are UNKNOWN** from
  the public feed. The feed lists only the 15 newest videos, about 7.5 days at 2 per day. These are the metrics that
  matter most for Shorts and YPP. They need YouTube Analytics access, which only the owner can authorize.
- YPP counts engaged views, not the raw views the feed shows (view counting changed on 2025-03-31).
- **Retention and subscribers:** `.github/workflows/omega-analytics.yml` (read-only) writes `omega-ledger/youtube_analytics.json`
  once the owner completes the one-time `omega-one/YOUTUBE_ANALYTICS_SETUP.md`. `growth report --youtube` then adds
  percentage viewed per arm.

## 6. The loop (no owner involvement)

1. Every ops cycle: metrics sampled, milestones frozen (existing automation).
2. Daily (scheduled operations run):
   - push `ops/analytics-requests/A-<yyyymmdd>-<nnn>.json` = `{"request_id", "requested_by"}` to run the read-only analytics collector;
   - run `growth report` with `--youtube youtube_analytics.json` when that file exists on the ledger branch;
   - commit the report only if it changed.
   `NOT_AUTHORIZED` is expected until the owner's one-time setup and is not an exception. A channel that was `OK` and turns
   `AUTH_EXPIRED`, `SCOPE_MISSING` or `WRONG_CHANNEL` is reported to the owner once.
3. Weekly: competitor and trend research (`omega-one/research/competitors.json` gives `research/LATEST.md`), adding gaps to the backlog.
4. Each new batch: read `guidance` from `growth_findings.json`, choose topics from the backlog below and the
   winning arms, write original scripts with every source fetched, pass `growth.lint_batch` and editorial screening, merge.
5. When 10 or more videos per channel have 72 h milestones: propose recalibrated `content_intel` weights in a PR.

## 7. Topic backlog from research (2026-12-03). Every figure must be verified on the primary source before scripting

- Luxury: COSC chronometer test; hand vs machine saddle stitching; Champagne appellation (December); EU ban on
  destroying unsold textiles; cashmere fibre micron grades.
- Tech: delivery-scam texts in December (FTC); GB vs GiB storage gap; gift-card scams (FTC); eSIM; public USB charging
  advisories (FCC/FBI).
- **Finance, top priority (T21, 2026-12-15 to 2027-01-15; seasonal search demand, sources in research/2026-12-15.md).** Take these
  first, in this order. Each differs from the Finance topics already covered (RMD penalty, 401(k) limit, wash sale, capital-loss cap, FSA):
  1. Giving without itemizing: the new cash-gift deduction, up to $1,000 single / $2,000 joint, gifts by Dec 31 (verify on irs.gov).
  2. IRA limit 2027 stays $7,500 plus $1,100 at 50+, while the 401(k) limit rises (IRS Notice 2026-66).
  3. Roth IRA income phase-out 2027: $158,000-$173,000 single, $250,000-$260,000 joint (Notice 2026-66).
  4. Mandatory Roth catch-up 2027: applies above $155,000 of 2026 wages (Notice 2026-66).
  5. First RMD: waiting until April 1, 2027 can put two RMDs in one tax year (verify on irs.gov).
  6. Saver's Match replaces part of the Saver's Credit for tax years after 2026 (Notice 2026-66, footnote 2; verify section 6433).
  7. Exempt from withholding? A new W-4 is due Feb 16, 2027 (IRS Pub. 509 for 2027).
- Finance (earlier list): year-end RMD deadline; FSA grace period vs carryover; wash-sale rule (IRS Pub 550); annual gift tax
  exclusion; new-year 401(k)/IRA limits (IRS announcement).
- Business (2026-12-15 additions): 1099-NEC/MISC threshold is $2,000 for 2026 payments, was $600 (verify on irs.gov); Jan 31, 2027 is a
  Sunday, so W-2 and 1099-NEC are due **Feb 1, 2027** (Pub. 509); IRS FIRE retired, e-file through IRIS (verify on irs.gov).
- Business: 1099-NEC due Jan 31; Q4 estimated tax in January; break-even in one example; holiday inventory and cash
  flow; current BOI reporting status (FinCEN).
- Money Systems: statement date vs due date (CFPB); buy-now-pay-later in a budget (CFPB); escrow shortage letters;
  January subscription audit; emergency fund for irregular income.
- **Money Systems RECOVERY OVERRIDE (P0, 2026-12-09 to 2026-12-16; see omega-one/reviews/MONEY_SYSTEMS_P0_2026-12-09.md).**
  It replaces the line above for new MON scripts.
  - Topics: real-estate and cash-flow math only (rent vs buy monthly cost, mortgage points break-even, cap rate, DSCR,
    house-hack cash flow, escrow shortage, PMI removal at 78%). No consumer-credit or consumer-law rules this week
    (Finance and the existing MON queue cover them).
  - E-MON1 hook: the first sentence and scene 1 text put two concrete numbers side by side ("$4.80 vs $6" pattern).
  - E-MON2: one calculation per Short, with the payoff number spoken by about second 20.
  - Never repeat a topic already published on MON (sinking funds and unit prices are already used twice).
  - Every figure computed from a fetched regulator or .gov source; tier-C rules unchanged.
- Facts: winter solstice vs coldest day; why breath is visible in the cold; leap seconds ending (NIST/BIPM); the
  Gregorian calendar's skipped days; Moon illusion near the horizon.
- Facts (2026-12-15 additions): the Dec 23 supermoon, the closest full Moon since 2018 (verify on nasa.gov); why a full Moon hides the
  Ursids (Dec 21-22); what a planet parade really is (late December).
- Tech (2026-12-15 additions): work-from-home and seasonal-job scams (FTC alerts Dec 10 and 14); CES 2027 (Jan 6-9) only with a
  published specification or standard as the source, never rumours.
- Facts (2026-12-22 additions, sources in research/2026-12-22.md): perihelion Jan 3 (closest to the Sun in northern winter); the
  Quadrantids night of Jan 3/4 with a thin crescent Moon; the Jan 22 Wolf Moon as 2027's only supermoon (verify on nasa.gov).
- Tech (2026-12-22 additions): FTC-Chairman impersonation scams (FTC alert 2026-12-17); what "buyer protection" on buy-now-pay-later
  does and does not cover (FTC v. Klarna allegations 2026-12-16; state as allegations).
- Luxury (2026-12-22): no confirmed Jan 2027 Rolex price change; no 2027 price figure until a primary source publishes one.
- Finance (2026-12-29, IRS IR-2026-136): 2027 limits: 401(k) $25,500, 50+ catch-up $8,500, ages 60-63 catch-up $11,750, IRA
  $7,500 unchanged.
- Tech (2026-12-29): CES 2027 Jan 6-9, one verified announced product or standard per Short, after Jan 6.
- Facts (2026-12-29 correction): the Jan 22 Wolf Moon is the closest full Moon of 2027 and the first of two supermoons (Star Walk),
  not the only one; verify on nasa.gov.

## Sources

- YouTube Help, Shorts views and engaged views: https://support.google.com/youtube/answer/12220281
- TechCrunch, Shorts view counting change (2025-03-26): https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted
- TechCrunch, Shorts algorithm Q&A with the Shorts product lead (2023-08-25): https://techcrunch.com/2023/08/25/youtube-demystifies-the-shorts-algorithm-views-and-answers-other-creator-questions/
- YouTube Help, Shorts up to 3 minutes: https://support.google.com/youtube/answer/15424877
- YouTube blog, Shorts deep dive: https://blog.youtube/creator-and-artist-stories/youtube-shorts-deep-dive/
- YouTube Help, YPP monetization policies: https://support.google.com/youtube/answer/1311392
- YouTube Help, hashtags: https://support.google.com/youtube/answer/6390658
- TechCrunch, AI slop policy clarification (2026-07-20): https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/
- Tubefilter, inauthentic content update (2026-07-13): https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/
- Social Media Today, inauthentic content rename (2025): https://www.socialmediatoday.com/news/youtube-clarifies-monetization-update-inauthentic-repeated-content/752892/
