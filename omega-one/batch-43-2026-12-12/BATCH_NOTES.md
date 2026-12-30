# Batch 43 (2026-12-12): 11 original scripts

Scheduled script-writer run. `render_request plan` showed unrendered scripts 13/24 and next_script_batch
BIZ 3, FAC 2, FIN 2, MON 2, LUX 1, TEC 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan.
Every source was fetched on 2026-12-12 (UTC); every script figure appears in a fetched page's `supports` note, so no
`computed` evidence entries were needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| BIZ-20261212-005 | DAAS-BUSINESS | Backup withholding 24% without a W-9 (the four IRS triggers) | number / number / loop | IRS W-9 requester instructions; IRS Tax Tip 2021-156 |
| BIZ-20261212-006 | DAAS-BUSINESS | Section 179: placed in service, not just bought; 2026 limits | contrast / question / question | Block Advisors; Warren Averett; CPA Practice Advisor |
| BIZ-20261212-007 | DAAS-BUSINESS | Sales tax nexus after Wayfair (exact South Dakota test) | stakes / descriptive / payoff | Justia (opinion); Minneapolis Fed; Thomson Reuters |
| FAC-20261212-005 | DAAS-FACTS | Static shocks in winter (57% to 7% humidity) | number / descriptive / payoff | McGill OSS; Univ. of Kentucky; FOX Weather |
| FAC-20261212-006 | DAAS-FACTS | Road salt below 15 F (pounds-melted curve) | contrast / number / loop | Cargill; Minnesota PCA; Univ. of Minnesota LTAP (2 pages) |
| FIN-20261212-005 | DAAS-FINANCE | HSA limits 2027 + HDHP thresholds | number / number / question | IRS Rev. Proc. 2026-24; Journal of Accountancy |
| FIN-20261212-006 | DAAS-FINANCE | Inherited IRA 10-year rule, three exempt groups, annual RMD twist | contrast / descriptive / loop | IRS Retirement topics - Beneficiary; Kiplinger |
| MON-20261212-005 | MONEY-SYSTEMS | Store return policies: what the law requires | number / descriptive / question | CA, WA, MI Attorneys General |
| MON-20261212-006 | MONEY-SYSTEMS | Payment app scams: app payments act like cash | stakes / payoff / loop | FTC consumer alerts (2) |
| LUX-20261212-005 | DAAS-LUXURY | Parmigiano Reggiano fire brand and 12-month exam | number / descriptive / loop | Consorzio Parmigiano Reggiano (FAQ; seals and marks) |
| TEC-20261212-005 | DAAS-TECH | Wi-Fi 7: 320 MHz needs 6 GHz; two checks before buying | number / descriptive / payoff | Wi-Fi Alliance; Tom's Hardware |

Endings (E7): loop 5, question 3, payoff 3; one loop in each multi-script channel, plus Luxury.
Hook and title mix: the growth plan's measured winners (number hook, descriptive title) require at least one of each per
channel, so with six channels each lands in 6 of 11 new scripts; the growth lint's upload window (new scripts plus each
channel's latest earlier scripts, up to 4 per channel) shows no monoculture.
Tier C: FIN scripts carry the spoken "education, not advice" disclaimer and "Education only, not investment advice." in
the description; MON descriptions carry "Education only."; every Tier C script cites an irs.gov, ftc.gov or state .gov page.

Fetch notes: irs.gov/businesses/.../backup-withholding could not be fetched (permission timeout), so the W-9
instructions and Tax Tip were used. Figures not stated on any fetched page (e.g. a W-9 penalty amount, colored
Parmigiano seals, Wi-Fi 7 peak Gbps) were left out.

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS for all 11
with no warnings or corrections (it also proposed a description correction on unrelated batch-18 job MON-20261120-003;
that change was not committed); `build_batch.py --check` in sync; full test suite run before commit.
