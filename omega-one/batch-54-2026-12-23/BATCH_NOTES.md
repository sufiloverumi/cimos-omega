# Batch 54 (2026-12-23): 2 original scripts

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`) showed unrendered scripts 22/24 and
next_script_batch BIZ 1, FIN 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan. Content IDs
continue after batch 53 (BIZ-20261223-002, FIN-20261223-001). Every source was fetched in this run (2026-12-23 UTC); every
script figure appears in a fetched page's `supports` note, so no `computed` evidence entries were needed and omega-one/policy/ is
untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| BIZ-20261223-002 | DAAS-BUSINESS | Accountable plan (seasonal: year-end expense reports, new-year payroll setup): without one, reimbursements are wages; three rules (business connection, adequate accounting, return of excess); IRS fixed-date safe harbors 30 / 60 / 120 days; a missed rule means nonaccountable treatment and W-2 box 1 pay; most employees can't deduct unreimbursed expenses since the post-2017 suspension (Business covers meals, mileage, gifts, home office, not reimbursement plans; most videos skip the safe harbors) | contrast stake / payoff ("why") / loop | IRS Pub. 463 (2025) ch. 6; IRS Pub. 5137 (Rev. 10-2022); Rev. Rul. 2003-106 |
| FIN-20261223-001 | DAAS-FINANCE | IRA rollover rule (seasonal: year-end job changes and consolidations): 60 days; since 2015 one rollover between IRAs per 12 months across all IRAs incl. Roth, SEP, SIMPLE; a second is taxable, may face the 10% early withdrawal tax and a 6% yearly excess-contribution tax; transfers, conversions and plan rollovers don't count; 20% withholding on plan payouts paid to you; the IRS can waive the 60 days but not the once-a-year rule (Finance covers limits, RMDs, conversions, not rollovers) | stakes (deadline) / number / loop | IRS rollovers page (reviewed May 31, 2026); IRS Pub. 590-A (taxmap); IRS Announcement 2014-32 |

Batch mix (with each channel's three most recent earlier scripts, as build_batch checks it): no hook type, title style or ending
above half. E7: both scripts end with a content-true loop callback (BIZ: "So write the three rules down, and keep reimbursements
out of taxable wages."; FIN: "So move money directly, and the once-a-year rollover rule never applies."); the previous three
scripts on each channel all ended with a payoff or question. Tier C (FIN): IRS sources, narrator only, spoken "This is
education, not advice.", "Education only" in the description, no guarantees.

Titles: `PKG_TITLE_NOT_BEST_CANDIDATE` picked the BIZ title. First drafts were over the word window (146 / 148) and were cut to
135 / 136. The full test suite then caught "IRA-to-IRA" in the FIN script, which the spoken-form converter leaves unspelled
before a hyphen (the narrator would read "IRA" as a word); it now says "one rollover between IRAs" (137 words).

Left out because no fetched page stated it verbatim: Social Security, Medicare and FUTA named individually for accountable-plan
payments (Pub. 15 section 5 could not be read verbatim; scripts say "not subject to withholding"); Rev. Proc. 2020-46 and the
self-certification waiver details; per diem rates. The smallbiz.irs.gov accountable-plan page could not be fetched (robots).
Pub. 590-A on taxmap is an older edition; it is used only for points the current IRS rollovers page and Announcement 2014-32
do not contradict (direct rollover generally to your advantage; the IRS can't waive the one-rollover-per-year rule).

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no blocking,
warnings or corrections for both (it again proposed a change on the unrelated MON-20261120-003; not committed);
`build_batch.py --check` in sync; full test suite run before commit.
