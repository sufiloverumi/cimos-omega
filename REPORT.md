# OMEGA ONE operations report
Generated 2027-01-01T12:51:39Z (deterministic, from omega-ledger). Verified publications to date: **196**.

## Exceptions (handled automatically unless marked OWNER DECISION)
- BUFFER ROUTE FAILING: the last 5 Buffer posts did not publish. At risk, still queued there: FAC-20261222-003, FAC-20261222-004, FAC-20261223-001. Check status.buffer.com; never re-queue to Buffer until a post succeeds
- OVERDUE FIN-20261222-004 (DAAS-FINANCE) due Thu Dec 31 21:00 PT: no YouTube ID after 2 h
- OWNER DECISION: QUARANTINED FAC-20261222-001 (DAAS-FACTS): BUFFER_STATUS_ERROR (Buffer: This post would go over this channel's daily posting limit, so it wasn't published. To publish it, retry it on another day, or schedule fewer posts a day for this channel.)
- OWNER DECISION: QUARANTINED FAC-20261207-001 (DAAS-FACTS): BUFFER_STATUS_ERROR (Buffer: The daily posting limit for this channel has been reached! Please try reducing the amount of times per day in your schedule and try again later.)
- OWNER DECISION: QUARANTINED BIZ-20261213-001 (DAAS-BUSINESS): INTENT_WITHOUT_POST_ID
- OWNER DECISION: QUARANTINED MON-20261214-001 (MONEY-SYSTEMS): INTENT_WITHOUT_POST_ID
- OWNER DECISION: QUARANTINED FAC-20261222-002 (DAAS-FACTS): BUFFER_STATUS_ERROR (Buffer: This post would go over this channel's daily posting limit, so it wasn't published. To publish it, retry it on another day, or schedule fewer posts a day for this channel.)
- OWNER DECISION: QUARANTINED BIZ-20261222-002 (DAAS-BUSINESS): BUFFER_STATUS_ERROR (Buffer: This post would go over this channel's daily posting limit, so it wasn't published. To publish it, retry it on another day, or schedule fewer posts a day for this channel.)
- WAITING FOR UPLOAD LUX-20261224-001 (DAAS-LUXURY) slot Mon Jan 04 15:00 PT: claimed, no YouTube ID yet
- EMPTY SLOTS DAAS-LUXURY: 2 free in next 48 h
- EMPTY SLOTS DAAS-TECH: 2 free in next 48 h
- EMPTY SLOTS DAAS-FINANCE: 2 free in next 48 h
- EMPTY SLOTS DAAS-BUSINESS: 4 free in next 48 h
- EMPTY SLOTS MONEY-SYSTEMS: 4 free in next 48 h
- EMPTY SLOTS DAAS-FACTS: 2 free in next 48 h
- LOW SCRIPTS: 3 unrendered scripts left (< 12)
- METRICS FEED DAAS-BUSINESS: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED DAAS-FACTS: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED DAAS-FINANCE: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED DAAS-LUXURY: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED DAAS-TECH: HTTPError: HTTP Error 503: Service Unavailable
- METRICS FEED MONEY-SYSTEMS: HTTPError: HTTP Error 503: Service Unavailable

## Health
| Channel | Health | Safely scheduled 48 h | At risk | Spare (unscheduled) | Blocked | Next publication | Short of 8 |
|---|---|---|---|---|---|---|---|
| DAAS-LUXURY | AMBER | 2 | 0 | 0 | 1 | Fri Jan 01 15:00 PT | 1 |
| DAAS-TECH | AMBER | 2 | 0 | 0 | 0 | Fri Jan 01 18:00 PT | 1 |
| DAAS-FINANCE | RED | 2 | 0 | 1 | 0 | Fri Jan 01 21:00 PT | 1 |
| DAAS-BUSINESS | RED | 0 | 0 | 0 | 2 | NONE | 5 |
| MONEY-SYSTEMS | RED | 0 | 0 | 0 | 1 | NONE | 5 |
| DAAS-FACTS | RED | 0 | 3 | 0 | 3 | Fri Jan 01 13:00 PT | 1 |

RED: overdue, or nothing booked in 48 h on a working route. AMBER: below target, a free slot, or a booking on a failing route. PAUSED: owner decision.
- Usable unpublished: 34; genuine spares: 1; first active channel runs dry: Fri Jan 01 04:51 PT
- Last 7 days: 31 published (4.4 a day), 8 missed, success 79 %
- Render minutes: OK, 63 of 3000 used (measured Fri Jan 01 04:51 PT), about 1953 projected for the month; counter restarts Sun Jan 31 16:00 PT
- Direct YouTube route: DAAS-LUXURY NOT STARTED, DAAS-TECH NOT STARTED, DAAS-FINANCE NOT STARTED, DAAS-BUSINESS NOT STARTED, MONEY-SYSTEMS NOT STARTED, DAAS-FACTS NOT STARTED

## Channels
| Channel | Published | Scheduled ahead | Publish-ready (target 8) | Covered until | Free slots 48 h | Unrendered scripts (target 4) | Public views (latest feed) |
|---|---|---|---|---|---|---|---|
| DAAS-LUXURY | 34 | 3 | 7 | Sun Jan 03 15:00 PT | 2 | 0 | 2206 |
| DAAS-TECH | 34 | 3 | 7 | Sun Jan 03 18:00 PT | 2 | 0 | 1007 |
| DAAS-FINANCE | 30 | 2 | 7 | Sat Jan 02 21:00 PT | 2 | 0 | 1647 |
| DAAS-BUSINESS | 32 | 0 | 3 | NONE | 4 | 2 | 494 |
| MONEY-SYSTEMS | 34 | 0 | 3 | NONE | 4 | 1 | 207 |
| DAAS-FACTS | 32 | 3 | 7 | Sun Jan 03 13:30 PT | 2 | 0 | 2979 |

## Published in the last 24 h
- Thu Dec 31 15:00 PT DAAS-LUXURY LUX-20261222-004: https://www.youtube.com/watch?v=sa8N9P8sOY4
- Thu Dec 31 18:00 PT DAAS-TECH TEC-20261223-002: https://www.youtube.com/watch?v=WvhFkTssmr0

## Already public (old Buffer failures later posted another way; never re-post)
- MON-20261203-101: https://www.youtube.com/watch?v=5Ucl1AduREk
- FIN-20261207-002: https://www.youtube.com/watch?v=FUGF3tFWAM0
- FAC-20261212-001: https://www.youtube.com/watch?v=KshIBDIavYQ
- BIZ-20261203-101: https://www.youtube.com/watch?v=ynQqg3Ugap8

## Next 24 h
- Fri Jan 01 13:00 PT DAAS-FACTS FAC-20261222-003
- Fri Jan 01 15:00 PT DAAS-LUXURY LUX-20261212-003
- Fri Jan 01 18:00 PT DAAS-TECH TEC-20261212-003
- Fri Jan 01 21:00 PT DAAS-FINANCE FIN-20261222-003

## Cost and revenue
- Spend: no metered service is configured (public repo: Actions minutes free; Buffer/Make existing plans). Monthly ceiling $10.
- Cost ledger: Actions 63 min in 2027-01 (measured 2027-01-01T12:51:38+00:00, resolver cap 3000; $0 billed on a public repo); R2 storage UNKNOWN (not measured); Buffer/Make plan fees UNKNOWN (outside the repo).
- Revenue: UNKNOWN (no monetized channel yet; YPP thresholds in omega-one/MONETIZATION_READINESS.md).
- Public metrics updated: 2027-01-01T06:51:02Z
