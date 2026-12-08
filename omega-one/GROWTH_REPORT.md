# OMEGA ONE growth report
Medians, ratios, milestones and verdicts are OMEGA calculations, not YouTube metrics (YouTube API Developer Policies III.E.4.h).
Generated 2026-12-08T12:38:09Z by `cimos_control.growth` (deterministic, from omega-ledger). Correlations from small samples, not proof. Public feed only: 30-day views and retention are UNKNOWN.

## Experiment arms by milestone

### Average percentage viewed (YouTube Analytics)
- **channel**: DAAS-BUSINESS n=20 median=23.025%, DAAS-FACTS n=21 median=23.27%, DAAS-FINANCE n=7 median=42.53%, DAAS-LUXURY n=11 median=32.74%, DAAS-TECH n=8 median=15.07%, MONEY-SYSTEMS n=16 median=27.384999999999998%
- **ending**: loop n=2 median=0.0%, payoff n=38 median=41.05%
- **format**: standard n=40 median=40.72%
- **hook_type**: contrast n=1 median=60.79%, number n=3 median=28.720000000000002%, question n=33 median=40.4%, stakes n=1 median=109.81%, statement n=2 median=28.08%
- **length**: 130-138w n=40 median=40.72%
- **title_style**: bare_label n=40 median=32.1%, descriptive n=25 median=22.89%, number n=10 median=6.324999999999999%, payoff n=5 median=14.580000000000002%, question n=3 median=75.88%

### 24 h
- **channel**: DAAS-BUSINESS n=10 median=8.0, DAAS-FACTS n=10 median=17.0, DAAS-FINANCE n=9 median=7, DAAS-LUXURY n=9 median=18, DAAS-TECH n=9 median=15, MONEY-SYSTEMS n=10 median=0.0; verdict NO_CLEAR_DIFFERENCE
- **ending**: loop n=2 median=6.0, payoff n=55 median=9; verdict INSUFFICIENT_DATA
- **format**: standard n=57 median=9; verdict INSUFFICIENT_DATA
- **hook_type**: contrast n=5 median=4, number n=3 median=18, question n=45 median=9, stakes n=2 median=2.5, statement n=2 median=31.5; verdict WINNER (question)
- **length**: 130-138w n=56 median=9.0, >138w n=1 median=0; verdict INSUFFICIENT_DATA
- **music**: music n=2 median=18.5, none n=2 median=2.0; verdict INSUFFICIENT_DATA
- **title_style**: bare_label n=40 median=9.0, descriptive n=12 median=19.5, number n=4 median=3.5, question n=1 median=4; verdict WINNER (descriptive)

### 72 h
- **channel**: DAAS-BUSINESS n=6 median=11.0, DAAS-FACTS n=6 median=13.0, DAAS-FINANCE n=5 median=9, DAAS-LUXURY n=5 median=14, DAAS-TECH n=5 median=22, MONEY-SYSTEMS n=6 median=1.0; verdict WINNER (DAAS-TECH)
- **ending**: loop n=2 median=8.0, payoff n=31 median=9; verdict INSUFFICIENT_DATA
- **format**: standard n=33 median=9; verdict INSUFFICIENT_DATA
- **hook_type**: contrast n=1 median=0, number n=1 median=14, question n=29 median=9, stakes n=1 median=6, statement n=1 median=50; verdict INSUFFICIENT_DATA
- **length**: 130-138w n=32 median=9.5, >138w n=1 median=0; verdict INSUFFICIENT_DATA
- **title_style**: bare_label n=30 median=9.5, descriptive n=2 median=29.5, number n=1 median=7; verdict INSUFFICIENT_DATA

### 168 h
- no video has reached this milestone inside the measurement window yet

## Next-batch guidance

