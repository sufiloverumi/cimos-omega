# Batch 65 (2027-01-01): 8 original scripts (BIZ 2, MON 2, FAC 1, FIN 1, TEC 1, LUX 1)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2027-01-01 ~20:25 UTC): unrendered scripts 16/24,
`write_scripts` true, `next_script_batch` = DAAS-BUSINESS 2, MONEY-SYSTEMS 2, DAAS-FACTS 1, DAAS-FINANCE 1, DAAS-TECH 1, DAAS-LUXURY 1
(8). All 8 ship. State: PREPARED_UNREVIEWED. No metered work, no publishing, `omega-one/policy/` untouched: every spoken figure is
copied from a fetched page, 0 computed evidence entries. Content IDs use the 2027-01-01 date with numbers 005-006 (001-004 are batches
63 and 64, written the same day). `build_batch.py` uses a PER_CHANNEL dict equal to `next_script_batch`.

| Content ID | Title | Words | Hook | Title style / frame | Ending | Mix label |
|---|---|---|---|---|---|---|
| BIZ-20270101-005 | IRS Mileage Rate 2027: 76.5 Cents, Up From 72.5 | 138 | number | number / number | payoff | VARIATION (changed 2027 number that saves a small firm; changed: a per-mile deduction) |
| BIZ-20270101-006 | California FUTA 2026: $147 per Worker, Not $42 | 132 | contrast | number / contrast | loop | VARIATION (changed number that costs a small firm; changed: a state-specific surcharge) |
| MON-20270101-005 | Ground Beef Prices: Why $6.76 a Pound Now? | 134 | number | question / curiosity | payoff | VARIATION (two real prices; changed: question title with the cause as payoff) |
| MON-20270101-006 | Electricity Prices: 17.6 Cents Then, 19.4 Cents Now | 132 | number | number / number | loop | VARIATION (two real prices; changed: a utility rate) |
| FAC-20270101-005 | Why Is It So Quiet After Snow? Even 1 Inch Absorbs Sound | 133 | number | question / curiosity | payoff | PROVEN (something you can notice outside this week) |
| FIN-20270101-005 | EITC 2027: Up to $8,496 for Families With 3 Kids | 132 | number | number / number | loop | PROVEN (new-year official limit, number in title) |
| TEC-20270101-005 | iPhone 24MP vs 48MP: Turn On Resolution Control | 134 | number | number / contrast | loop | PROVEN (why a device number looks wrong) |
| LUX-20270101-005 | Watch Seconds Hand: It Ticks 8 Times a Second | 136 | number | number / number | payoff | PROVEN (how a watch measure works) |

Mix: 4 PROVEN, 4 VARIATION, 0 EXPERIMENT (Business and Money Systems have no proven format of their own, so their borrowed formats are
VARIATION per section 0a; the other four channels each get one PROVEN script). Sameness is checked on each channel's new scripts plus
its most recent earlier scripts (up to 4 per channel): no hook type, title style, frame or ending blocks. E7 endings: loop 4, payoff 4;
each two-script channel has one loop and one payoff. Every follow line is different.

## Topics and competitor gaps
- BIZ-005: IRS business standard mileage rate 76.5 cents from Jan 1, 2027 (Notice 2027-2; 72.5 Jan-Jun 2026, 76 from July 2026);
  36 cents is depreciation (KPMG); owned car must use the standard rate in its first year to keep the choice. Gap: most clips give the
  rate alone. Differs from BIZ-20261206-001 (2026 rate, method choice): the dedupe check passes.
- BIZ-006: California FUTA credit reduction 1.5% for 2026 (credit 3.9%, net 2.1%): $147 per worker vs $42, +$105; only state; due
  February 1, 2027. Gap: payroll-vendor alerts only, few Shorts with the $42 vs $147 contrast.
- MON-005: BLS ground beef (FRED APU0000703112) $5.63 (Nov 2024), $6.54 (Nov 2025), $6.76 (Nov 2026), high $6.92 (Aug 2026); USDA:
  cattle inventory down a seventh straight year to 86.2 million head, beef production -4% in 2025.
