# Batch 36 (2026-12-08): 10 original scripts (next_script_batch)

Written by the scheduled script-writer run because `render_request plan` reported unrendered scripts at 14/24
(`write_scripts: true`, `next_script_batch` = Business 2, Finance 2, Money Systems 2, Facts 2, Luxury 1, Tech 1, in
`script_priority` order). Content IDs are numbered 003/004 because batch 35 already used 20261208-001/002.
State: PREPARED_UNREVIEWED, publish_authorized false. Nothing here renders, schedules or publishes.
`build_batch.py` takes its per-channel counts from `PER_CHANNEL` (the plan's `next_script_batch`).

| Channel | Topics |
| --- | --- |
| DAAS-Business | Simplified home office deduction: $5/sq ft, 300 sq ft, $1,500 cap, exclusive use, no Form 8829 (IRS Topic 509, IRS FAQs, IRS IR-2016-47); employee gift cards are taxable wages, $100 line, turkey example (IRS de minimis page, The Tax Adviser, Winston & Strawn) |
| DAAS-Finance | QCD 2026 limit $111,000 (from $108,000), age 70 and a half, counts toward RMD, one-time $55,000 (IRS Notice 2025-67, IRS Tax Tip 2022-171, CRS IF11377); 2027 standard deduction $33,200 / $16,600 / $24,925, bracket edges, child tax credit $2,300 (IRS IR-2026-133, AP via WRDW, Fox Business) |
| The Money Systems | FTC Mail, Internet, or Telephone Order Rule: 30 days, 50 days on seller credit, consent or refund, 7 working days (FTC business guide, FTC rule page); unclaimed money search is free, fee-request scam signs (FTC alert, USAGov, NAUPA) |
| DAAS-Facts | Dwarf mistletoe launches seeds at about 60 mph (27 m/s), up to 16 m; hemiparasite (APS Plant Health Instructor by USDA FS authors, Texas A&M Forest Service); snow is translucent, blue at about 1 m depth, albedo 0.85 vs 0.20 (NSIDC x2, Popular Science, Live Science) |
| DAAS-Luxury | Unqualified "caviar" means salted sturgeon roe; other roe must name its fish; CITES tin code fields (FDA CPG 540.150, 50 CFR 23.71, TRAFFIC) |
| DAAS-Tech | iPhone in the cold: 32-95 F operating, -4-113 F storage, temporary battery loss, Charging On Hold (Apple Support, Vice citing Battery University) |

Gates passed (`build_batch.py --lint` = 0 problems): job_spec (2+ distinct sources each), content package, duplicate audit,
word window (130-138; Money Systems <= 134), editorial-v1 AUTO_PASS 10/10 with no warnings, growth lint (hooks <= 20 words;
hook mix number 4 / statement 4 / contrast 2; title mix number 5 / question 3 / payoff 2), packaging (each shipped title is
the best-scoring candidate), Tier C (.gov sources, spoken disclaimer on Finance, "Education only" in Finance and Money
Systems descriptions), and a viewer question in every description. `editorial_policy evaluate --apply-corrections` also
returned AUTO_PASS with no warnings for all 10; its unrelated correction to an older job (MON-20261120-003) was not committed.
No `computed` evidence entries were needed, so `omega-one/policy/` is untouched.

E7: loop endings on BIZ-003, FIN-004, MON-004, FAC-003, LUX-003; viewer-question endings on BIZ-004, FIN-003, MON-003,
FAC-004; payoff ending on TEC-003.

Sources were fetched on 2026-12-08 (UTC). Left out because a fetched page did not state them or could not be fetched: the IRS
simplified-option page and Publication 590-B (fetch blocked; Topic 509, the FAQs, IR-2016-47 and Notice 2025-67 used), the
SHRM gift-card article (paywalled), the USDA DecAID dwarf mistletoe page (server error), the QCD December 31 deadline and
donor-advised-fund exclusion (not stated on a fetched page), the Vice "50 percent capacity at 0 F" figure (unsourced), and
any personal-use caviar exemption amount. IR-2016-47 and IRS Tax Tip 2022-171 are marked historical by the IRS; they are
used only for rules that current pages repeat, and the QCD dollar limit comes from Notice 2025-67, not the 2022 tip.
