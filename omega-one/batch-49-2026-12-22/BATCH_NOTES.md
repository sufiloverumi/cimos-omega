# Batch 49 (2026-12-22): 12 original scripts

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`) showed unrendered scripts 2/24 and
next_script_batch MON 2, FAC 2, LUX 2, TEC 2, FIN 2, BIZ 2 (script_priority order). `build_batch.py` uses PER_CHANNEL equal
to that plan. Every source was fetched in this run (2026-12-22 UTC); every script figure appears in a fetched page's
`supports` note, so no `computed` evidence entries were needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| MON-20261222-001 | MONEY-SYSTEMS | PMI removal: request at 80% of original value, automatic at 78% on schedule, midpoint backstop; extra payments don't advance the 78% date (most explainers blur the two thresholds) | number (E-MON1 "80% vs 78%") / number / payoff | HelpWithMyBank.gov (OCC); CFPB Bulletin 2015-03 |
| MON-20261222-002 | MONEY-SYSTEMS | Canceled debt tax: $1,000 settled for $400 = $600 canceled; 1099-C; gift/bankruptcy/insolvency exceptions; main-home exclusion ended after 2025 (settlement ads skip the tax) | number / payoff / loop | IRS Pub 4681; IRS Topics 431, 432 |
| FAC-20261222-001 | DAAS-FACTS | December 23 supermoon: 221,667 miles, closest since January 2018, 84 miles farther than 2018, 14%/30% vs smallest full Moon, none closer until 2028 | number / number / payoff | National Geographic; BBC Sky at Night; EarthSky |
| FAC-20261222-002 | DAAS-FACTS | Why stars twinkle but planets don't: temperature layers bend a pinpoint's light; planet disks average out; planets twinkle near the horizon | contrast / descriptive / loop | EarthSky; Hong Kong Observatory; UW-Madison |
| LUX-20261222-001 | DAAS-LUXURY | Haute couture as a legal French label: 13 houses, since 1945, renewed yearly, 20 staff, 25 looks, Paris in January and July; 106 houses (1946) to 19 (1967) | number / number / payoff | AFP via FashionUnited; Library of Congress; France.fr |
| LUX-20261222-002 | DAAS-LUXURY | Tequila under US law (27 CFR 5.148): at least 51% agave, up to 49% other sugars, proof limits, made in Mexico; 2006 bulk-bottling agreement | contrast / question / loop | eCFR 27 CFR 5.148; TTB Trade in Tequila Agreement |
| TEC-20261222-001 | DAAS-TECH | Holiday job scams: FTC-reported losses $90M to $501M (2020-2024), fake seasonal ads, reply-YES texts, fake checks, task scams; never pay to get paid | stakes / payoff / payoff | FTC Job Scams; FTC alert (Apr 30, 2026); Denver7; Security Boulevard |
| TEC-20261222-002 | DAAS-TECH | Voice-cloning family emergency scams (FTC Nov 18, 2026): secrecy, payment red flags, hang up and call back on a known number | stakes / payoff / loop | FTC alerts (Nov 18, 2026; Mar 20, 2023) |
| FIN-20261222-001 | DAAS-FINANCE | Charitable deduction without itemizing from tax year 2026: $1,000 / $2,000 joint, cash only, no DAFs or supporting orgs, $250 acknowledgment (T21 priority 1) | contrast / number / loop | IRS IR-2026-135; IRS Topic 506; Kiplinger |
| FIN-20261222-002 | DAAS-FINANCE | IRA limit 2027 stays $7,500 (+$1,100 at 50+) while 401(k) rises to $25,500; Roth phase-outs $158,000-$173,000 and $250,000-$260,000 (T21 priorities 2-3) | contrast / question / question | IRS IR-2026-136; Journal of Accountancy |
| BIZ-20261222-001 | DAAS-BUSINESS | 1099-NEC threshold $2,000 for payments after Dec 31, 2025 (was $600), indexed after 2026; per-contractor total ($2,400 example); royalties $10, attorney proceeds $600 | number / number / loop | Federal Register REG-113229-25; IRS 2026 1099-MISC/NEC instructions; NATP |
| BIZ-20261222-002 | DAAS-BUSINESS | FIRE retired (last day Nov 19, 2026); IRIS required from Jan 1, 2027 incl. corrections; FIRE TCC invalid; free portal 100 returns; e-file at 10 returns | statement / number / payoff | IRS FIRE page; IRS IR-2026-99; IRS 2026 1099 instructions |

Batch mix: hooks number 5, contrast 4, stakes 2, statement 1; titles number 6, payoff 3, question 2, descriptive 1;
endings loop 6, payoff 5, question 1. E7: each channel has exactly one loop ending. Finance scripts carry the spoken
"This is education, not advice." and "Education only" in the description; Finance and Money Systems use a narrator only.

Titles: `PKG_TITLE_NOT_BEST_CANDIDATE` picked the shipped title for MON-001, FAC-001, LUX-002 and BIZ-002 (each accurate).
For MON-002 two number-style candidates outscored the payoff title; they were reworded rather than shipped, because a
seventh number title would have made the batch a title monoculture (7/12).

Time-sensitive: FAC-20261222-001 states the December 23 date in the present tense; if it has not published by
December 24 it should be reviewed before publication.

Left out because no fetched page stated it: the "100% agave" label rule and bottling-at-origin for 100% agave tequila
(not in 27 CFR 5.148 or the TTB page as fetched); the $600 Form 1099-C filing threshold (only in an unverified summary of
Pub 4681); the 2027 date that 1099-NEC is due (Feb 1, 2027 is an inference from the weekend rule, so the script states
the rule, not the date); hours per couture gown and the house count from a primary ministry list; any voice-clone audio
length (only reader comments gave one); a family code word (not FTC advice on the pages read). The NPR voice-clone page
refused automated fetch and was not used.

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no
blocking, warnings or corrections for all 12 (it again proposed a change on the unrelated MON-20261120-003; not
committed); `build_batch.py --check` in sync; full test suite run before commit.
