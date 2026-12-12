# Batch 41 (2026-12-12): 12 original scripts (next_script_batch, 2 per channel)

Written by the scheduled script-writer run because `render_request plan` reported unrendered scripts at 1/24
(`write_scripts: true`, `next_script_batch` = 2 each for Business, Finance, Money Systems, Facts, Luxury, Tech).
State: PREPARED_UNREVIEWED, publish_authorized false. Nothing here renders, schedules or publishes.
`build_batch.py` takes its per-channel counts from `PER_CHANNEL` (the plan's `next_script_batch`).

Recovery note: branch `agent/claude/script-batch-40` held only a CLAIM.md (last commit 2026-12-09 13:13 UTC, no PR,
no jobs) and was older than 3 hours, so it was treated as a failed attempt (missing files). It had no PR to close.
Nothing was deleted. (Batch 38 was already recorded as failed in batch 39's notes.)

| Content ID | Channel | Topic | Hook | Title style | Ending |
| --- | --- | --- | --- | --- | --- |
| BIZ-20261212-001 | DAAS-Business | Business meals are usually 50% deductible; the 2021-2022 restaurant rule ended; who must be present; employee party exception | number | descriptive | loop |
| BIZ-20261212-002 | DAAS-Business | Forms W-2 due January 31 to employees and SSA; weekend rule; Form 8809 extension covers SSA only; 10-return e-file threshold | stakes | question | payoff |
| FIN-20261212-001 | DAAS-Finance | SEP IRA: lesser of 25% of pay or $72,000 (2026), same percentage for all, set up and fund by tax due date; $75,000 in 2027 | number | descriptive | loop |
| FIN-20261212-002 | DAAS-Finance | Roth conversions cannot be recharacterized since Jan 1, 2018; distribution by Dec 31; taxed as ordinary income | question (with number) | number | payoff |
| MON-20261212-001 | Money Systems | Regulation CC: first $275 next business day (up from $225 on Jul 1, 2025); next-day items; exception holds ($6,725, 30-day accounts) | number | number | loop |
| MON-20261212-002 | Money Systems | Hard inquiries: up to two years on the report, FICO 12 months vs VantageScore 24, 14-45 day loan-shopping window, cards not grouped | stakes | descriptive | payoff |
| FAC-20261212-001 | DAAS-Facts | Cranberries float: four air pockets; dry beds flooded at harvest; water reels and booms; more than 90% wet harvested | number | descriptive | loop |
| FAC-20261212-002 | DAAS-Facts | Runny nose in the cold: the nose humidifies air (about 96 F inside), more fluid below about 40 F, plus condensation | contrast | question | payoff |
| LUX-20261212-001 | DAAS-Luxury | A5 wagyu: A = yield grade, 5 = quality grade, lowest of four scores, grade 5 needs BMS 8 to 12 | number | number | loop |
| LUX-20261212-002 | DAAS-Luxury | Panettone's legal recipe: 2005 decree; Smithsonian's 20% candied fruit, 16% butter, 4% yolk; butter only; wild-yeast starter; sources differ on raisins | contrast | descriptive | payoff |
| TEC-20261212-001 | DAAS-Tech | Power banks on planes: carry-on only; up to 100 Wh allowed; 101-160 Wh airline approval, two spares; over 160 Wh forbidden; Wh = V x Ah | number | descriptive | loop |
| TEC-20261212-002 | DAAS-Tech | Drone registration: over 250 g (0.55 lb); $5, three years; age 13; label the drone; Remote ID | stakes | question | payoff |

Seasonal angle (next 7 days): holiday flights (power banks), gift drones, year-end business meals and payroll, December
Roth conversions and SEP planning, holiday checks, store-card and loan shopping, cranberry sauce, cold snaps, holiday
panettone and wagyu dinners. Competitor gap per topic is in each job's `intelligence.rationale`. No topic duplicates an
earlier job (duplicate audit passed); W-2 is a different form and audience from the earlier 1099-NEC job.

Batch mix: hooks number 6, stakes 3, contrast 2, question 1; titles descriptive 6, question 3, number 3; endings loop 6
(one per channel, E7), payoff 6. Each channel has one number hook and one descriptive title (growth plan:
`hook_type` winner number, `title_style` winner descriptive), so `check_plan` passes. Luxury and Tech scene 1 texts
are 6 words or fewer. Every shipped title is the top-ranked `title_candidates` entry under `packaging_score`.

Gates passed: `build_batch.py --lint` = 0 problems (job_spec, content package, duplicate audit, word window
132-137 words, MONEY-SYSTEMS 132, editorial-v1 AUTO_PASS with no warnings for all 12, growth lint with no job or batch
warnings, plan check, viewer question in every description). `editorial_policy evaluate --apply-corrections` returned
AUTO_PASS with no blocking, warnings or corrections for all 12; its unrelated correction to an older job
(MON-20261120-003) was not committed. No `computed` evidence entries were needed, so `omega-one/policy/` is untouched.
Tier C: Finance cites irs.gov, Money Systems cites consumerfinance.gov and federalreserve.gov; Finance scripts speak
"This is education, not advice", descriptions carry "Education only".

Sources fetched on 2026-12-12 (UTC): FAA Airline Passengers and Batteries, FAA PackSafe Lithium Batteries, TSA lithium
batteries over 100 Wh; FAA How to Register Your Drone, US DOT 2015 registration rule; IRS SEP contribution limits,
Fidelity SEP IRA limits; IRS Tax Tip 2022-91, University of Illinois Tax School meals; SSA W-2 deadlines, IRS
IR-2022-15, IRS IR-2024-26; IRS recharacterization FAQs, TaxAct, Morgan Lewis; CFPB Regulation CC thresholds, Federal
Reserve Regulation CC guide and press release; CFPB credit inquiry pages (two), Experian, Capital One; Popular
Science / The Conversation, Massachusetts Cranberries, Farmers' Almanac; Smithsonian, NPR, Mental Floss (runny nose);
Crowd Cow, Mashed, The Wagyu Shop; Smithsonian, 9colonne, Alimentarium (panettone).

Left out: HSA 2026 limits (the IRS Rev. Proc. 2025-19 PDF could not be fetched, so Finance used the SEP topic instead);
any W-2 penalty dollar amounts and the EITC refund-hold claim (not on the fetched pages); a yield percentage for wagyu
grade A (no fetched page states one); BMS scale start (sources conflict: 1 vs 3); panettone decree number; drone
penalty amounts; any mAh worked example beyond the FAA's own 12 V x 8 Ah = 96 Wh. Where sources disagree (inquiry point
drop: Capital One five to 10 vs Experian under five for FICO; panettone 20% basis) the script names both.
