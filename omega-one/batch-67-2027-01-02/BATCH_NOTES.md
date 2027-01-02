# Batch 67 (2027-01-02 UTC): 5 original scripts (BIZ 3, TEC 1, MON 1)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2027-01-02 ~08:24 UTC): unrendered scripts 19/24,
`write_scripts` true, `next_script_batch` = DAAS-BUSINESS 3, DAAS-TECH 1, MONEY-SYSTEMS 1 (5). All 5 ship. State: PREPARED_UNREVIEWED.
No metered work, no publishing, `omega-one/policy/` untouched: every spoken figure is copied from a fetched page, 0 computed evidence
entries. Content IDs use the 2027-01-02 date; BIZ and MON continue at 003 because batch 66 used 001-002 of the same date.
`build_batch.py` uses a PER_CHANNEL dict equal to `next_script_batch`.

| Content ID | Title | Words | Hook | Title style | Ending | Mix label |
|---|---|---|---|---|---|---|
| BIZ-20270102-003 | Educational Assistance 2027: Is $5,400 Tax-Free? | 137 | contrast | question | payoff | VARIATION (changed 2027 number; changed: owner-only firms get nothing) |
| BIZ-20270102-004 | Excepted Benefit HRA 2027: $2,250 if Workers Skip Your Plan? | 134 | contrast | question | loop | VARIATION (changed 2027 number; changed: "works the opposite way" twist, no enrolment needed) |
| BIZ-20270102-005 | 401(k) Pay Cap 2027: Only $375,000 of Salary Counts | 134 | question | number | loop | VARIATION (opposite-way format: pay above a line is invisible to the plan) |
| TEC-20270102-001 | Microwave Killing Your Wi-Fi? Both Use 2.4 GHz | 138 | stakes | question | payoff | VARIATION (device number that explains a glitch; changed: two devices sharing one band) |
| MON-20270102-003 | Why Do Banana Prices Barely Move? 32 Cents to 65 Cents | 134 | number | question | loop | VARIATION (two real prices; changed: a famously stable staple with a 1980 price) |

Mix: 0 PROVEN, 5 VARIATION, 0 EXPERIMENT. Business and Money Systems have no proven format of their own, so their borrowed formats are
VARIATION (section 0a); Tech's "why a device number looks wrong" format is varied here (changed: an interference number between two
devices). Sameness is checked on each channel's new scripts plus its most recent earlier scripts (up to 4 per channel): no hook type,
title style, frame or ending blocks. E7 endings: loop 3, payoff 2 (Business: 2 loops, 1 payoff).

## Topics and competitor gaps
- BIZ-003: tax-free employer educational assistance $5,250 (2026) to $5,400 (2027, Kiplinger), indexed after 2026 (IRS FS-2026-10,
  Ogletree); student loans share the cap (IRS example: $2,000 loan leaves $3,250); more-than-5% owners get at most 5% of the year's
  benefits; owner-only firms get none; separate written plan; no carryover. Gap: most clips still say $5,250 and skip the owner limits.
- BIZ-004: excepted benefit HRA $2,200 (2026) to $2,250 (2027) (IRS Rev. Proc. 2026-24, World Insurance); employer must offer a group
  plan but workers need not enroll (HUB); repays dental, vision, COBRA and short-term plan premiums, not individual or Medicare premiums
  (HUB, HealthCare.gov); employer-funded, tax-free; plan years since 2020. Gap: HRA clips cover ICHRA/QSEHRA, rarely the EBHRA figure.
- BIZ-005: 401(a)(17) compensation limit $375,000 (2026 $360,000), 415(c) annual additions $75,000, HCE line $170,000 (ASPPA citing
  Notice 2026-66; PLANSPONSOR for the HCE line). Earlier scripts covered the $25,500 deferral and the Roth catch-up line, not these.
- TEC-001: microwave ovens at 2.45 GHz inside the 2.4 GHz Wi-Fi band (ISPreview, ScienceABC, Gizmodo), 800 W or more (ISPreview),
  shielding leaks (Gizmodo, ScienceABC), bursts during half of each US AC cycle, 8.3 ms (Nassar, Lin and Evans, UT Austin), reach
  roughly a couple of metres (ISPreview); fixes: 5 GHz, another channel, distance. Gap: clips say "microwaves interfere" without numbers.
- MON-003: BLS bananas (FRED APU0000711211) 62 cents (Nov 2024), 65 cents (Nov 2026), series high 67 cents (Sep 2025), 32 cents
  (Jan 1980); BLS Beyond the Numbers: "exceptionally stable", 2004-2014 bananas +24%, lemons +60%. FRED's own caution about average
  prices over time is spoken.

## Sources (all fetched 2027-01-02 UTC, several as stored copies up to a few days old)
- IRS FS-2026-10 (educational assistance FAQs); Ogletree Deakins (2026-04-28); Kiplinger (2026-12-17, updated 2026-12-26).
- IRS Rev. Proc. 2026-24 (PDF); World Insurance (2026-06-04); HUB International (2026-03-27); HealthCare.gov HRA guide.
- ASPPA (2026-11-12, Notice 2026-66); PLANSPONSOR; IRS IR-2026-136.
- Gizmodo (2014-12-03); ISPreview (2021-06-30); ScienceABC (updated 2026-07-02); Nassar, Lin and Evans, UT Austin (ICC 2011 paper).
- FRED APU0000711211 data table (updated 2026-12-10); BLS Beyond the Numbers vol. 3 no. 28 (2014-12-22).
- Not usable this run: Journal of Accountancy HSA article (site refused the fetch); USDA ERS Food Price Outlook (fetch permission not
  answered), so the banana script has no USDA fruit forecast.
- Dropped before scripting: 2027 HSA limits and the 2027 401(k) deferral limit (already covered in earlier batches).
- Left out: the $5,400 figure is Kiplinger's only (the IRS and Ogletree pages give the indexing rule, not the dollar amount), so it is
  attributed to Kiplinger in the narration; ISPreview's survey percentage (its full wording was not read); the key employee line and the
  2026 annual-additions and HCE figures (moved off the narration for length; on screen only where sourced).

## Gates
- `build_batch.py --lint`: 0 problems; editorial-v1 AUTO_PASS for all 5 with no warnings. Fixes during lint: word windows (TEC 139,
  MON 135, BIZ-005 145 and 146), BIZ-004 hook over 20 words, BIZ-005 narration 70 s then 69 s (spoken figures cut),
  PKG_TITLE_NOT_BEST_CANDIDATE (MON), HOOK_TYPE_MONOCULTURE number 7/12 then contrast 7/12, TITLE_STYLE_MONOCULTURE number 9/12
  (hooks and titles varied).
- `python -m cimos_control.editorial_policy evaluate --apply-corrections`: all 5 AUTO_PASS, no corrections for this batch. It also
  rewrote one line in an unrelated older job (batch-18 MON-20261120-003); that change was reverted and is not part of this PR.
- Full test suite: see the PR.
