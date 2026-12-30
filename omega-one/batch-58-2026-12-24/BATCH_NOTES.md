# Batch 58 (2026-12-24): 4 original scripts (LUX 3, TEC 1)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2026-12-24 20:24 UTC): unrendered scripts 19/24
(target 16), `write_scripts` true, `next_script_batch` = {DAAS-LUXURY: 3, DAAS-TECH: 1}. State of every job: PREPARED_UNREVIEWED.
No metered work, no publishing, `omega-one/policy/` untouched (every figure is copied from a fetched page; 0 computed evidence entries).

| Content ID | Title | Words | Hook | Title style | Ending |
|---|---|---|---|---|---|
| LUX-20261224-002 | Kona Coffee Blend Can Be 90% Other Beans | 138 | number (90 percent in word 7) | number | payoff |
| LUX-20261224-003 | Is Your Manuka Honey Real? New Zealand's Five-Marker Test | 134 | contrast ("isn't manuka") | question | payoff |
| LUX-20261224-004 | Why Saffron Costs Up to Five Thousand Dollars a Pound | 133 | stakes (cost in word 5) | descriptive | loop |
| TEC-20261224-001 | NIST Password Rules: Never Force a Scheduled Change | 136 | contrast ("never force") | payoff | loop |

Only one new title carries a digit: the upload window (3 new LUX + LUX-20261224-001; 1 new TEC + TEC-20261223-002..004) already
held 3 number titles of 4, so a second digit title would form a TITLE_STYLE monoculture (5/8).

## Topics and competitor gaps
- LUX Kona: coffee gifts this week; Luxury has covered Champagne, balsamic and Parmigiano label rules, never coffee. Gap: farm tours
  and taste tests skip the 10% blend floor, the 2024 front-label percentage and the 51% rule from July 1, 2027.
- LUX manuka: Luxury has never covered honey. Gap: most videos repeat UMF/MGO marketing numbers and skip the government's five-marker
  export definition and the monofloral 400 mg/kg line.
- LUX saffron: Luxury has covered caviar, wagyu and balsamic, never a spice. Gap: recipes dominate; price explainers rarely pair the
  three-threads-per-flower bottleneck with the dawn hand harvest.
- TEC NIST passwords: New Year account resets next week; Tech covered passkeys and authenticator apps, never NIST's password rules.
  Gap: most password videos still recommend symbol mixes and regular changes, the opposite of the NIST text.

## Sources (all fetched 2026-12-24 UTC)
- Kona: Hawaii Dept. of Agriculture and Biosecurity paper (2025); HB 2298 CD1 text (Hawaii Legislature); Hawaii Tribune-Herald
  (2024-07-01). Left out: penalties (no fetched page states an amount), Kona-district production (only statewide figures are given),
  the enacted Act number for HB 2298 (the DAB paper names Act 198, the bill text was read as CD1). The hdoa.hawaii.gov labeling page
  redirected and was not read.
- Manuka: MPI manuka page; MPI science definition (July 2018); MPI release (11 April 2017). Left out: the date the export rules took
  effect (not stated on the pages read; only "finalised December 2017"), UMF/MGO grades, any fraud volume figure.
- Saffron: HowStuffWorks; Tasting Table; Reader's Digest. The sources conflict on flowers per pound (170,000 vs 75,000) and labour
  hours (up to 40 vs 370-470): the script says "up to 170,000 flowers" (covers both) and states no labour hours. Gold is stated as
  "at times" worth more (RD: historical periods; Tasting Table: pound for pound). A JSTOR Daily link was truncated and not read.
- NIST: NIST SP 800-63B-4 authenticators page (normative SHALL/SHOULD text, section 3.1.1); Kaspersky (2024-11-06); Dark Reading
  (2024-09-25, describes the second public draft). The script follows the NIST page only; no publication date is stated because no
  fetched page gives the final date.

## Gates
- `build_batch.py --lint`: 0 problems (job_spec, content package, duplicate audit, word window, editorial AUTO_PASS with no
  warnings, growth lint with the per-channel upload window, plan check). Fixes during lint: all four scripts trimmed into the
  130-138 window; LUX saffron and TEC titles changed to the packaging scorer's best accurate candidate.
- `editorial_policy evaluate --apply-corrections`: all four AUTO_PASS, no warnings, no corrections. The command again re-applied an
  "Education only." correction to the older MON-20261120-003; that change is outside this batch and was not committed.

## E7 endings
2 loops of 4: LUX-20261224-004 (saffron, price callback) and TEC-20261224-001 (scheduled-change callback). The two others end on a
payoff. LUX window: 1 loop of 4 new-or-recent (plus the loops in LUX-20261222-101 and LUX-20261223-001 just before it).
