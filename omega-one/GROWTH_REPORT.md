# OMEGA ONE growth report
Medians, ratios, milestones and verdicts are OMEGA calculations, not YouTube metrics (YouTube API Developer Policies III.E.4.h).
Generated 2026-12-13T00:45:08Z by `cimos_control.growth` (deterministic, from omega-ledger). Correlations from small samples, not proof. Public feed only: 30-day views and retention are UNKNOWN.

## Experiment arms by milestone

### Average percentage viewed (YouTube Analytics)
- **channel**: DAAS-BUSINESS n=28 median=29.98%, DAAS-FACTS n=29 median=27.37%, DAAS-FINANCE n=15 median=53.849999999999994%, DAAS-LUXURY n=19 median=27.63%, DAAS-TECH n=16 median=32.025%, MONEY-SYSTEMS n=17 median=11.35%
- **ending**: loop n=8 median=25.384999999999998%, payoff n=70 median=41.535%, question n=4 median=37.879999999999995%
- **format**: standard n=82 median=40.72%
- **hook_type**: contrast n=14 median=39.06%, number n=13 median=35.8%, question n=45 median=40.4%, stakes n=5 median=61.17%, statement n=5 median=41.04%
- **length**: 130-138w n=82 median=40.72%
- **music**: music n=15 median=35.9%, none n=15 median=38.52%
- **title_style**: bare_label n=44 median=38.480000000000004%, descriptive n=36 median=25.225%, number n=22 median=34.67%, payoff n=10 median=19.28%, question n=12 median=30.35%

### 24 h
- **channel**: DAAS-BUSINESS n=18 median=8.0, DAAS-FACTS n=17 median=31, DAAS-FINANCE n=16 median=11.0, DAAS-LUXURY n=16 median=20.0, DAAS-TECH n=16 median=21.0, MONEY-SYSTEMS n=17 median=0; verdict NO_CLEAR_DIFFERENCE
- **ending**: loop n=12 median=12.0, payoff n=76 median=10.5, question n=12 median=15.0; verdict NO_CLEAR_DIFFERENCE
- **format**: standard n=100 median=11.5; verdict INSUFFICIENT_DATA
- **hook_type**: contrast n=21 median=8, number n=17 median=20, question n=46 median=9.0, stakes n=9 median=2, statement n=7 median=14; verdict NO_CLEAR_DIFFERENCE
- **length**: 130-138w n=99 median=12, >138w n=1 median=0; verdict INSUFFICIENT_DATA
- **music**: music n=23 median=18, none n=23 median=8; verdict WINNER (music)
- **title_style**: bare_label n=40 median=9.0, descriptive n=16 median=20.0, number n=20 median=16.5, payoff n=9 median=16, question n=15 median=8; verdict NO_CLEAR_DIFFERENCE

### 72 h
- **channel**: DAAS-BUSINESS n=14 median=10.5, DAAS-FACTS n=13 median=32, DAAS-FINANCE n=13 median=9, DAAS-LUXURY n=13 median=27, DAAS-TECH n=12 median=21.0, MONEY-SYSTEMS n=13 median=0; verdict NO_CLEAR_DIFFERENCE
- **ending**: loop n=6 median=10.0, payoff n=69 median=12, question n=3 median=8; verdict NO_CLEAR_DIFFERENCE
- **format**: standard n=78 median=11.5; verdict INSUFFICIENT_DATA
- **hook_type**: contrast n=13 median=9, number n=11 median=21, question n=44 median=11.0, stakes n=6 median=4.0, statement n=4 median=21.0; verdict WINNER (number)
- **length**: 130-138w n=77 median=12, >138w n=1 median=0; verdict INSUFFICIENT_DATA
- **music**: music n=10 median=23.5, none n=16 median=9.0; verdict WINNER (music)
- **title_style**: bare_label n=40 median=9.5, descriptive n=14 median=29.0, number n=13 median=20, payoff n=6 median=10.0, question n=5 median=8; verdict NO_CLEAR_DIFFERENCE

