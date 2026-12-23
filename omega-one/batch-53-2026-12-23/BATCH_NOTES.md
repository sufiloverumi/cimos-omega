# Batch 53 (2026-12-23): 3 original scripts

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`) showed unrendered scripts 21/24 and
next_script_batch TEC 2, MON 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan. Content IDs
continue after batch 52 (TEC-20261223-002/-003, MON-20261223-001). Every source was fetched in this run (2026-12-23 UTC); every
script figure appears in a fetched page's `supports` note, so no `computed` evidence entries were needed and omega-one/policy/ is
untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| TEC-20261223-002 | DAAS-TECH | Klarna buyer protection (research queue 2026-12-22): $16 million FTC settlement; FTC alleges "always included" protection excluded services and event purchases (concert tickets, flights, accommodations) and One-Time Card purchases, buried in nested menus; order bars misleading refund and dispute-rights claims. Stated as FTC allegations; no admission (most coverage gives the $16 million without the excluded categories) | number stake / payoff / payoff | FTC press release (Dec. 15, 2026); FTC consumer alert (Dec. 16, 2026) |
| TEC-20261223-003 | DAAS-TECH | iPhone trade-in after the holidays (seasonal): Apple's warning that hand-deleting items while signed in removes them from iCloud and all devices; back up, unpair Watch, AppleCare, sign out, Erase All Content and Settings, eSIM profile; erasing turns off Find My and Activation Lock; FTC's SIM/SD and trusted-device steps; Android sign-out affects trade-in eligibility (most videos say "just factory reset") | mistake warning / why / loop | Apple Support 109511 (HT201351); FTC consumer alert (Jan. 2025); FTC phone data article |
| MON-20261223-001 | MONEY-SYSTEMS | Mortgage rate lock: typically 30, 45 or 60 days; extension may be expensive and isn't shown on the Loan Estimate (check top of page 1 for lock and length); a locked rate can still change with loan amount, credit score, verified income or appraisal changes; missing the lock can lose rate and points; get it in writing (MON covers points, PMI, escrow, DTI, ARM caps, Loan Estimate timing, not rate locks) | three-number / explained / payoff | CFPB Ask CFPB (rate lock, reviewed Nov. 20, 2026); Federal Reserve consumer guide to mortgage lock-ins |

Batch mix (with each channel's most recent earlier scripts, as build_batch checks it): no hook type, title style or ending above
half. E7: TEC-003 ends with a loop callback ("So never hand-delete anything; sign out, then erase the whole phone."); TEC-002 and
MON end with a payoff. Tier C (MON): regulator sources (CFPB, Federal Reserve), narrator only, spoken "This is education, not
advice.", "Education only" in the description, no guarantees.

Titles: `PKG_TITLE_NOT_BEST_CANDIDATE` picked the MON title (first draft was 61 characters). First drafts were over the word
window (139 / 141 / 139) and were cut to 135 / 136 / 131. Accuracy edits: MON hook says "typically" (CFPB wording); the Klarna
timeline says "proposed order".

Left out because no fetched page stated it: Klarna consumer refund process or deadline, court approval date; rate-lock fee or
extension amounts; Android factory-reset-protection steps (no Google page fetched). The Federal Reserve lock-in guide is dated
2005; it is used only for the lose-rate-and-points and written-agreement points, which the CFPB page does not contradict.

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no blocking,
warnings or corrections for all three (it again proposed a change on the unrelated MON-20261120-003; not committed);
`build_batch.py --check` in sync; full test suite run before commit.
