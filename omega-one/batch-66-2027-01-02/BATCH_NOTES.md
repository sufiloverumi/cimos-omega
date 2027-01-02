# Batch 66 (2027-01-02 UTC): 5 original scripts (BIZ 2, MON 2, FAC 1)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2027-01-02 ~01:15 UTC): unrendered scripts 19/24,
`write_scripts` true, `next_script_batch` = DAAS-BUSINESS 2, MONEY-SYSTEMS 2, DAAS-FACTS 1 (5). All 5 ship. State: PREPARED_UNREVIEWED.
No metered work, no publishing, `omega-one/policy/` untouched: every spoken figure is copied from a fetched page, 0 computed evidence
entries. Content IDs use the 2027-01-02 date, numbers 001-002. `build_batch.py` uses a PER_CHANNEL dict equal to `next_script_batch`.

| Content ID | Title | Words | Hook | Title style | Ending | Mix label |
|---|---|---|---|---|---|---|
| BIZ-20270102-001 | FSA Use It or Lose It? The 2027 Carryover Is $700 | 131 | stakes | question | payoff | VARIATION (changed 2027 number for a small firm; changed: myth-busting hook) |
| BIZ-20270102-002 | SIMPLE IRA 2027: $17,500, or $19,100 at Small Firms | 138 | contrast | number | loop | VARIATION (changed 2027 number; changed: two limits split by firm size) |
| MON-20270102-001 | Whole Chicken Got Cheaper: $2.08 to $2.01 a Pound | 130 | contrast | number | payoff | VARIATION (two real prices; changed: a price that fell) |
| MON-20270102-002 | Milk Prices: Why $4.19 a Gallon, Down From $4.31? | 132 | number | question | loop | VARIATION (two real prices; changed: within-year comparison, question title) |
| FAC-20270102-001 | Chickadee Body Temp: Up to 18°F Lower at Night | 137 | contrast | number | payoff | PROVEN (something you can see outside this week) |

Mix: 1 PROVEN, 4 VARIATION, 0 EXPERIMENT (Business and Money Systems have no proven format of their own, so their borrowed formats
are VARIATION per section 0a; this batch has no Finance, Tech or Luxury scripts to carry PROVEN formats). Sameness is checked on each
channel's new scripts plus its most recent earlier scripts (up to 4 per channel): no hook type, title style, frame or ending blocks.
E7 endings: loop 2, payoff 3; each two-script channel has one loop and one payoff.

## Topics and competitor gaps
- BIZ-001: 2027 health FSA limit $3,500 (2026 $3,400) and carryover $700 (2026 $680), Rev. Proc. 2026-35; commuter benefits $350 a
  month. Gap: most clips give the $3,500 limit alone, not the carryover that answers "use it or lose it".
- BIZ-002: SIMPLE IRA 2027 deferral $17,500 (2026 $17,000); $19,100 for firms with 25 or fewer employees (2026 $18,100); 26-100
  employees can use it if the employer contributes more; match up to 3% or 2% nonelective. Gap: most clips skip the $19,100 limit.
- MON-001: BLS whole chicken (FRED APU0000706111) $2.08 (Nov 2024), $2.04 (Nov 2025), $2.01 (Nov 2026), high $2.09 (Jun 2025);
  USDA ERS: broiler production +2.8% projected for 2026, poultry index +1.4% year over year. Gap: grocery clips chase rising prices.
- MON-002: BLS whole milk (FRED APU0000709112) $4.31 (Jul 2026), $4.10 (Oct 2026), $4.19 (Nov 2026); USDA ERS: more milk from a bigger
  herd and more milk per cow, farm-level milk -4.8% and retail dairy -0.3% forecast for 2026, retail dairy +1.1% year over year.
- FAC-001: chickadee body temperature may fall 10-18°F on cold nights (Herb Wilson, Colby College); fluffed feathers make hundreds of
  air pockets (Audubon); more trapped air, warmer bird (Peter Marra, Smithsonian); feet near 30°F with countercurrent blood flow
  (Bernd Heinrich, All About Birds); small birds may shiver all night; chickadees huddle at night.

## Sources (all fetched 2027-01-02 UTC, several as stored copies up to a few days old)
- Mercer; Lockton; Paylocity (2027 health FSA limits).
- Kiplinger; ASPPA (IRS Notice 2026-66); IRS SIMPLE IRA contribution limits page (2026 figures and employer rules); TIKR.
- FRED APU0000706111 (data table and series page); USDA ERS Food Price Outlook summary findings; USDA ERS LDP-M-390 (December 2026).
- FRED APU0000709112 (series page); USDA ERS Food Price Outlook summary findings.
- Colby College (Herb Wilson); Audubon; Smithsonian; All About Birds (Cornell Lab); U.S. Fish and Wildlife Service.
- Not usable this run: the FRED milk data table (fetch permission not answered), so the milk script compares July and November 2026
  only, with no two-year prices.
- Left out: NFP's dependent-care and "$100 more" figures (read only from a truncated page's summary); the LDP-M-390 broiler price
  projections (in the unread part of a truncated PDF); any claim that more broiler production caused lower chicken prices (no fetched
  page says so); chickadee fat figures (no fetched page gives one); the QSEHRA 2026 family figure (sources disagree: $13,100 vs $13,150).

## Gates
- `build_batch.py --lint`: 0 problems; editorial-v1 AUTO_PASS for all 5 with no warnings. Fixes during lint: word windows (MON-001 128,
  FAC-001 142, BIZ-002 140), BIZ-002 narration 74 s and hook over 20 words (spoken figures cut, 2026 and catch-up amounts moved to
  screen), HOOK_TYPE_MONOCULTURE number 8/12 and TITLE_STYLE_MONOCULTURE number 7/12 (three hooks and two titles changed),
  PKG_TITLE_NOT_BEST_CANDIDATE (BIZ-001 ships the question title), TITLE_NO_VIRAL_HOOK_EARLY (FAC-001), and E7 endings rebalanced.
- `python -m cimos_control.editorial_policy evaluate --apply-corrections`: all 5 AUTO_PASS, no corrections for this batch. It also
  rewrote one line in an unrelated older job (batch-18 MON-20261120-003); that change was reverted and is not part of this PR.
- Full test suite: see the PR.