### 168 h
- **channel**: DAAS-BUSINESS n=6 median=9.5, DAAS-FACTS n=5 median=11, DAAS-FINANCE n=5 median=9, DAAS-LUXURY n=5 median=15, DAAS-TECH n=5 median=24, MONEY-SYSTEMS n=5 median=0; verdict WINNER (DAAS-TECH)
- **ending**: loop n=2 median=8.5, payoff n=29 median=9; verdict INSUFFICIENT_DATA
- **format**: standard n=31 median=9; verdict INSUFFICIENT_DATA
- **hook_type**: contrast n=2 median=4.0, number n=3 median=24, question n=25 median=9, stakes n=1 median=6; verdict INSUFFICIENT_DATA
- **length**: 130-138w n=30 median=9.0, >138w n=1 median=0; verdict INSUFFICIENT_DATA
- **title_style**: bare_label n=29 median=9, descriptive n=1 median=9, number n=1 median=7; verdict INSUFFICIENT_DATA

## Next-batch guidance

- hook_type=number won at 72 h (median 21 vs 11.0): use it in 2 of 4 scripts per channel, keep 2 exploring other arms
- music=music won at 72 h (median 23.5 vs 9.0): use it in 2 of 4 scripts per channel, keep 2 exploring other arms
- Batch plan (growth.plan_batch, enforced by check_plan): hook_type winner=number slots=['number', 'number', 'stakes', 'contrast']; title_style winner=none slots=['number', 'payoff', 'question', 'descriptive']
- Every batch: no hook type or title style in more than half the batch (lint_batch); no bare-label titles; first sentence is the surprising fact, stake or number, under 20 words; the payoff is delivered in the video

## OMEGA videos (latest public views)