- title_style=descriptive won at 24 h (median 19.5 vs 9.0): use it in 2 of 4 scripts per channel, keep 2 exploring other arms
- hook_type=question won at 24 h (median 9 vs 4): use it in 2 of 4 scripts per channel, keep 2 exploring other arms
- Batch plan (growth.plan_batch, enforced by check_plan): hook_type winner=question slots=['question', 'question', 'number', 'stakes']; title_style winner=descriptive slots=['descriptive', 'descriptive', 'number', 'payoff']
- Every batch: no hook type or title style in more than half the batch (lint_batch); no bare-label titles; first sentence is the surprising fact, stake or number, under 20 words; the payoff is delivered in the video

## OMEGA videos (latest public views)

| Published | Channel | Content | Title style | Hook | 24 h | 72 h | 7 d | Latest |
|---|---|---|---|---|---|---|---|---|
| 2026-12-02T18:00 | DAAS-BUSINESS | BIZ-20261120-001 | bare_label | question | 9 | 13 | UNKNOWN | 15 |
| 2026-12-02T20:00 | MONEY-SYSTEMS | MON-20261201-001 | bare_label | question | 0 | 4 | UNKNOWN | 4 |
| 2026-12-02T21:01 | DAAS-FACTS | FAC-20261120-001 | bare_label | question | 1 | 3 | UNKNOWN | 3 |
| 2026-12-02T23:01 | DAAS-LUXURY | LUX-20261120-001 | bare_label | question | 0 | 1 | UNKNOWN | 1 |
| 2026-12-03T02:01 | DAAS-TECH | TEC-20261120-001 | bare_label | question | 6 | 6 | UNKNOWN | 6 |
| 2026-12-03T05:01 | DAAS-FINANCE | FIN-20261120-003 | bare_label | question | 5 | 5 | UNKNOWN | 5 |
| 2026-12-03T06:00 | DAAS-BUSINESS | BIZ-20261120-002 | bare_label | question | 10 | 12 | UNKNOWN | 11 |
| 2026-12-03T08:01 | MONEY-SYSTEMS | MON-20261201-003 | bare_label | stakes | 5 | 6 | UNKNOWN | 6 |
| 2026-12-03T09:02 | DAAS-FACTS | FAC-20261120-002 | descriptive | question | 9 | 9 | UNKNOWN | 9 |
| 2026-12-03T11:02 | DAAS-LUXURY | LUX-20261120-002 | bare_label | question | 20 | 23 | UNKNOWN | 23 |
| 2026-12-03T14:03 | DAAS-TECH | TEC-20261120-002 | bare_label | question | 9 | 10 | UNKNOWN | 11 |
| 2026-12-03T17:04 | DAAS-FINANCE | FIN-20261201-001 | bare_label | question | 10 | 9 | UNKNOWN | 9 |
| 2026-12-03T18:04 | DAAS-BUSINESS | BIZ-20261120-003 | bare_label | question | 8 | 11 | UNKNOWN | 11 |
| 2026-12-03T20:02 | MONEY-SYSTEMS | MON-20261120-001 | bare_label | question | 2 | 2 | UNKNOWN | 2 |
| 2026-12-03T21:02 | DAAS-FACTS | FAC-20261120-003 | descriptive | statement | 50 | 50 | UNKNOWN | 50 |
| 2026-12-03T23:02 | DAAS-LUXURY | LUX-20261120-003 | bare_label | number | 13 | 14 | UNKNOWN | 14 |
| 2026-12-04T02:01 | DAAS-TECH | TEC-20261120-003 | bare_label | question | 15 | 22 | UNKNOWN | 24 |
| 2026-12-04T05:00 | DAAS-FINANCE | FIN-20261201-003 | bare_label | question | 10 | 9 | UNKNOWN | 9 |
| 2026-12-04T06:01 | DAAS-BUSINESS | BIZ-20261201-001 | bare_label | question | 3 | 6 | UNKNOWN | 6 |
| 2026-12-04T08:02 | MONEY-SYSTEMS | MON-20261120-002 | bare_label | question | 0 | 0 | UNKNOWN | 0 |
| 2026-12-04T09:02 | DAAS-FACTS | FAC-20261201-001 | bare_label | question | 20 | 39 | UNKNOWN | 41 |
| 2026-12-04T11:02 | DAAS-LUXURY | LUX-20261201-001 | bare_label | question | 666 | 684 | UNKNOWN | 684 |
| 2026-12-04T14:03 | DAAS-TECH | TEC-20261201-001 | bare_label | question | 39 | 40 | UNKNOWN | 40 |
| 2026-12-04T17:06 | DAAS-FINANCE | FIN-20261201-004 | number | question | 7 | 7 | UNKNOWN | 7 |
| 2026-12-04T18:05 | DAAS-BUSINESS | BIZ-20261201-002 | bare_label | question | 9 | 11 | UNKNOWN | 11 |
| 2026-12-04T20:02 | MONEY-SYSTEMS | MON-20261120-003 | bare_label | question | 0 | 0 | UNKNOWN | 0 |
| 2026-12-04T21:02 | DAAS-FACTS | FAC-20261201-002 | bare_label | question | 14 | 15 | UNKNOWN | 15 |
| 2026-12-04T23:02 | DAAS-LUXURY | LUX-20261201-002 | bare_label | question | 13 | 14 | UNKNOWN | 15 |
| 2026-12-05T02:02 | DAAS-TECH | TEC-20261201-002 | bare_label | question | 23 | 23 | UNKNOWN | 23 |
| 2026-12-05T05:01 | DAAS-FINANCE | FIN-20261120-001 | bare_label | question | 7 | 9 | UNKNOWN | 9 |
| 2026-12-05T06:01 | DAAS-BUSINESS | BIZ-20261201-003 | bare_label | question | 2 | 5 | UNKNOWN | 5 |
| 2026-12-05T08:02 | MONEY-SYSTEMS | MON-20261201-002 | bare_label | contrast | 0 | 0 | UNKNOWN | 0 |
| 2026-12-05T09:02 | DAAS-FACTS | FAC-20261201-003 | bare_label | question | 12 | 11 | UNKNOWN | 11 |
| 2026-12-05T11:02 | DAAS-LUXURY | LUX-20261201-003 | bare_label | number | 18 | UNKNOWN | UNKNOWN | 23 |
| 2026-12-05T14:03 | DAAS-TECH | TEC-20261201-003 | bare_label | number | 38 | UNKNOWN | UNKNOWN | 64 |
| 2026-12-05T17:04 | DAAS-FINANCE | FIN-20261120-002 | bare_label | question | 4 | UNKNOWN | UNKNOWN | 5 |
| 2026-12-05T18:04 | DAAS-BUSINESS | BIZ-20261201-004 | bare_label | contrast | 5 | UNKNOWN | UNKNOWN | 8 |
| 2026-12-05T20:02 | MONEY-SYSTEMS | MON-20261202-004 | descriptive | question | 0 | UNKNOWN | UNKNOWN | 1 |
| 2026-12-05T21:02 | DAAS-FACTS | FAC-20261201-004 | bare_label | statement | 13 | UNKNOWN | UNKNOWN | 15 |
| 2026-12-05T23:02 | DAAS-LUXURY | LUX-20261201-004 | descriptive | question | 18 | UNKNOWN | UNKNOWN | 18 |
| 2026-12-06T02:02 | DAAS-TECH | TEC-20261201-004 | descriptive | question | 12 | UNKNOWN | UNKNOWN | 16 |
| 2026-12-06T05:01 | DAAS-FINANCE | FIN-20261202-004 | descriptive | question | 36 | UNKNOWN | UNKNOWN | 40 |
| 2026-12-06T06:01 | DAAS-BUSINESS | BIZ-20261202-001 | bare_label | question | 8 | UNKNOWN | UNKNOWN | 9 |
| 2026-12-06T08:01 | MONEY-SYSTEMS | MON-20261201-004 | bare_label | question | 1 | UNKNOWN | UNKNOWN | 1 |
| 2026-12-06T09:02 | DAAS-FACTS | FAC-20261202-002 | descriptive | question | 130 | UNKNOWN | UNKNOWN | 132 |
| 2026-12-06T11:02 | DAAS-LUXURY | LUX-20261202-002 | descriptive | question | 45 | UNKNOWN | UNKNOWN | 53 |
| 2026-12-06T14:02 | DAAS-TECH | TEC-20261202-002 | descriptive | question | 4 | UNKNOWN | UNKNOWN | 4 |
| 2026-12-06T17:05 | DAAS-FINANCE | FIN-20261201-002 | bare_label | question | 7 | UNKNOWN | UNKNOWN | 5 |
| 2026-12-06T18:04 | DAAS-BUSINESS | BIZ-20261202-003 | bare_label | question | 11 | UNKNOWN | UNKNOWN | 13 |
| 2026-12-06T20:02 | MONEY-SYSTEMS | MON-20261202-001 | number | contrast | 0 | UNKNOWN | UNKNOWN | 0 |
| 2026-12-06T21:02 | DAAS-FACTS | FAC-20261202-004 | bare_label | question | 54 | UNKNOWN | UNKNOWN | 58 |
| 2026-12-06T23:02 | DAAS-LUXURY | LUX-20261202-003 | descriptive | question | 21 | UNKNOWN | UNKNOWN | 21 |
| 2026-12-07T02:02 | DAAS-TECH | TEC-20261202-003 | descriptive | question | 32 | UNKNOWN | UNKNOWN | 32 |
| 2026-12-07T05:01 | DAAS-FINANCE | FIN-20261202-001 | descriptive | question | 9 | UNKNOWN | UNKNOWN | 10 |
| 2026-12-07T06:01 | DAAS-BUSINESS | BIZ-20261202-004 | question | contrast | 4 | UNKNOWN | UNKNOWN | 4 |
| 2026-12-07T08:02 | MONEY-SYSTEMS | MON-20261202-002 | number | stakes | 0 | UNKNOWN | UNKNOWN | 0 |
| 2026-12-07T09:03 | DAAS-FACTS | FAC-20261202-001 | number | contrast | 37 | UNKNOWN | UNKNOWN | 37 |
| 2026-12-07T11:03 | DAAS-LUXURY | LUX-20261202-004 | descriptive | question | UNKNOWN | UNKNOWN | UNKNOWN | 31 |
| 2026-12-07T14:04 | DAAS-TECH | TEC-20261202-004 | number | number | UNKNOWN | UNKNOWN | UNKNOWN | 33 |
| 2026-12-07T17:11 | DAAS-FINANCE | FIN-20261202-002 | payoff | contrast | UNKNOWN | UNKNOWN | UNKNOWN | 12 |
| 2026-12-07T18:05 | DAAS-BUSINESS | BIZ-20261202-002 | number | number | UNKNOWN | UNKNOWN | UNKNOWN | 10 |
| 2026-12-07T20:03 | MONEY-SYSTEMS | MON-20261202-003 | number | contrast | UNKNOWN | UNKNOWN | UNKNOWN | 0 |
| 2026-12-07T21:03 | DAAS-FACTS | FAC-20261202-003 | payoff | contrast | UNKNOWN | UNKNOWN | UNKNOWN | 855 |
| 2026-12-07T23:03 | DAAS-LUXURY | LUX-20261202-001 | number | stakes | UNKNOWN | UNKNOWN | UNKNOWN | 35 |
| 2026-12-08T02:02 | DAAS-TECH | TEC-20261202-001 | descriptive | contrast | UNKNOWN | UNKNOWN | UNKNOWN | 16 |
| 2026-12-08T05:01 | DAAS-FINANCE | FIN-20261202-003 | number | number | UNKNOWN | UNKNOWN | UNKNOWN | 14 |
| 2026-12-08T06:01 | DAAS-BUSINESS | BIZ-20261204-002 | number | number | UNKNOWN | UNKNOWN | UNKNOWN | 3 |
| 2026-12-08T08:02 | MONEY-SYSTEMS | MON-20261204-001 | payoff | stakes | UNKNOWN | UNKNOWN | UNKNOWN | 0 |
| 2026-12-08T09:02 | DAAS-FACTS | FAC-20261204-002 | payoff | contrast | UNKNOWN | UNKNOWN | UNKNOWN | 0 |