- MON-006: BLS electricity per kWh (FRED APU000072610) 17.6 cents (Nov 2024), 18.9 (Nov 2025), 19.4 (Nov 2026), peak 19.8 (Jun 2026);
  EIA residential 18.64 cents in Oct 2026, +3.8%; Utility Dive (EIA): Henry Hub gas +88.5% in Nov 2025.
- FAC-005: fresh snow is porous and absorbs sound (0.5-0.9 on a 0-1 scale, David Herrin, University of Kentucky; about 0.9, Corjan
  Buma, CBC); even an inch helps; melted and refrozen snow reflects sound. Gap: most clips stop at "snow absorbs sound".
- FIN-005: EITC 2027 maximum $8,496 with three or more children, up from $8,231 (IRS IR-2026-133); $685 with no children (Kiplinger).
- TEC-005: iPhone 15 line saves 24MP by default from a 48MP sensor (pixel binning); Resolution Control in Settings > Camera > Formats;
  48MP only at 1x; about 10MB per 48MP JPEG. Gap: few clips explain why 24MP is the default.
- LUX-005: 28,800 vph = 8 ticks a second (4 Hz); quartz once a second; 36,000 vph (Zenith El Primero) = 10 ticks; high beat resists
  disturbance but brings more wear and a lower power reserve.

## Sources (all fetched 2027-01-01 UTC, several as stored copies up to a few days old)
- IRS IR-2026-155; KPMG (Notice 2027-2); IRS IR-2025-128.
- EY Tax News 2026-2476; PayrollOrg; California EDD; Paylocity.
- FRED APU0000703112 (data table and graph); USDA 2026 Livestock and Poultry Outlook; USDA ERS Amber Waves (March 2025); Scripps News.
- FRED APU000072610 (data table and graph); EIA Electricity Monthly Update (End Use); Utility Dive.
- AccuWeather; CBC Quirks and Quarks; Louisville Public Media; Fox Weather.
- IRS IR-2026-133; IRS inflation-adjusted items by tax year; Kiplinger EITC 2026-2027.
- DPReview; Popular Science; TechRadar.
- Bob's Watches; Fratello; The 1916 Company.
- Not usable this run: bls.gov average-price table and irs.gov Rev. Proc. 2026-35 PDF (fetch permission not answered); the Apple
  Discussions resolution guide (redirected off-host).
- Left out: Kiplinger's 2027 EITC one- and two-child figures from the narration (single secondary source whose 3+ row is internally
  inconsistent; they appear only on screen beside the IRS top figure); "data center demand" for electricity (no fetched page says it);
  Night mode/macro/flash exact resolution (DPReview says 12MP, Popular Science 24MP, so the script says only "lower the resolution");
  all computed percentages (beef and electricity year-over-year), because recording them would mean editing
  `omega-one/policy/editorial_evidence.json`.

## Gates
- `build_batch.py --lint`: 0 problems; editorial-v1 AUTO_PASS for all 8 with no warnings. Fixes during lint: word windows (MON-006 124
  and 141, MON-005 125, FAC-005 140, TEC-005 145, LUX-005 128 and 140, BIZ-005 139), FIN-005 narration 68 s (one-/two-child figures moved
  to screen only), duplicate topics (BIZ-005 vs "IRS Mileage Rate 2026: Standard Rate or Actual Costs?"; LUX-005 vs "Mechanical watch
  power reserve"; wording changed), Tier C regulator/.gov source for both Money Systems scripts (USDA and EIA added),
  TITLE_FRAME_MONOCULTURE curiosity 14/24 (four titles moved to number/contrast), PKG_TITLE_NOT_BEST_CANDIDATE (candidate lists
  trimmed), TITLE_NO_VIRAL_HOOK_EARLY (TEC title).
- `python -m cimos_control.editorial_policy evaluate --apply-corrections`: all 8 AUTO_PASS, no corrections for this batch. It also
  rewrote one line in an unrelated older job (batch-18 MON-20261120-003); that change was reverted and is not part of this PR.
- Full test suite: see the PR.
