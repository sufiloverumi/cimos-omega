# Batch 37 (2026-12-09): 1 original script (next_script_batch)

Written by the scheduled script-writer run because `render_request plan` reported unrendered scripts at 23/24
(`write_scripts: true`, `next_script_batch` = Luxury 1). Content ID LUX-20261209-001.
State: PREPARED_UNREVIEWED, publish_authorized false. Nothing here renders, schedules or publishes.
`build_batch.py` takes its per-channel counts from `PER_CHANNEL` (the plan's `next_script_batch`).

| Channel | Topic |
| --- | --- |
| DAAS-Luxury | Platinum jewelry quality marks under the FTC Jewelry Guides (16 CFR 23.6): unqualified "platinum" = 950 parts per thousand; number-first marks at 850/900/950; below 850 the other platinum group metals must be stated (600 Pt. 350 Ir.); 500-850 with base metal needs full composition by percentage plus the "may not have the same attributes" disclosure; under 500 not platinum; coatings must be qualified (eCFR, Cornell LII, FTC business guidance) |

Seasonal angle: holiday engagement and gift jewelry. Competitor gap: most platinum Shorts compare price with gold; this
one decodes the stamp tiers. Earlier batches covered gold karats, sterling, vermeil and UK hallmarks, not platinum.

Gates passed (`build_batch.py --lint` = 0 problems): job_spec (3 distinct sources), content package, duplicate audit,
word window (137 words), editorial-v1 AUTO_PASS with no warnings, growth lint with no job or batch warnings, packaging
(shipped title is the best-scoring candidate, 90), Tier rules (regulator sources), and a viewer question in the
description. `editorial_policy evaluate --apply-corrections` also returned AUTO_PASS with no warnings, blocking or
corrections for LUX-20261209-001; its unrelated correction to an older job (MON-20261120-003) was not committed.
No `computed` evidence entries were needed, so `omega-one/policy/` is untouched.

Hook: question (the measured winner in growth_findings), "Is your platinum ring really 950 parts per thousand pure?";
the stake (950) lands in the first 8 words and scene 1 text is "Really 950 parts pure?" (4 words). Title style: question.

Batch sameness check for single-channel batches: a 1-script batch is always 1/1 > half and so always trips
HOOK_TYPE_MONOCULTURE / TITLE_STYLE_MONOCULTURE on its own. `build_batch.py` therefore runs the batch-level sameness
check on what uploads together: each channel's new scripts plus its most recent earlier scripts, up to 4 per channel
(here LUX-20261208-002, LUX-20261208-003 and the E4 job LUX-20261208-101). Window result: hooks number 2, statement 1,
question 1; titles number 2, question 2; no monoculture. Per-job warnings still come from the new job only.
`src/cimos_control/growth.py` is unchanged.

E7: loop ending ("Turn the band over and read the number: platinum alone means 950 parts per thousand." calls back to the
hook); `growth.ending_type` = loop.

Sources were fetched on 2026-12-09 (UTC): eCFR 16 CFR 23.6 (up to date as of 10/22/2026), Cornell LII 16 CFR 23.6, and
FTC "Advertising Platinum Jewelry" (December 2010, modified May 29, 2025). Left out: the FTC page's plain-language
percentage reading of "850Plat." (not in the rule text) and any claim about durability or price, which no fetched page
states.
