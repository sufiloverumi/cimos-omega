# Batch 52 (2026-12-23): 2 original scripts

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`) showed unrendered scripts 22/24 and
next_script_batch TEC 1, BIZ 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan. Content IDs
start at 20261223-001. Every source was fetched in this run (2026-12-23 UTC); every script figure appears in a fetched page's
`supports` note, so no `computed` evidence entries were needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| TEC-20261223-001 | DAAS-TECH | FTC-Chairman impersonation (research queue 2026-12-22): callers posing as Chairman Andrew Ferguson ask people to mail money in a shoebox; call/text about a fraudulent charge or a pop-up first; the FTC's "never" rules (withdraw, mail, courier, arrest threats); impostor scams top reported fraud category for years (most coverage repeats the warning without the FTC's three "never" rules) | contrast / payoff / payoff | FTC consumer alert (Dec. 17, 2026); FTC press release (Oct. 29, 2026); FTC Impersonators alert listing |
| BIZ-20261223-001 | DAAS-BUSINESS | Form 941 for Q4 2026: due Feb 1, 2027 (Pub. 509), or Feb 10 only if deposits were timely, proper and in full; what the return reports; depositing is not filing; under $2,500 can be paid with a timely return (most deadline lists give one date only) | contrast / question / loop | IRS Pub. 509 (2027); Instructions for Form 941 (Rev. March 2026); IRS Topic 758; IRS employment tax due dates |

Batch mix (with each channel's three most recent earlier scripts, as build_batch checks it): no hook type, title style or
ending above half. E7: BIZ ends with a loop callback ("So deposit on time, and February 10 becomes your Form 941 date."); TEC
ends with a payoff. Follow lines are specific and distinct.

Titles: `PKG_TITLE_NOT_BEST_CANDIDATE` picked the shipped titles for both scripts (both accurate). First drafts were over the
word window (156 / 148) and were cut to 137 / 134; the BIZ closing bars visual was given two items.

Left out because no fetched page stated it as a fact for this scam: dollar losses specific to Chairman impersonation; email,
social-media or deepfake contact routes. Left out for BIZ: the weekday of Jan 31, 2027 (not stated in Pub. 509; the script says
only that the 2027 calendar lists February 1), Form 944 eligibility and deposit-schedule details beyond the one fetched sentence.
The fetched Form 941 instructions are Rev. March 2026 (used for Q2-Q4 2026).

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no blocking,
warnings or corrections for both (it again proposed a change on the unrelated MON-20261120-003; not committed);
`build_batch.py --check` in sync; full test suite run before commit.
