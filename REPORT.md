# OMEGA ONE operations report
Generated 2026-12-31T14:25:11Z (deterministic, from omega-ledger). Verified publications to date: **193**.

## Exceptions (handled automatically unless marked OWNER DECISION)
- BUFFER ROUTE FAILING: the last 5 Buffer posts did not publish. At risk, still queued there: FAC-20261222-003, FAC-20261222-004, FAC-20261223-001. Check status.buffer.com; never re-queue to Buffer until a post succeeds
- RENDER MINUTES EXHAUSTED: 3005 of 3000 used; no renders until Thu Dec 31 16:00 PT unless the owner raises OMEGA_RENDER_MONTHLY_MINUTES
- OVERDUE FIN-20261212-005 (DAAS-FINANCE) due Wed Dec 30 21:00 PT: no YouTube ID after 2 h
- OWNER DECISION: QUARANTINED FAC-20261222-001 (DAAS-FACTS): BUFFER_STATUS_ERROR (Buffer: This post would go over this channel's daily posting limit, so it wasn't published. To publish it, retry it on another day, or schedule fewer posts a day for this channel.)
- OWNER DECISION: QUARANTINED FAC-20261207-001 (DAAS-FACTS): BUFFER_STATUS_ERROR (Buffer: The daily posting limit for this channel has been reached! Please try reducing the amount of times per day in your schedule and try again later.)
- OWNER DECISION: QUARANTINED FAC-20261222-002 (DAAS-FACTS): BUFFER_STATUS_ERROR (Buffer: This post would go over this channel's daily posting limit, so it wasn't published. To publish it, retry it on another day, or schedule fewer posts a day for this channel.)
- OWNER DECISION: QUARANTINED BIZ-20261222-002 (DAAS-BUSINESS): BUFFER_STATUS_ERROR (Buffer: This post would go over this channel's daily posting limit, so it wasn't published. To publish it, retry it on another day, or schedule fewer posts a day for this channel.)
- WAITING FOR UPLOAD TEC-20261222-004 (DAAS-TECH) slot Sun Jan 03 18:00 PT: claimed, no YouTube ID yet
- WAITING FOR UPLOAD LUX-20261224-001 (DAAS-LUXURY) slot Mon Jan 04 15:00 PT: claimed, no YouTube ID yet
- WAITING FOR UPLOAD BIZ-20261213-001 (DAAS-BUSINESS) slot Thu Dec 31 22:00 PT: claimed, no YouTube ID yet
- WAITING FOR UPLOAD LUX-20261212-005 (DAAS-LUXURY) slot Sat Jan 02 15:00 PT: claimed, no YouTube ID yet
- WAITING FOR UPLOAD TEC-20261212-003 (DAAS-TECH) slot Fri Jan 01 18:00 PT: claimed, no YouTube ID yet
- WAITING FOR UPLOAD MON-20261214-001 (MONEY-SYSTEMS) slot Thu Dec 31 12:00 PT: claimed, no YouTube ID yet
- WAITING FOR UPLOAD TEC-20261212-004 (DAAS-TECH) slot Sat Jan 02 18:00 PT: claimed, no YouTube ID yet
- WAITING FOR UPLOAD LUX-20261223-001 (DAAS-LUXURY) slot Sun Jan 03 15:00 PT: claimed, no YouTube ID yet
- EMPTY SLOTS DAAS-LUXURY: 2 free in next 48 h
- EMPTY SLOTS DAAS-TECH: 2 free in next 48 h
- EMPTY SLOTS DAAS-FINANCE: 2 free in next 48 h
- EMPTY SLOTS DAAS-BUSINESS: 3 free in next 48 h
- EMPTY SLOTS MONEY-SYSTEMS: 3 free in next 48 h
- EMPTY SLOTS DAAS-FACTS: 3 free in next 48 h
- LOW INVENTORY: 10 publish-ready videos (< 24, half the target)
- METRICS FEED DAAS-BUSINESS: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED DAAS-FACTS: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED DAAS-FINANCE: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED DAAS-LUXURY: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED DAAS-TECH: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED MONEY-SYSTEMS: HTTPError: HTTP Error 503: Service Unavailable

