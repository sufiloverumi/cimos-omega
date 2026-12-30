# Batch 47 (2026-12-14): 2 original scripts

Scheduled script-writer run. `render_request plan` showed unrendered scripts 22/24 and next_script_batch
FAC 1, MON 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan.
Every source was fetched on 2026-12-14 (UTC); every script figure appears in a fetched page's `supports` note, so no
`computed` evidence entries were needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| FAC-20261214-001 | DAAS-FACTS | Frost at 36 degrees: official temperature is measured 4-5 feet up; on clear, calm nights air touching the glass can be up to 10 degrees colder (36 vs 30); at 32 on the surface vapor deposits straight to ice, so frost isn't frozen dew; clouds and wind reduce frost (mid-December frosted windshields; most frost Shorts are crystal time-lapses that skip why the reading misleads) | number / question / loop | NWS ZHU training page (Dew and Frost); NWS La Crosse; NWS Louisville; Australian BoM |
| MON-20261214-001 | MONEY-SYSTEMS | Remittance transfer rule: 30 minutes after paying to cancel an international transfer (over $15) for a full refund, fees included, unless picked up or deposited; refund within three business days; window applies regardless of business hours; required disclosures; 180 days to report an error, providers generally get 90 days to investigate (holiday money-sending season; most Shorts compare app fees and skip the cancel right) | number / question / payoff | CFPB Ask CFPB; 12 CFR 1005.34; CFPB Sending money abroad |

Endings (E7): Facts ends with a loop callback to the hook (thermometer reads 36 degrees / windshield / frost); Money Systems
ends on a payoff (its previous script MON-20261213-002 ended on a loop). Growth-lint upload window (new scripts plus the
three most recent per channel) shows no monoculture: hooks number 4/8 max, titles number 3/8 max.

Tier C (MON): regulator sources only (CFPB pages and the regulation text), narrator voice, "Education only" in the
description, no guarantees. Left out because the fetched text did not state it or the page was not read: the exception
for transfers scheduled in advance (12 CFR 1005.36 not read), the formal definition of an error (1005.33 not read), and
the "wrong amount" error category. The archived 2013 CFPB blog's "more than 100 transfers" provider threshold is
outdated (current: 500) and was not used.

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no
warnings or corrections for both jobs (it again proposed a description correction on unrelated batch-18 job
MON-20261120-003; that change was not committed); `build_batch.py --check` in sync; full test suite run before commit.
