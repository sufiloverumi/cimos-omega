# Monetization readiness and commercial tracking (T12)

Status 2026-12-02 22:00 UTC: **automated public-metrics tracking live** (channel RSS, every ops cycle, omega-ledger/analytics.json). Lifetime public views of the latest feed videos at first collection: BUSINESS 132 (15 videos), FACTS 245 (15), FINANCE 20 (1), LUXURY 224 (4), TECH 107 (1), MONEY-SYSTEMS 161 (15). 24h/72h/7d milestones are recorded only when observed near the mark, so they start appearing on 2026-12-03. Values that have not been measured are UNKNOWN. None are
estimated.

## Program thresholds (YouTube Help, checked 2026-12-02)
| Tier | Requirement | What it unlocks |
|---|---|---|
| Expanded YPP (eligible countries) | 500 subscribers, 3 valid public uploads in 90 days, and 3M qualified Shorts views in 90 days (or 3,000 long-form watch hours in 12 months) | Fan funding and Shopping |
| Full YPP | 1,000 subscribers, and 10M qualified Shorts views in 90 days (or 4,000 long-form watch hours in 12 months) | Ad revenue share (Shorts Feed and watch page) and Premium |

Shorts-feed views do not count toward long-form watch hours. Meeting a threshold makes a channel eligible to apply;
acceptance follows YouTube's monetization-policy review (no reused or repetitive mass-produced content). That review is
why editorial-v1 enforces original scripts, in-house visuals, sources and duplicate audits.

## Per-channel tracker (fill only with retrieved values)
| Channel | Published (verified IDs) | Subscribers | Shorts views, 90 d | Uploads, 90 d | Expanded YPP | Full YPP |
|---|---|---|---|---|---|---|
| DAAS-Business | 1 (R__60-CeeeI) | UNKNOWN | UNKNOWN | ≥1 | UNKNOWN | UNKNOWN |
| DAAS-Finance | 0 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |
| The Money Systems | 1 (WWaSoWvjbyc) | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |
| DAAS-Facts | 1 (ADCMRh9iZUI) | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |
| DAAS-Tech | 0 | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |
| DAAS-Luxury | 1 (eK-YHs6-OoA) | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |

Upload counts come from the publish ledger. Subscribers and views need an analytics access path (T10).

## Analytics access path (T10, needs an owner decision)
Claude cannot read YouTube Studio. These free options are ranked by effort:
1. **ChatGPT export (no setup):** twice weekly, ChatGPT exports YouTube Studio → Analytics → Advanced mode (Content,
   last 28 days: views, watch time, average view duration, subscribers, Shorts "viewed vs swiped away") as CSV and
   commits it to `omega-one/analytics/raw/<date>-<channel>.csv`. Claude parses it, updates this tracker and feeds results
   into topic and hook scoring.
2. **YouTube Data API v3 public counts (free quota):** an API key stored as a repository secret gives views per video
   and channel subscriber counts, but not retention. Owner action: create the key in Google Cloud (no billing needed for
   this quota) and add the secret `YOUTUBE_API_KEY`. Claude then adds a read-only metrics job to the ops cycle.
3. **YouTube Analytics API (OAuth):** retention and traffic sources. This needs an OAuth refresh token per channel, so
   it is deferred until options 1 or 2 show which channels are worth the setup.

## Commercial levers (in order of time-to-revenue at $0 extra cost)
1. **Volume with quality**: 12 per day across 6 channels. The 3 uploads in 90 days floor is met within a day.
   The real gate is views.
2. **Retention-first hooks**: when analytics arrive, rank topics by "viewed vs swiped" and average-percentage-viewed.
   Re-weight `content_intel` factors from measured data, never from priors (T11).
3. **Concentrate on winners**: after 14 days of data, shift the next batch's topic mix toward the channel and topic
   clusters in the top quartile. Keep all six channels publishing so none falls below the upload floor.
4. **Owned traffic**: pinned comment and description link to the strongest long-form or playlist per channel. This is
   a metadata change only, needs no render, and goes through the same editorial gate.
5. **After expanded YPP**: memberships and Shopping on the leading channel. No paid tools.

## Cost per output (tracked)
| Metric | Value |
|---|---|
| Spend to date (December 2026) | $0 |
| Actions minutes | free (public repository) |
| Cost per rendered video | $0 measured |
| Cost per published video | $0 measured |
