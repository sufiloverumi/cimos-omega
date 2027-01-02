# Batch 68 (2027-01-02 UTC): 2 original scripts (BIZ 1, FIN 1)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2027-01-02 ~12:43 UTC): unrendered scripts 22/24,
`write_scripts` true, `next_script_batch` = DAAS-BUSINESS 1, DAAS-FINANCE 1 (2). Both ship. State: PREPARED_UNREVIEWED.
No metered work, no publishing, `omega-one/policy/` untouched: every spoken figure is copied from a fetched page, 0 computed evidence
entries. BIZ continues at 006 (batches 66-67 used 001-005 of the same date). `build_batch.py` uses a PER_CHANNEL dict equal to
`next_script_batch`.

| Content ID | Title | Words | Hook | Title style / frame | Ending | Mix label |
|---|---|---|---|---|---|---|
| BIZ-20270102-006 | Dependent Care FSA Limit Raise Isn't Automatic | 138 | number | descriptive / contrast | payoff | VARIATION (changed number; changed: the raise needs a plan amendment) |
| FIN-20270102-001 | 2027 Tax Brackets: Does a Raise Push All Your Pay Up? | 133 | statement | question / curiosity | loop | VARIATION (new-year IRS figures; changed: myth-busting marginal-rate hook) |

Sameness window (new scripts plus each channel's 3 most recent): hooks number 4/8, titles number 4/8, frames curiosity 4/8; nothing
over half. E7 endings: Business payoff (recent BIZ: 2 loops, 1 payoff), Finance loop.

## Topics and competitor gaps
- BIZ-006: dependent care FSA (section 129) cap $5,000 to $7,500 ($2,500 to $3,750 married filing separately) from 2026 tax years,
  the first raise since 1986 apart from the pandemic year (SHRM, NLR, Polsinelli, HUB); 50% increase (SHRM); optional, employers must
  amend plan documents (Polsinelli, NLR); not indexed for inflation (SHRM); children under 13 so parents can work (HUB); 55% average
  benefits test (SHRM, NLR). Gap: clips quote $7,500 and skip that it is optional and not indexed.
- FIN-001: 2027 brackets (IRS IR-2026-133 / Rev. Proc. 2026-35; KPMG; Surgent CPE): single 10% to $12,800, 12% above, 22% above
  $52,025, 37% above $661,375 ($793,650 joint, description only), top rate remains 37% (KPMG), returns filed in 2028 (IRS, KPMG);
  lower rates still apply below each threshold (Surgent). Gap: bracket clips list numbers or explain marginal rates, rarely both with
  2027 figures. Spoken disclaimer and "Education only" present.

## Sources (all fetched 2027-01-02 UTC, some as stored copies up to a day old)
- SHRM (Kathryn Mayer, 2025-07-16); National Law Review / Hill Ward Henderson (2025-09-24); Polsinelli (2025-12-09); HUB International
  (2025-09-18).
- IRS IR-2026-133 (2026-11-05); KPMG TaxNewsFlash (2026-11-05); Surgent CPE (2026-12-21).
- Left out: the 2027 standard deduction (already a Finance title, FIN-20261208-004; the duplicate audit flagged it), head-of-household
  brackets (not on the fetched pages), any 2026 bracket thresholds (not on the fetched pages), the dependent care credit interaction and
  the owner 25% rule (not on the fetched pages).

## Gates
- `build_batch.py --lint`: 0 problems; editorial-v1 AUTO_PASS for both with no warnings. Fixes during lint: word windows (BIZ 144,
  FIN 149 then 125), TOPIC_COVERED_BY FIN-20261208-004 (standard deduction removed), FIGURE_UNVERIFIED "one dollar" (hook reworded),
  NARRATION_TOO_LONG 78 s, HOOK/TITLE_STYLE monoculture number 5/8, TITLE_FRAME curiosity 5/8, PKG_TITLE_NOT_BEST_CANDIDATE,
  TITLE_NO_VIRAL_HOOK.
- `python -m cimos_control.editorial_policy evaluate --apply-corrections`: both AUTO_PASS, no corrections. It again rewrote the
  unrelated batch-18 MON-20261120-003; reverted, not part of this PR.
- Full test suite: see the PR.
