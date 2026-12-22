# Batch 51 (2026-12-22): 2 original scripts

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`) showed unrendered scripts 22/24 and
next_script_batch FIN 1, MON 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan. Content IDs
continue at FIN -004 and MON -005 because batches 49-50 used 20261222-001 to -003 (FIN) and -001 to -004 (MON). Every source
was fetched in this run (2026-12-22 UTC); every script figure appears in a fetched page's `supports` note, so no `computed`
evidence entries were needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| FIN-20261222-004 | DAAS-FINANCE | Roth IRA income phase-out 2027 (T21 priority 3): $158,000-$173,000 single/HoH (was $153,000-$168,000), $250,000-$260,000 joint (was $242,000-$252,000), MFS $0-$10,000 with no COLA, measured on MAGI; $7,500 + $1,100 below the range; limits don't apply to traditional IRAs (most posts give only the single range) | number / question / payoff | IRS IR-2026-136; Kiplinger (Dec 1, 2026); IRS IRB 2026-48 (Notice 2026-66) |
| MON-20261222-005 | MONEY-SYSTEMS | ARM rate caps: rate = index + margin; 5/1/5 notation; CFPB sample $350,000 at 5% can reach 10%; P&I $1,878.88 (years 1-7) up to $2,854 (years 8-9); ask for the highest payment (most explainers skip the CFPB's own example) | contrast / number / loop | CFPB Ask CFPB (ARM rate caps); CFPB Consumer Handbook on ARMs (Sept 2026) |

Batch mix (with each channel's three most recent earlier scripts, as build_batch checks it): hook types number 4/8 or fewer
after the MON hook was changed to contrast. E7: MON ends with a loop callback ("Its caps show how high 5% can reach."); FIN
ends with a payoff. FIN carries the spoken "This is education, not advice." and "Education only" in the description; MON's
description also says "Education only". Both channels use a narrator only.

Titles: `PKG_TITLE_NOT_BEST_CANDIDATE` picked the shipped titles for both scripts (both accurate). The MON CTA was made
specific ("for the loan math behind your payment") after CTA_VAGUE.

Left out because no fetched page stated it: the phase-out reduction formula (Kiplinger says only that the maximum is reduced);
the separate 408A(c)(3)(B)(ii) eligibility figures seen only in a model summary of Notice 2026-66; ARM index and margin values
other than the booklet's sample. Fetch failures: IRS Notice 2026-66 PDF and the irs.gov (no www) newsroom URL failed on the
first attempt (permission not granted in time); the www.irs.gov newsroom page and IRB 2026-48 were then fetched. Two CFPB
Ask URLs served the rate-caps article under mismatched slugs; the canonical URL is cited.

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no blocking,
warnings or corrections for both (it again proposed a change on the unrelated MON-20261120-003; not committed);
`build_batch.py --check` in sync; full test suite run before commit.