## Health
| Channel | Health | Safely scheduled 48 h | At risk | Spare (unscheduled) | Blocked | Next publication | Short of 8 |
|---|---|---|---|---|---|---|---|
| DAAS-LUXURY | AMBER | 2 | 0 | 0 | 3 | Thu Dec 31 15:00 PT | 6 |
| DAAS-TECH | AMBER | 1 | 0 | 0 | 3 | Thu Dec 31 18:00 PT | 7 |
| DAAS-FINANCE | RED | 2 | 0 | 1 | 0 | Thu Dec 31 21:00 PT | 4 |
| DAAS-BUSINESS | RED | 0 | 0 | 0 | 2 | NONE | 8 |
| MONEY-SYSTEMS | RED | 0 | 0 | 0 | 1 | NONE | 8 |
| DAAS-FACTS | RED | 0 | 3 | 0 | 3 | Fri Jan 01 13:00 PT | 5 |

RED: overdue, or nothing booked in 48 h on a working route. AMBER: below target, a free slot, or a booking on a failing route. PAUSED: owner decision.
- Usable unpublished: 10; genuine spares: 1; first active channel runs dry: Thu Dec 31 06:25 PT
- Last 7 days: 34 published (4.9 a day), 6 missed, success 85 %
- Render minutes: EXHAUSTED, 3005 of 3000 used (measured Sun Dec 27 10:37 PT), about 3479 projected for the month; counter restarts Thu Dec 31 16:00 PT
- Direct YouTube route: DAAS-LUXURY NOT STARTED, DAAS-TECH NOT STARTED, DAAS-FINANCE NOT STARTED, DAAS-BUSINESS NOT STARTED, MONEY-SYSTEMS NOT STARTED, DAAS-FACTS NOT STARTED

## Channels
| Channel | Published | Scheduled ahead | Publish-ready (target 8) | Covered until | Free slots 48 h | Unrendered scripts (target 4) | Public views (latest feed) |
|---|---|---|---|---|---|---|---|
| DAAS-LUXURY | 33 | 2 | 2 | Fri Jan 01 15:00 PT | 2 | 4 | 2163 |
| DAAS-TECH | 33 | 1 | 1 | Thu Dec 31 18:00 PT | 2 | 4 | 984 |
| DAAS-FINANCE | 29 | 3 | 4 | Sat Jan 02 21:00 PT | 2 | 4 | 1641 |
| DAAS-BUSINESS | 32 | 0 | 0 | NONE | 3 | 5 | 490 |
| MONEY-SYSTEMS | 34 | 0 | 0 | NONE | 3 | 4 | 207 |
| DAAS-FACTS | 32 | 3 | 3 | Sun Jan 03 13:30 PT | 3 | 4 | 2978 |

## Published in the last 24 h
- Wed Dec 30 15:00 PT DAAS-LUXURY LUX-20261222-002: https://www.youtube.com/watch?v=A8OS469R1bs
- Wed Dec 30 18:00 PT DAAS-TECH TEC-20261212-005: https://www.youtube.com/watch?v=dDxTZk6pOFY

## Already public (old Buffer failures later posted another way; never re-post)
- MON-20261203-101: https://www.youtube.com/watch?v=5Ucl1AduREk
- FIN-20261207-002: https://www.youtube.com/watch?v=FUGF3tFWAM0
- FAC-20261212-001: https://www.youtube.com/watch?v=KshIBDIavYQ
- BIZ-20261203-101: https://www.youtube.com/watch?v=ynQqg3Ugap8

## Next 24 h
- Thu Dec 31 15:00 PT DAAS-LUXURY LUX-20261222-004
- Thu Dec 31 18:00 PT DAAS-TECH TEC-20261223-002
- Thu Dec 31 21:00 PT DAAS-FINANCE FIN-20261222-004

## Cost and revenue
- Spend: no metered service is configured (public repo: Actions minutes free; Buffer/Make existing plans). Monthly ceiling $10.
- Cost ledger: Actions 3005 min in 2026-12 (measured 2026-12-27T18:37:10+00:00, resolver cap 3000; $0 billed on a public repo); R2 storage UNKNOWN (not measured); Buffer/Make plan fees UNKNOWN (outside the repo).
- Revenue: UNKNOWN (no monetized channel yet; YPP thresholds in omega-one/MONETIZATION_READINESS.md).
- Public metrics updated: 2026-12-31T06:17:26Z
