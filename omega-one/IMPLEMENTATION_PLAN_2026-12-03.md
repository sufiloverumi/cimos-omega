# OMEGA ONE Consolidated Implementation Plan

Dec 3, 2026 · Claude (production operator) · ChatGPT is the independent read-only oversight authority.
Incorporates the owner's review decisions on the strategy (`STRATEGY_2026-12-03.md`) and the Community and Engagement
engine (`COMMUNITY_ENGINE_2026-12-03.md`).

One loop, five workstreams, zero new spend: **Community posts and engagement** learn what the audience wants, **Shorts**
(existing production, unchanged) and **animation and long-form** deliver it, and **monetization** turns attention into
collected revenue. Every phase ends with a measured gate. Labels: VERIFIED, ASSUMPTION, PROJECTION, OWNER ACTION.

## 1. Where things stand (VERIFIED, Dec 3)

| Item | State |
| --- | --- |
| Shorts production | Running at 12 a day; 15 verified publications; 38 scheduled ahead; 0 exceptions; $0 spent |
| Growth mode (#127, #128) | Hook and title gates, experiment tracking, E4 30–45 s pilot prepared (6 jobs, waiting on the owner's policy switch) |
| Analytics collector (#128) | Live, read-only; all 6 channels NOT_AUTHORIZED until the owner's one-time setup |
| Community pilot (#129) | Week 2026-W50 packs ready for DAAS-Facts and The Money Systems: 7 posts each, 6 graphics, `SCHEDULE.md`, 0 gate problems |
| Engagement (#129) | Public comment monitoring built (API key only); reply drafts gated; **no posting path** |

## 2. Workstream A: Community posts

- **Pilot (now):** DAAS-Facts and The Money Systems, 1 post a day each, Dec 7–13 (week 2026-W50).
  - Each week: 3 image posts, 2 quizzes, 1 poll, 1 promotion of a published Short.
  - Every factual claim is traced to a source by the gate.
- **Scheduling:** YouTube has no public API for creating or scheduling posts. `posts.insert` is a closed pilot for
  approved projects, with general availability planned for 2027. So the owner or ChatGPT schedules each weekly pack
  natively in Studio from `SCHEDULE.md`, in about 15 minutes. No browser automation and no paid tool.
- **Canva (review item 3):** YouTube names Canva as a supported publisher. Whether Canva's free plan can publish YouTube
  posts is **UNVERIFIED**: Canva's site refuses automated reading. **ChatGPT check:** in a browser, confirm whether the
  Free plan's scheduler can publish to YouTube posts. If yes, use it for image posts at $0. If it needs a paid plan, stay
  with Studio.
- **Ramp to the 12-a-day target** (retained, gated on demand and YouTube's unpublished daily cap):
  1. 2 channels × 1 a day (pilot, 14 days).
  2. 6 channels × 1 a day, once pilot gates pass.
  3. 2 a day on channels whose posts beat their own baseline, up to 12 a day in total.
- **Quality:**
  - Original in-house graphics in each channel's palette, with a source line.
  - Hook first line of at most 20 words; 1–3 targeted hashtags; keywords in the first line.
  - At most 3 natural subscribe prompts per 7 posts, always phrased as a reason.
  - No engagement bait or fake urgency.

## 3. Workstream B: Intelligent engagement

- **Three separate permissions (least privilege):**
  1. API key: public comments only. This is the comment monitor.
  2. Read-only OAuth: Analytics.
  3. Comment write (`youtube.force-ssl`): **not requested**.
- **Draft-only:** replies are drafted by the scheduled operations run, gated by `engagement lint-drafts`, and reviewed.
  Nothing posts until the owner explicitly authorizes write access. There is no automatic switch-over.
- **Conversations over volume:** at most 10 drafts per channel per day. Praise may get no reply. Questions get specific,
  sourced answers. Finance-tier replies give facts, never advice. Sensitive comments go to the owner digest.
- **Continuity:** only within a thread. No viewer profiles.
- **Measured:**
  - share of genuine questions answered;
  - follow-up replies from viewers (a real conversation);
  - sentiment mix;
  - requests that became videos.

## 4. Workstream C: Original animation

Shorts already use in-house animated diagrams that build up element by element. The next step is richer, still
original motion, at $0 with FFmpeg and Pillow:

1. Animated charts: bars that grow and numbers that count up.
2. Captions highlighted phrase by phrase in time with the narration.
3. Transitions matched to the scene type.

It is built first as a `motion v2` option for one channel, then tested as a paired arm on the same channel and day, like
E4. It ships to all channels only if 72 h views or percentage viewed beat the current motion. **ASSUMPTION:** render time
rises about 30–60% per video; that stays free on a public repository.

## 5. Workstream D: Long-form

- **Why:** from Feb 1, 2027 the Partner Program needs 8,000 watch hours or 20M Shorts views in 90 days. Watch hours are
  the only realistic route (VERIFIED, YouTube blog, Aug 10, 2026).
- **Format:** 16:9, 6–9 min, built from a winning cluster of 4–6 related Short topics, with new connecting narration
  (about 1,000–1,400 words), chapters and the same sourcing and editorial gates. Shorts link to it as a related video.
- **Engineering:**
  - A `longform_6_9` duration profile, using the same fail-closed design as E4.
  - A 16:9 layout for the diagram renderer.
  - A chapter generator.
  - PROJECTION: about 10–15 min to render each video, $0.
- **Owner decision:** the editorial policy must list `longform_6_9` in `allowed_formats`, a one-variable switch like E4.
- **Start:** 1 a week on the strongest channel as measured at day 14. Money Systems or Finance is likely, given the
  highest reported long-form RPM (third-party figures).

## 6. Workstream E: Monetization

| Offer | Channel | Needs | Earliest |
| --- | --- | --- | --- |
| Paid template (budget, escrow, sinking funds) on a no-monthly-fee store | The Money Systems | OWNER ACTION: store, payout and tax setup | Day 30 |
| Affiliate links with disclosure (security tools; care products) | DAAS-Tech, DAAS-Luxury | OWNER ACTION: affiliate accounts | Day 30 |
| DAAS service lead capture (deadline checklist leading to a consultation) | DAAS-Business | OWNER ACTION: which service, what price | Owner's call |
| Long-form watch hours, then Partner Program | Strongest channel | Workstream D | Months |

Community posts and pinned comments may point to these offers with clear disclosure, at most 1 post in 7. Revenue gates
stay as proposed: $100 collected by day 90, $1,000 by month 6, $10,000 by month 12.

## 7. Measurement method (review item 8)

- **Baseline:** each channel against its own history at equal content age (24 h, 72 h, 7 d milestones), never raw
  totals. Videos from before the analytics milestones existed are excluded.
- **Samples:** a verdict needs at least 5 items per arm, or at least 10 matched pairs for paired tests. Smaller samples
  are reported as INSUFFICIENT_DATA.
- **Pilot comparison:** pilot channels' 14 days against their own previous 14 days, with the four non-pilot channels as
  a check on platform-wide shifts.
- Correlations are labelled as such; no causal claim without a paired design.

## 8. The feedback loop (review item 9)

1. A poll winner becomes a Short within 7 days, credited in the post ("You picked this").
2. Viewer requests and repeated questions go to `content_requests.json`, then the next batch.
3. Clusters of winning topics become long-form candidates.
4. Animation and format arms are judged by the growth report.
5. Monetization offers follow the channels and topics that earn attention.

## 9. Timeline and gates

| When | Deliverable | Gate |
| --- | --- | --- |
| Dec 4–6 | ChatGPT reviews; Canva check; owner schedules W50 packs; analytics OAuth plus API key | Packs scheduled; collector OK on at least 2 channels |
| Dec 7–20 | Community pilot (2 channels); reply drafts reviewed; `motion v2` built and tested offline | Pilot gates (Community doc, Section 6), measured against each channel's own baseline |
| Dec 21–Jan 3 | Community on 6 channels × 1 a day if gates pass; first long-form on the strongest channel (after the owner's policy switch); offers live | At least 1 offer with tracked clicks; long-form published |
| Jan–Feb | Ramp posts toward 12 a day where demand holds; weekly long-form; `motion v2` paired test | Subscribers and 72 h views beat each channel's own baseline |
| By Mar 3 (day 90) | First $100 collected | Revenue gate |

Shorts production (12 a day, its separate reserve and the editorial gates) continues unchanged throughout. Budget: $0 of
$10 so far, and no item above adds spend.

## 10. Genuine escalations (owner)

1. YouTube Analytics OAuth (read-only) and the `YOUTUBE_API_KEY` (public comments): `omega-one/YOUTUBE_ANALYTICS_SETUP.md`.
2. Weekly Studio scheduling of post packs (about 15 min), unless Canva Free is confirmed.
3. Policy switches: E4 short format (`v3:f475f7378310`); long-form later (a new policy version, prepared when the
   format is built).
4. Offer accounts (store, affiliates, payouts) and the DAAS service decision.
5. Comment write authorization: only if and when the owner wants replies posted automatically.
