# Batch 59 (2026-12-25): 3 original scripts (FAC 1, LUX 1, TEC 1)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2026-12-25 UTC): unrendered scripts 20/24
(target 16), `write_scripts` true, `next_script_batch` = {DAAS-FACTS: 1, DAAS-LUXURY: 1, DAAS-TECH: 1}. State of every job:
PREPARED_UNREVIEWED. No metered work, no publishing, `omega-one/policy/` untouched (every figure is copied from a fetched page;
0 computed evidence entries).

| Content ID | Title | Words | Hook | Title style | Ending |
|---|---|---|---|---|---|
| FAC-20261225-001 | New Year Takes 25 Hours: Kiritimati Celebrates First | 138 | contrast (25 hours in word 12) | number | loop |
| LUX-20261225-001 | Prosecco vs Glera: The 2009 Grape Name Switch | 138 | number (2009 in word 2) | number | payoff |
| TEC-20261225-001 | Robot Toy App Penalty: Kids' Location Shared, FTC Says | 137 | statement (stake in first 8 words) | payoff | loop |

TEC ships a non-digit title on purpose: three number titles plus the per-channel upload window formed a TITLE_STYLE monoculture
(7/12) on the first lint.

## Topics and competitor gaps
- FAC New Year first place: New Year's Eve is in 6 days; Facts covered why New Year is January 1 and the Times Square ball, never
  where it starts. Gap: "first country" lists skip the date-line move that put Kiritimati first.
- LUX Prosecco: sparkling-wine week; Luxury covered Champagne several times, never Prosecco. Gap: Prosecco-vs-Champagne taste tests
  skip the 2009 Glera rename and the place behind the name.
- TEC smart-toy privacy: connected toys unwrapped this week; Tech never covered kids' toys or COPPA. Gap: toy reviews cover features,
  rarely the companion app's permissions or SDKs. Stated as FTC allegations; Apitor did not admit or deny.

## Sources (all fetched 2026-12-25 UTC)
- New Year: National Geographic; timeanddate.com (Kiribati zones; International Date Line); R. H. van Gent, Utrecht University.
  Sources conflict on the skipped date (31 Dec 1994 vs 1 Jan 1995) and on the pre-1995 gap (23 vs 24 hours): the script says
  "at the turn of 1995 ... skipped a whole day" and "about a day ahead". The 25-hour span is National Geographic's (Paul Eggert).
  Left out: the 1,000 km line shift (Wikipedia only), "26 hours" (no fetched page states it). Wikipedia was read but dropped
  (editorial WEAK_SOURCE_PRESENT).
- Prosecco: Commission Regulation (EC) No 1166/2009; Prosecco PDO product specification (UK GI register translation); Consorzio
  Prosecco DOC; Decanter (10 July 2009). Left out: the village 150 km from the vineyards, 30-day tank minimum and 600 million
  bottles (Wikipedia only); the 85% figure (rosé only in the specification).
- Apitor: FTC press release (3 Sept 2025); U.S. DOJ (30 Sept 2025); CyberScoop. CyberScoop says Apitor "agreed to pay" $500,000;
  FTC and DOJ say the penalty is suspended for inability to pay. The script follows FTC/DOJ.

## Gates
- `build_batch.py --lint`: 0 problems (job_spec, content package, duplicate audit, word window, editorial AUTO_PASS with no
  warnings, growth lint with the per-channel upload window, plan check). Fixes during lint: all three trimmed into 130-138;
  Wikipedia sources replaced; LUX title to the scorer's best accurate candidate; TEC title non-digit (monoculture).
- `editorial_policy evaluate --apply-corrections`: all three AUTO_PASS, no warnings, no corrections. The command again re-applied
  an "Education only." correction to the older MON-20261120-003; that change is outside this batch and was not committed.

## E7 endings
2 loops of 3: FAC-20261225-001 (25 hours / Kiritimati callback) and TEC-20261225-001 (robot toy app / precise location callback).
LUX ends on a payoff (check DOC or DOCG).
