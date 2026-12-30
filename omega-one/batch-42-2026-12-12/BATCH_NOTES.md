# Batch 42 (2026-12-12): 12 original scripts (next_script_batch, 2 per channel)

Written by the scheduled script-writer run because `render_request plan` reported unrendered scripts at 12/24
(`write_scripts: true`, `next_script_batch` = 2 each for Business, Facts, Finance, Money Systems, Luxury, Tech).
State: PREPARED_UNREVIEWED, publish_authorized false. Nothing here renders, schedules or publishes.
`build_batch.py` takes its per-channel counts from `PER_CHANNEL` (the plan's `next_script_batch`).
Content IDs continue the day's numbering at -003/-004 because batch 41 already used -20261212-001/002.

Lock check: no open `agent/claude/script-batch-*` PR and no unmerged stale batch branch (batch 41 was merged as PR #184),
so no recovery was needed.

| Content ID | Channel | Topic | Hook | Title style | Ending |
| --- | --- | --- | --- | --- | --- |
| BIZ-20261212-003 | DAAS-Business | FUTA: 6% on the first $7,000 per worker, 5.4% credit leaves 0.6%, credit reduction +0.3% (0.9%), Form 940 filing test, due Jan 31 / Feb 10 | number | descriptive | loop |
| BIZ-20261212-004 | DAAS-Business | Form 1099-K: $20,000 and more than 200 transactions reinstated retroactively; report all income; card payments have no threshold; personal payments not taxable; corrected forms come from the issuer | contrast | question | payoff |
| FAC-20261212-003 | DAAS-Facts | Evergreens: conifer needles last 3-5 years; waxy layer, closed stomata, resin antifreeze, rolled shape; frozen roots; March-April winter burn | number | descriptive | loop |
| FAC-20261212-004 | DAAS-Facts | Tongue on a frozen pole: metal conducts up to 400x better, saliva (99.5% water) freezes into pores; 113 cases since 1845; 23 to 5 F danger zone; warm water, don't pull | stakes | question | payoff |
| FIN-20261212-003 | DAAS-Finance | 529 to Roth IRA: $35,000 lifetime, 15-year account, last five years excluded, beneficiary-owned Roth, earned income, $7,500 2026 cap, direct transfer, state treatment varies | number | number | loop |
| FIN-20261212-004 | DAAS-Finance | NIIT: 3.8% on the lesser of NII or MAGI over $200,000 / $250,000 / $125,000; since 2013; thresholds not indexed (CRS); Form 8960 | question (with number) | descriptive | payoff |
| MON-20261212-003 | Money Systems | Stop payment: oral order lapses after 14 days; written six months (some one year), renewable; not after clearing or on cashier's checks; $20-$30 fees; autopay three business days | number | descriptive | loop |
| MON-20261212-004 | Money Systems | Authorized users: generally not liable (CFPB) unlike co-signers and joint holders; issuers usually report, so late payments can hurt; some age limits 13/15/18; ask to be removed | stakes | payoff | payoff |
| LUX-20261212-003 | DAAS-Luxury | Ibérico ham label colors under Royal Decree 4/2014: black, red, green, white; breed % (75/50) on label; pata negra, dehesa, montanera reserved | number | descriptive | loop |
| LUX-20261212-004 | DAAS-Luxury | Extra Dry Champagne is sweeter than Brut: Decanter's g/L scale, sugar per glass, sources' ranges overlap | contrast | payoff | payoff |
| TEC-20261212-003 | DAAS-Tech | Ultra High Speed HDMI Cable: 48Gbps (HDMI 2.1, announced Nov 2017), 8K60/4K120, mandatory certification, scannable label; HDMI 2.2 to 96Gbps | number | descriptive | loop |
| TEC-20261212-004 | DAAS-Tech | Motion smoothing: 24 fps films vs 60/120Hz TVs, inserted frames, Soap Opera Effect, brand names, UHD Alliance Filmmaker Mode | stakes | question | payoff |

Seasonal angle (next 7 days): year-end payroll (Form 940, Jan 31) and 1099-K season, Christmas trees, A Christmas Story
on TV, year-end 529/Roth and gain planning, holiday checks and cards added for family, holiday ham and New Year's
Champagne, new consoles and TVs unboxed. Competitor gap per topic is in each job's `intelligence.rationale`. No topic
duplicates an earlier job (duplicate audit passed); the Champagne sweetness script was worded so it does not re-teach
LUX-20261202-004 ("Why Champagne is more than sparkling wine").

Batch mix: hooks number 6, stakes 3, contrast 2, question 1; titles descriptive 6, question 3, payoff 2, number 1; endings
loop 6 (one per channel, E7), payoff 6. Each channel has one number hook and one descriptive title (growth plan:
`hook_type` winner number, `title_style` winner descriptive), so `check_plan` passes. Luxury and Tech hooks land the
stake in the first 8 words, and their scene 1 texts are 6 words or fewer. Every shipped title is the top-ranked
`title_candidates` entry under `packaging_score`.

Gates passed: `build_batch.py --lint` = 0 problems (job_spec, content package, duplicate audit, word window
131-138 words, MONEY-SYSTEMS 132-133, editorial-v1 AUTO_PASS with no warnings for all 12, growth lint with no job or
batch warnings, plan check, viewer question in every description). `editorial_policy evaluate --apply-corrections`
returned AUTO_PASS with no blocking, warnings or corrections for all 12; its unrelated correction to an older job
(MON-20261120-003) was not committed. No `computed` evidence entries were needed, so `omega-one/policy/` is untouched.
Tier C: Finance cites irs.gov, congress.gov and 529.wa.gov; Money Systems cites consumerfinance.gov and
helpwithmybank.gov (OCC). Finance scripts speak "This is education, not advice"; Finance and Money Systems
descriptions carry "Education only".

Sources fetched on 2026-12-12 (UTC): IRS Topic 759, IRS FUTA credit reduction, QuickBooks (FUTA); IRS Form 1099-K FAQs,
IRS Understanding your Form 1099-K, IRS What to do with Form 1099-K, KPMG TaxNewsFlash; MSU Extension, MPR News,
Maryland DNR, Mental Floss (evergreens); Live Science, Gizmodo / TodayIFoundOut, Discover Magazine (frozen tongue);
WA529, Vanguard, Schwab (529 to Roth); IRS Topic 559, IRS NIIT page, CRS IF11820 (NIIT); OCC HelpWithMyBank (two
pages), CFPB, Experian (stop payment); CFPB, NerdWallet, Capital One (authorized users); Comunidad de Madrid, Spanish
Ministry of Agriculture leaflet (Ibérico); Decanter, Wine Folly, Difford's Guide (Champagne); HDMI LA (two pages),
RTINGS, Tom's Hardware sponsored feature (HDMI); Digital Trends, TechCrunch, Popular Science (Filmmaker Mode).
Also fetched but not cited: the Taxpayer Advocate Service 1099-K page.

Left out: 2025/2026 FUTA credit-reduction state names (the IRS page doesn't list them); the 1099-K phase-in history
($600 / $2,500 / $5,000) and covered tax years (not on the fetched IRS pages); evergreen winter photosynthesis (MSU
and Maryland DNR disagree); a wood-vs-metal multiplier (Gizmodo's 150x is stainless steel only); Ibérico curing times
and montanera months (only Wikipedia gave them, and it is a weak source; the BOE decree page could not be fetched);
the 19th-century origin of Champagne sweetness terms (no fetched page states it); HDMI 2.0's 18Gbps and cable lengths
(not on the fetched pages); named directors behind Filmmaker Mode (kept generic). Where sources disagree (needle life
2-3 vs 3-5 years; Champagne sugar bands; stop-payment written duration six months vs one year) the script names the
source it follows or both.
