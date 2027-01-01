# Batch 63 (2027-01-01): 11 original scripts (BIZ 1, MON 2, FAC 2, FIN 2, LUX 2, TEC 2)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2027-01-01 12:39 UTC): unrendered scripts 5/24,
`write_scripts` true, `next_script_batch` = 2 per channel (12). One Business script was dropped (below), so 11 ship. State:
PREPARED_UNREVIEWED. No metered work, no publishing, `omega-one/policy/` untouched: every figure is copied from a fetched page,
0 computed evidence entries.

| Content ID | Title | Words | Hook | Title style | Ending | Mix label |
|---|---|---|---|---|---|---|
| BIZ-20270101-001 | Connecticut Paid Sick Leave: Never Too Small to Comply | 132 | contrast | payoff | payoff | VARIATION (changed 2027 rule for a small firm; changed: state law, not a federal figure) |
| MON-20270101-001 | Medicare Part D Cap 2027: $2,400, Up From $2,100 | 134 | number | number | loop | VARIATION (two real prices + one calculation; changed: a yearly cap) |
| MON-20270101-002 | Eggs $2.86 to $2.30: Why Your Grocery Bill Still Rose | 133 | contrast | number | payoff | VARIATION (two real prices; changed: same item a year apart vs items rising) |
| FAC-20270101-001 | Wolf Moon 2027: The Year's Closest Full Moon Is January 22 | 135 | number | number | loop | PROVEN (dated sky event) |
| FAC-20270101-002 | Why Does Snow Squeak Below 14 Degrees? Crushed Crystals | 133 | contrast | question | payoff | PROVEN (something you can hear outside this week) |
| FIN-20270101-001 | Estate Tax Exemption 2027: $15.48 Million per Person | 137 | number | number | loop | PROVEN (new-year official limit, number in title) |
| FIN-20270101-002 | Social Security Earnings Limit 2027: $25,560 Before Cuts | 133 | stakes | number | payoff | PROVEN (new-year official limit, number in title) |
| LUX-20270101-001 | Water Resistant Watch Warning: The Rating Isn't a Dive Depth | 138 | stakes | payoff | loop | PROVEN (how a watch measure works) |
| LUX-20270101-002 | Diamond Color Scale: The Hidden Reason the Top Grade Is D | 138 | statement | payoff | payoff | PROVEN (how a gem measure works) |
| TEC-20270101-001 | 100 Mbps Internet but 12.5 MB/s Downloads? Here's Why | 132 | contrast | question | loop | PROVEN (why a device number looks wrong) |
| TEC-20270101-002 | Power Bank Capacity: Why Your Phone Never Gets It All | 135 | stakes | payoff | payoff | PROVEN (why a device number looks wrong) |

Mix: 8 PROVEN, 3 VARIATION, 0 EXPERIMENT (Business and Money Systems have no proven format of their own, so their borrowed formats
are VARIATION per section 0a). Batch spread: hooks contrast 4, number 3, stakes 3, statement 1; titles number 5, payoff 4,
question 2; endings payoff 6, loop 5. Every follow line is different.

## Dropped
- BIZ (IRS 2027 mileage rate, 76.5 cents): duplicate audit `TOPIC_COVERED_BY BIZ-20261206-001` (the 2026 mileage video). Dropped
  rather than reworded. A replacement (FY2027 federal per diem) was researched but its sources cover federal employees only, with
  no small-business tie on any fetched page, so it was not written. Business still needs 3 scripts; the next run continues.

## Topics and competitor gaps
- BIZ-001: Connecticut paid sick leave covers employers with 1+ employee from Jan 1, 2027 (1 h per 30 h, 40 h cap, day-120 use,
  no documentation demand, 3-year records). Gap: few Shorts show the one-employee threshold with accrual and cap.