| Published | Channel | Content | Title style | Hook | 24 h | 72 h | 7 d | Latest |
|---|---|---|---|---|---|---|---|---|
| 2026-12-02T18:00 | DAAS-BUSINESS | BIZ-20261120-001 | bare_label | question | 9 | 13 | 15 | 15 |
| 2026-12-02T20:00 | MONEY-SYSTEMS | MON-20261201-001 | bare_label | question | 0 | 4 | 5 | 5 |
| 2026-12-02T21:01 | DAAS-FACTS | FAC-20261120-001 | bare_label | question | 1 | 3 | 3 | 3 |
| 2026-12-02T23:01 | DAAS-LUXURY | LUX-20261120-001 | bare_label | question | 0 | 1 | 1 | 1 |
| 2026-12-03T02:01 | DAAS-TECH | TEC-20261120-001 | bare_label | question | 6 | 6 | 6 | 6 |
| 2026-12-03T05:01 | DAAS-FINANCE | FIN-20261120-003 | bare_label | question | 5 | 5 | UNKNOWN | 5 |
| 2026-12-03T06:00 | DAAS-BUSINESS | BIZ-20261120-002 | bare_label | question | 10 | 12 | UNKNOWN | 11 |
| 2026-12-03T08:01 | MONEY-SYSTEMS | MON-20261201-003 | bare_label | stakes | 5 | 6 | 6 | 6 |
| 2026-12-03T09:02 | DAAS-FACTS | FAC-20261120-002 | descriptive | question | 9 | 9 | 9 | 9 |
| 2026-12-03T11:02 | DAAS-LUXURY | LUX-20261120-002 | bare_label | question | 20 | 23 | 23 | 23 |
| 2026-12-03T14:03 | DAAS-TECH | TEC-20261120-002 | bare_label | question | 9 | 10 | 11 | 11 |
| 2026-12-03T17:04 | DAAS-FINANCE | FIN-20261201-001 | bare_label | question | 10 | 9 | 9 | 9 |
| 2026-12-03T18:04 | DAAS-BUSINESS | BIZ-20261120-003 | bare_label | question | 8 | 11 | 12 | 12 |
| 2026-12-03T20:02 | MONEY-SYSTEMS | MON-20261120-001 | bare_label | question | 2 | 2 | UNKNOWN | 2 |
| 2026-12-03T21:02 | DAAS-FACTS | FAC-20261120-003 | descriptive | statement | 50 | 50 | UNKNOWN | 50 |
| 2026-12-03T23:02 | DAAS-LUXURY | LUX-20261120-003 | bare_label | number | 13 | 14 | 14 | 14 |
| 2026-12-04T02:01 | DAAS-TECH | TEC-20261120-003 | bare_label | question | 15 | 22 | 26 | 26 |
| 2026-12-04T05:00 | DAAS-FINANCE | FIN-20261201-003 | bare_label | question | 10 | 9 | 9 | 9 |
| 2026-12-04T06:01 | DAAS-BUSINESS | BIZ-20261201-001 | bare_label | question | 3 | 6 | 6 | 6 |
| 2026-12-04T08:02 | MONEY-SYSTEMS | MON-20261120-002 | bare_label | question | 0 | 0 | 0 | 0 |
| 2026-12-04T09:02 | DAAS-FACTS | FAC-20261201-001 | bare_label | question | 20 | 39 | 41 | 41 |
| 2026-12-04T11:02 | DAAS-LUXURY | LUX-20261201-001 | bare_label | question | 666 | 684 | UNKNOWN | 684 |
| 2026-12-04T14:03 | DAAS-TECH | TEC-20261201-001 | bare_label | question | 39 | 40 | UNKNOWN | 40 |
| 2026-12-04T17:06 | DAAS-FINANCE | FIN-20261201-004 | number | question | 7 | 7 | 7 | 7 |
| 2026-12-04T18:05 | DAAS-BUSINESS | BIZ-20261201-002 | bare_label | question | 9 | 11 | 11 | 11 |
| 2026-12-04T20:02 | MONEY-SYSTEMS | MON-20261120-003 | bare_label | question | 0 | 0 | 0 | 0 |
| 2026-12-04T21:02 | DAAS-FACTS | FAC-20261201-002 | bare_label | question | 14 | 15 | 15 | 15 |
| 2026-12-04T23:02 | DAAS-LUXURY | LUX-20261201-002 | bare_label | question | 13 | 14 | 15 | 15 |
| 2026-12-05T02:02 | DAAS-TECH | TEC-20261201-002 | bare_label | question | 23 | 23 | 24 | 24 |
| 2026-12-05T05:01 | DAAS-FINANCE | FIN-20261120-001 | bare_label | question | 7 | 9 | 9 | 9 |
| 2026-12-05T06:01 | DAAS-BUSINESS | BIZ-20261201-003 | bare_label | question | 2 | 5 | 5 | 5 |
| 2026-12-05T08:02 | MONEY-SYSTEMS | MON-20261201-002 | bare_label | contrast | 0 | 0 | 0 | 0 |
| 2026-12-05T09:02 | DAAS-FACTS | FAC-20261201-003 | bare_label | question | 12 | 11 | 11 | 11 |
| 2026-12-05T11:02 | DAAS-LUXURY | LUX-20261201-003 | bare_label | number | 18 | 23 | 24 | 24 |
| 2026-12-05T14:03 | DAAS-TECH | TEC-20261201-003 | bare_label | number | 38 | 64 | 64 | 64 |
| 2026-12-05T17:04 | DAAS-FINANCE | FIN-20261120-002 | bare_label | question | 4 | 5 | 5 | 5 |
| 2026-12-05T18:04 | DAAS-BUSINESS | BIZ-20261201-004 | bare_label | contrast | 5 | 8 | 8 | 8 |
| 2026-12-05T20:02 | MONEY-SYSTEMS | MON-20261202-004 | descriptive | question | 0 | 1 | UNKNOWN | 1 |
| 2026-12-05T21:02 | DAAS-FACTS | FAC-20261201-004 | bare_label | statement | 13 | 15 | UNKNOWN | 16 |
| 2026-12-05T23:02 | DAAS-LUXURY | LUX-20261201-004 | descriptive | question | 18 | 18 | UNKNOWN | 18 |
| 2026-12-06T02:02 | DAAS-TECH | TEC-20261201-004 | descriptive | question | 12 | 18 | UNKNOWN | 20 |
| 2026-12-06T05:01 | DAAS-FINANCE | FIN-20261202-004 | descriptive | question | 36 | 40 | UNKNOWN | 40 |
| 2026-12-06T06:01 | DAAS-BUSINESS | BIZ-20261202-001 | bare_label | question | 8 | 9 | UNKNOWN | 9 |
| 2026-12-06T08:01 | MONEY-SYSTEMS | MON-20261201-004 | bare_label | question | 1 | 1 | UNKNOWN | 1 |
| 2026-12-06T09:02 | DAAS-FACTS | FAC-20261202-002 | descriptive | question | 130 | 132 | UNKNOWN | 132 |
| 2026-12-06T11:02 | DAAS-LUXURY | LUX-20261202-002 | descriptive | question | 45 | 58 | UNKNOWN | 59 |
| 2026-12-06T14:02 | DAAS-TECH | TEC-20261202-002 | descriptive | question | 4 | UNKNOWN | UNKNOWN | 4 |
| 2026-12-06T17:05 | DAAS-FINANCE | FIN-20261201-002 | bare_label | question | 7 | 7 | UNKNOWN | 8 |
| 2026-12-06T18:04 | DAAS-BUSINESS | BIZ-20261202-003 | bare_label | question | 11 | 13 | UNKNOWN | 13 |
| 2026-12-06T20:02 | MONEY-SYSTEMS | MON-20261202-001 | number | contrast | 0 | 0 | UNKNOWN | 0 |
| 2026-12-06T21:02 | DAAS-FACTS | FAC-20261202-004 | bare_label | question | 54 | 60 | UNKNOWN | 60 |
| 2026-12-06T23:02 | DAAS-LUXURY | LUX-20261202-003 | descriptive | question | 21 | 31 | UNKNOWN | 31 |
| 2026-12-07T02:02 | DAAS-TECH | TEC-20261202-003 | descriptive | question | 32 | 34 | UNKNOWN | 34 |
| 2026-12-07T05:01 | DAAS-FINANCE | FIN-20261202-001 | descriptive | question | 9 | UNKNOWN | UNKNOWN | 11 |
| 2026-12-07T06:01 | DAAS-BUSINESS | BIZ-20261202-004 | question | contrast | 4 | UNKNOWN | UNKNOWN | 4 |
| 2026-12-07T08:02 | MONEY-SYSTEMS | MON-20261202-002 | number | stakes | 0 | 0 | UNKNOWN | 0 |
| 2026-12-07T09:03 | DAAS-FACTS | FAC-20261202-001 | number | contrast | 37 | 38 | UNKNOWN | 40 |
| 2026-12-07T11:03 | DAAS-LUXURY | LUX-20261202-004 | descriptive | question | 31 | 43 | UNKNOWN | 43 |
| 2026-12-07T14:04 | DAAS-TECH | TEC-20261202-004 | number | number | 33 | 41 | UNKNOWN | 43 |
| 2026-12-07T17:11 | DAAS-FINANCE | FIN-20261202-002 | payoff | contrast | 12 | 12 | UNKNOWN | 12 |
| 2026-12-07T18:05 | DAAS-BUSINESS | BIZ-20261202-002 | number | number | 12 | 13 | UNKNOWN | 14 |
| 2026-12-07T20:03 | MONEY-SYSTEMS | MON-20261202-003 | number | contrast | 0 | UNKNOWN | UNKNOWN | 0 |
| 2026-12-07T21:03 | DAAS-FACTS | FAC-20261202-003 | payoff | contrast | 849 | UNKNOWN | UNKNOWN | 987 |
| 2026-12-07T23:03 | DAAS-LUXURY | LUX-20261202-001 | number | stakes | 67 | 74 | UNKNOWN | 74 |
| 2026-12-08T02:02 | DAAS-TECH | TEC-20261202-001 | descriptive | contrast | 19 | 20 | UNKNOWN | 20 |
| 2026-12-08T05:01 | DAAS-FINANCE | FIN-20261202-003 | number | number | 20 | 20 | UNKNOWN | 20 |
| 2026-12-08T06:01 | DAAS-BUSINESS | BIZ-20261204-002 | number | number | 4 | 6 | UNKNOWN | 6 |
| 2026-12-08T08:02 | MONEY-SYSTEMS | MON-20261204-001 | payoff | stakes | 0 | 0 | UNKNOWN | 0 |
| 2026-12-08T09:02 | DAAS-FACTS | FAC-20261204-002 | payoff | contrast | 31 | 32 | UNKNOWN | 32 |
| 2026-12-08T11:03 | DAAS-LUXURY | LUX-20261204-001 | number | statement | 13 | UNKNOWN | UNKNOWN | 17 |
| 2026-12-08T14:04 | DAAS-TECH | TEC-20261204-001 | question | stakes | UNKNOWN | UNKNOWN | UNKNOWN | 8 |
| 2026-12-08T17:07 | DAAS-FINANCE | FIN-20261204-002 | number | number | 21 | 21 | UNKNOWN | 21 |
| 2026-12-08T18:06 | DAAS-BUSINESS | BIZ-20261204-001 | question | number | 10 | 11 | UNKNOWN | 11 |
| 2026-12-08T20:04 | MONEY-SYSTEMS | MON-20261204-002 | payoff | contrast | 0 | 8 | UNKNOWN | 8 |
| 2026-12-08T21:03 | DAAS-FACTS | FAC-20261204-001 | descriptive | contrast | 9 | 9 | UNKNOWN | 9 |
| 2026-12-08T23:02 | DAAS-LUXURY | LUX-20261204-002 | payoff | statement | 25 | 27 | UNKNOWN | 27 |
| 2026-12-09T02:02 | DAAS-TECH | TEC-20261204-002 | question | contrast | 7 | 7 | UNKNOWN | 7 |
| 2026-12-09T05:01 | DAAS-FINANCE | FIN-20261204-001 | number | number | UNKNOWN | 24 | UNKNOWN | 24 |
| 2026-12-09T06:01 | DAAS-BUSINESS | BIZ-20261205-002 | number | stakes | UNKNOWN | 10 | UNKNOWN | 10 |
| 2026-12-09T08:02 | MONEY-SYSTEMS | MON-20261205-001 | payoff | statement | 0 | 0 | UNKNOWN | 0 |
| 2026-12-09T09:03 | DAAS-FACTS | FAC-20261205-001 | number | number | 48 | 55 | UNKNOWN | 55 |
| 2026-12-09T11:03 | DAAS-LUXURY | LUX-20261205-001 | descriptive | contrast | 21 | 27 | UNKNOWN | 27 |
| 2026-12-09T14:04 | DAAS-TECH | TEC-20261205-001 | question | stakes | 2 | 2 | UNKNOWN | 2 |
| 2026-12-09T17:07 | DAAS-FINANCE | FIN-20261205-002 | question | contrast | 892 | 993 | UNKNOWN | 993 |
| 2026-12-09T18:07 | DAAS-BUSINESS | BIZ-20261205-001 | question | contrast | 8 | 8 | UNKNOWN | 8 |
| 2026-12-09T20:03 | MONEY-SYSTEMS | MON-20261205-002 | number | number | UNKNOWN | UNKNOWN | UNKNOWN | 0 |
| 2026-12-09T21:03 | DAAS-FACTS | FAC-20261205-002 | number | contrast | UNKNOWN | UNKNOWN | UNKNOWN | 71 |
| 2026-12-09T23:02 | DAAS-LUXURY | LUX-20261205-002 | question | number | 20 | UNKNOWN | UNKNOWN | 29 |
| 2026-12-10T02:02 | DAAS-TECH | TEC-20261205-002 | payoff | statement | 46 | UNKNOWN | UNKNOWN | 49 |
| 2026-12-10T05:01 | DAAS-FINANCE | FIN-20261206-001 | number | number | 18 | UNKNOWN | UNKNOWN | 21 |
| 2026-12-10T06:01 | DAAS-BUSINESS | BIZ-20261206-002 | question | contrast | 8 | UNKNOWN | UNKNOWN | 8 |
| 2026-12-10T08:02 | MONEY-SYSTEMS | MON-20261206-001 | question | contrast | 0 | UNKNOWN | UNKNOWN | 0 |
| 2026-12-10T09:03 | DAAS-FACTS | FAC-20261206-001 | question | number | 73 | UNKNOWN | UNKNOWN | 88 |
| 2026-12-10T11:03 | DAAS-LUXURY | LUX-20261206-001 | number | statement | UNKNOWN | UNKNOWN | UNKNOWN | 34 |
| 2026-12-10T14:04 | DAAS-TECH | TEC-20261206-001 | payoff | stakes | UNKNOWN | UNKNOWN | UNKNOWN | 10 |
| 2026-12-10T17:07 | DAAS-FINANCE | FIN-20261206-002 | number | stakes | 15 | UNKNOWN | UNKNOWN | 15 |
| 2026-12-10T18:06 | DAAS-BUSINESS | BIZ-20261206-001 | question | number | 16 | UNKNOWN | UNKNOWN | 17 |
| 2026-12-10T20:04 | MONEY-SYSTEMS | MON-20261206-002 | number | stakes | 0 | UNKNOWN | UNKNOWN | 0 |
| 2026-12-10T21:03 | DAAS-FACTS | FAC-20261206-002 | payoff | contrast | 16 | UNKNOWN | UNKNOWN | 32 |
| 2026-12-10T23:03 | DAAS-LUXURY | LUX-20261206-002 | question | statement | 14 | UNKNOWN | UNKNOWN | 18 |
| 2026-12-11T02:01 | DAAS-TECH | TEC-20261206-002 | number | number | 26 | UNKNOWN | UNKNOWN | 28 |
| 2026-12-11T05:01 | DAAS-FINANCE | FIN-20261207-001 | number | number | 26 | UNKNOWN | UNKNOWN | 26 |
| 2026-12-11T06:01 | DAAS-BUSINESS | BIZ-20261207-001 | question | contrast | 2 | UNKNOWN | UNKNOWN | 2 |
| 2026-12-11T08:03 | MONEY-SYSTEMS | MON-20261207-001 | question | stakes | 0 | UNKNOWN | UNKNOWN | 0 |
| 2026-12-11T09:03 | DAAS-FACTS | FAC-20261207-002 | number | number | 841 | UNKNOWN | UNKNOWN | 842 |
| 2026-12-11T14:05 | DAAS-TECH | TEC-20261207-001 | question | stakes | 36 | UNKNOWN | UNKNOWN | 36 |
| 2026-12-11T18:06 | DAAS-BUSINESS | BIZ-20261207-002 | number | contrast | 4 | UNKNOWN | UNKNOWN | 4 |
| 2026-12-11T20:05 | MONEY-SYSTEMS | MON-20261207-002 | number | number | UNKNOWN | UNKNOWN | UNKNOWN | 0 |
| 2026-12-11T23:03 | DAAS-LUXURY | LUX-20261203-101 | number | number | UNKNOWN | UNKNOWN | UNKNOWN | 69 |
| 2026-12-12T09:03 | DAAS-FACTS | FAC-20261203-101 | payoff | contrast | UNKNOWN | UNKNOWN | UNKNOWN | 19 |
| 2026-12-12T18:05 | DAAS-BUSINESS | BIZ-20261208-101 | question | number | UNKNOWN | UNKNOWN | UNKNOWN | 0 |
