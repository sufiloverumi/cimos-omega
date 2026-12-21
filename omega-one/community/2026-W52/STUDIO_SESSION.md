# Community posts: Studio session for 2026-W52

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

## Packs ready (built 2026-12-20)

All six packs are written (`<CHANNEL>/pack.json`, from `make_packs.py`) and built with `python -m cimos_control.community build`: 0 lint problems each, 7 posts per channel (42 total: 12 image, 6 poll, 12 quiz, 6 promo, 6 text), with 12 in-house 1080x1080 PNGs. Every figure was checked against its cited page on 2026-12-20. Finance and Money Systems posts carry the education-only line.

Built late: the week starts Monday Dec 21. If the session happens after a post's date, skip that post; do not double up on later days. The Facts Dec 21 post says "today" and only works on Dec 21.

Estimated Studio time: about 2 minutes per post, so roughly 85 minutes for all 42 (about 15 minutes per channel). This is an estimate, not a measurement.