- MON-001: Part D out-of-pocket cap $2,100 -> $2,400, deductible max $615 -> $700, payment plan. Different topic from the Part B video.
- MON-002: BLS average prices Nov 2025 -> Nov 2026: eggs $2.86 -> $2.30 (-19.5%), milk +4.8%, bread +4.7%, beef +3.4%; food at home +3.1%.
- FAC-001: Jan 22 Wolf Moon, closest full Moon of 2027, first of two full supermoons (Feb 20). Backlog item (section 7, 2026-12-29).
- FAC-002: snow squeaks below about 14 F (-10 C); the leading explanation is stated as a hypothesis, as the sources do.
- FIN-001: 2027 estate and gift exemption $15.48M (from $15M), annual exclusion $20,000, non-citizen spouse $201,000. New topic
  (FIN-20261205-002 covered only the 2026 annual exclusion).
- FIN-002: 2027 earnings test $25,560 / $67,920, $1 per $2 / $3, worked example $32,000 -> $3,220 (stated by Moneywise).
- LUX-001: water resistance ratings are dry, static lab classes, not dive depths; ISO 6425 125%; yearly gasket test.
- LUX-002: GIA D-to-Z color scale (1953) starts at D to avoid confusion with older A/B/C systems.
- TEC-001: Mbps vs MB/s, divide by 8 (100 Mbps = 12.5 MB/s; 1,000 Mbps = 125 MB/s).
- TEC-002: 10,000 mAh at 3.7 V = 37 Wh = 7,400 mAh max at 5 V; converter losses 10-15%; real 6,000-6,500 mAh (Anker).

## Sources (all fetched 2027-01-01 UTC, several as stored copies up to a few days old)
- IRS IR-2026-133 (Rev. Proc. 2026-35); Morgan Lewis; Buchanan Ingersoll & Rooney; Kiplinger (gift tax 2027).
- SSA Office of the Chief Actuary rtea and rtdet; Moneywise; SuperMoney.
- Kiplinger (Medicare 2027); Medical Daily; Optum; CMS CY 2027 Rate Announcement PDF (indexing sentence only: the PDF's Part D
  table was not read verbatim, so its supports note cites no figure).
- BLS average retail prices table; BLS The Economics Daily (Nov 2026 CPI); Purdue PAER.
- HRMorning; Littler; SHRM (Connecticut paid sick leave).
- Star Walk (January full Moon; 2027 calendar); EarthSky.
- CIMSS (University of Wisconsin); MPR News; Scientific American; Live Science.
- BroadbandNow; TechTarget; HighSpeedInternet.com. Anker blog; Android Authority.
- Time+Tide; Timex; Gulf News; SJX Watches. GIA 4Cs; GIA; Gems & Gemology.
- Not usable: fdic.gov national rates (fetch permission not answered; the savings-rate topic was dropped), federalregister.gov
  per diem notice (client error), Anker support article (empty body), UGREEN blog (client error).
- Left out: Kiplinger's "$75 more" Part D deductible line (the page's own figures give $85; neither is spoken); the 2008 D-vs-E price
  gap (dated); the Dec 2026 vs Nov 2026 FDIC savings-rate conflict.

## Gates
- `build_batch.py --lint`: 0 problems. Fixes during lint: word windows (155, 153, 153, 150, 146, 145, 145, 141, 140 -> 130-138;
  123, 129 -> 133-134), FIN-002 narration 73 s -> 66 s, titles over 60 characters, best-candidate titles, a title without a viral
  hook, unsupported power words, a duplicate topic (dropped), and a $30.96M figure only stated as $30,960,000 (line removed).
- Batch mix (task rule, stricter than lint): loop endings 6/11 and number titles 7/11 were cut to 5/11 each.
- `editorial_policy evaluate --apply-corrections`: all eleven AUTO_PASS, no warnings, no corrections. As in earlier batches the command
  re-applied an "Education only." correction to MON-20261120-003; that change is outside this batch and was not committed.
- Full test suite: 1205 passed.

## E7 endings
- Facts: FAC-001 loops (January 22, closest full Moon of 2027); FAC-002 ends on the payoff.
- Finance: FIN-001 loops ($15.48 million exemption); FIN-002 ends on the action.
- Luxury: LUX-001 loops (30-meter watch, not in the pool); LUX-002 ends on the payoff.
- Tech: TEC-001 loops (100 megabit plan doing its job); TEC-002 ends on the action.
- Money Systems: MON-001 loops (drug cap rises $300); MON-002 ends on the action.
- Business: BIZ-001 ends on the action (its only script this batch).
