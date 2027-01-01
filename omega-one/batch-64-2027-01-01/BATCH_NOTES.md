# Batch 64 (2027-01-01): 12 original scripts (BIZ 2, MON 2, FAC 2, FIN 2, LUX 2, TEC 2)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2027-01-01): unrendered scripts 11/24,
`write_scripts` true, `next_script_batch` = 2 per channel (12). All 12 ship. State: PREPARED_UNREVIEWED. No metered work, no
publishing, `omega-one/policy/` untouched: every spoken figure is copied from a fetched page, 0 computed evidence entries.
Content IDs use the 2027-01-01 date with numbers 003-004 (001-002 are batch 63, written the same day).

| Content ID | Title | Words | Hook | Title style | Ending | Mix label |
|---|---|---|---|---|---|---|
| BIZ-20270101-003 | Commuter Benefits 2027: Can You Give $350 a Month Tax-Free? | 132 | number | question | payoff | VARIATION (changed 2027 number that saves a small firm; changed: a fringe-benefit limit) |
| BIZ-20270101-004 | Under 50 Employees? QSEHRA Pays Up to $13,550 Tax-Free | 137 | stakes | question | loop | VARIATION (changed 2027 number; changed: a health benefit) |
| MON-20270101-003 | Coffee Prices: $6.32 in 2024, $9.33 Now | 134 | number | number | loop | VARIATION (two real prices; changed: a two-year span, price rose and held) |
| MON-20270101-004 | Gas Prices: $3.23 Last November, $3.95 This November | 134 | number | number | payoff | VARIATION (two real prices; changed: fuel, with a record month) |
| FAC-20270101-003 | Mars Opposition 2027: Why Will Mars Look So Small? | 130 | contrast | question | payoff | PROVEN (dated sky event) |
| FAC-20270101-004 | Why Do Icicles Have Ripples? One Centimeter Apart | 136 | number | question | loop | PROVEN (something you can see outside this week) |
| FIN-20270101-003 | Child Tax Credit 2027: $2,300 per Child, Up $100 | 135 | number | number | payoff | PROVEN (new-year official limit, number in title) |
| FIN-20270101-004 | 0% Capital Gains 2027: Up to $102,100 for Couples | 133 | stakes | number | loop | PROVEN (new-year official limit, number in title) |
| LUX-20270101-003 | Diamond Clarity: Why Most Jewelers Never See Flawless | 136 | contrast | payoff | loop | PROVEN (how a gem measure works) |
| LUX-20270101-004 | Watch Jewels: Are the 17 Rubies in Your Watch for Show? | 136 | contrast | question | payoff | PROVEN (how a watch measure works) |
| TEC-20270101-003 | 4K TV Resolution: It's 3,840 Pixels Wide, Not 4,000 | 132 | contrast | number | loop | PROVEN (why a device number looks wrong) |
| TEC-20270101-004 | How Wide Is a 65 Inch TV? Only About 56.7 Inches | 138 | contrast | question | payoff | PROVEN (why a device number looks wrong) |

Mix: 8 PROVEN, 4 VARIATION, 0 EXPERIMENT (Business and Money Systems have no proven format of their own, so their borrowed formats
are VARIATION per section 0a). Batch spread: hooks number 5, contrast 5, stakes 2; titles question 6, number 5, payoff 1; endings
loop 6, payoff 6. Every follow line is different.

## Topics and competitor gaps
- BIZ-003: 2027 qualified parking and transit limits $350 a month each (from $340), health FSA $3,500, carryover $700. Gap: vendor
  tables, few small-firm Shorts.
