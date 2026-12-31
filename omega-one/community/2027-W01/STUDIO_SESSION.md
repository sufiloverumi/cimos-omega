# Community posts: Studio session for 2027-W01

Native YouTube Studio scheduling (Create → Create post → arrow next to Post → Schedule post, time zone America/Los_Angeles). Each channel's posts, text, options and images are in `<CHANNEL>/SCHEDULE.md`.

| Channel | Posts/day | Posts this week | Frequency decision |
|---|---|---|---|
| DAAS-LUXURY | 1 | 7 | HOLD (no recorded metrics: UNKNOWN, not zero) |
| DAAS-TECH | 1 | 7 | HOLD (no recorded metrics: UNKNOWN, not zero) |
| DAAS-FINANCE | 1 | 7 | HOLD (no recorded metrics: UNKNOWN, not zero) |
| DAAS-BUSINESS | 1 | 7 | HOLD (no recorded metrics: UNKNOWN, not zero) |
| MONEY-SYSTEMS | 1 | 7 | HOLD (no recorded metrics: UNKNOWN, not zero) |
| DAAS-FACTS | 1 | 7 | HOLD (no recorded metrics: UNKNOWN, not zero) |

After the week, record each post's link, likes, comments and poll/quiz votes in `omega-one/community/community_ledger.json` (or paste Studio's Posts table to Claude). The next plan uses them.

## Packs ready (built 2026-12-31)

Six packs (`<CHANNEL>/pack.json`, from `make_packs.py`), built with `python -m cimos_control.community build`: 0 lint problems each, 7 posts per channel (42 total: 12 image, 6 poll, 12 quiz, 6 promo, 6 text). Every figure was checked against its cited page on 2026-12-31 (IRS, SSA, FDIC, FTC, USB-IF, NIST, GIA, eCFR, NOAA, EarthSky, timeanddate). Finance and Money Systems posts carry the education-only line. Business and Money Systems are back after the 2026-12-30 owner decision.

Date-bound posts: Facts Jan 4 (latest sunrise "around January 3 and 4") and Facts Jan 8 (supermoon on January 22). Finance Jan 9 says checks rose "this month". If the session happens after a post's date, skip it; do not double up.

Estimated Studio time: about 2 minutes per post, so roughly 84 minutes for all 42 (about 14 minutes per channel). This is an estimate, not a measurement.

No Studio results have been recorded for W50 to W53. Paste Studio's Posts table, or say the packs are not being scheduled, so the plan can decide whether to keep building packs.