- BIZ-004: QSEHRA 2027 $6,700 self-only / $13,550 family (from $6,450 / $13,100); fewer than 50 FTEs; tax-free. Gap: vendor copy only.
- MON-003: BLS ground coffee $6.32/lb (2024 average) vs $9.33 (Nov 2026); 2025 $8.18 (+29.4%); Nov 2026 +0.8% year over year.
- MON-004: BLS regular gasoline $3.23 (Nov 2025) vs $3.95 (Nov 2026), +22.3%; AAA November record $3.82; EIA Dec 28 $3.32.
- FAC-003: Mars opposition Feb 19, 2027, aphelic: ~101 million km, 13.8", 54% of maximum size, magnitude -1.2, in Leo.
- FAC-004: icicle ripples ~1 cm apart regardless of thickness or temperature; Ogawa and Furukawa (2002); UvA salt finding (2023).
- FIN-003: child tax credit 2027 $2,300 (refundable $1,800), Rev. Proc. 2026-35 s.3.05; SSN rule; phase-out $200,000 / $400,000.
- FIN-004: 0% long-term capital gains to $102,100 joint / $51,050 single (Rev. Proc. 2026-35 s.3.03); rates unchanged.
- LUX-003: GIA clarity scale, 11 grades under 10x; flawless exceptionally rare; most store diamonds VS and SI.
- LUX-004: watch jewels are bearings; typical 17, FH minimum fifteen; synthetic ruby; more jewels not necessarily better.
- TEC-003: consumer 4K is 3,840 x 2,160, cinema DCI 4K is 4,096 x 2,160; four times the pixels of 1080p.
- TEC-004: TV size is the diagonal without bezel; 65-inch about 56.7 x 32 in; 55-inch 48 x 27; 75-inch 65.4 x 36.8.

## Sources (all fetched 2027-01-01 UTC, several as stored copies up to a few days old)
- Mercer; PayrollOrg; Lockton; U.S. DOT TSB 2027-02; PeopleKeep.
- US Inflation Calculator (BLS coffee series); FRED APU0000717311; BLS average retail food and energy prices; EIA Gasoline and
  Diesel Fuel Update; AAA; StockAnalysis.
- Sky at Night; Naked Eye Planets; ALPO; Royal Museums Greenwich; EarthSky. Physics Today; Science News; University of Amsterdam; arXiv.
- IRS Rev. Proc. 2026-35 (PDF); Kiplinger (child tax credit 2027, child tax credit FAQ, capital gains 2027); NBC; SuperMoney; TS CPA.
- GIA 4Cs clarity; GIA; GIA 4Cs blog. FH Swiss watch federation; Fratello; Bob's Watches.
- TechRadar; Tom's Hardware; Samsung. Best Buy Canada (two pages); Inch Calculator; Hisense.
- Not usable: en.wikipedia.org 4K and diamond clarity pages (fetch permission not answered); EIA electricity table (server error).
- Left out: Wikipedia jewel-bearing facts (friction coefficients, 1704 patent, 1902 Verneuil), because editorial-v1 flags Wikipedia as a
  weak source; the 2027 child-tax-credit age wording (Kiplinger and NBC disagree); the 2027 standard deduction (duplicate of
  FIN-20261208-004); all computed figures (coffee +48%, fuel cost per fill-up, pixel totals), because recording them would mean
  editing `omega-one/policy/editorial_evidence.json`.

## Gates
- `build_batch.py --lint`: 0 problems. Fixes during lint: word windows (BIZ-004 127, FIN-003 125, FIN-004 123, TEC-003 127, FAC-004
  139, LUX-004 141), narration length (BIZ-004 69 s, FIN-004 73 s, FIN-003 67 s), duplicate topic (standard deduction line removed from
  FIN-004), unsupported power words (never, always), best-candidate titles, TITLE_STYLE_MONOCULTURE number 17/24 (six titles moved to
  question style), one unverified figure ("two years").
- Batch mix (task rule): loop endings 9/12 were cut to 6/12.
- `editorial_policy evaluate --apply-corrections`: all twelve AUTO_PASS, no warnings, no corrections. As in earlier batches the command
  re-applied an "Education only." correction to MON-20261120-003; that change is outside this batch and was not committed.
- Full test suite: 1205 passed (after installing the missing test dependency `cairocffi` in the runner).

## E7 endings
- Business: BIZ-004 loops ($6,700 per worker, tax-free); BIZ-003 ends on the action.
- Money Systems: MON-003 loops ($6.32 to $9.33, holding); MON-004 ends on the action.
- Facts: FAC-004 loops (one-centimeter ruler); FAC-003 ends on the payoff.
- Finance: FIN-004 loops ($102,100 at 0%); FIN-003 ends on the action.
- Luxury: LUX-003 loops (the top grade few jewelers hold); LUX-004 ends on the action.
- Tech: TEC-003 loops (3,840 pixels, working as labeled); TEC-004 ends on the action.
