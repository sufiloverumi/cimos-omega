# Batch 45 (2026-12-13): 1 original script

Scheduled script-writer run. `render_request plan` showed unrendered scripts 23/24 and next_script_batch
BIZ 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan.
Every source was fetched on 2026-12-13 (UTC); every script figure appears in a fetched page's `supports` note, so no
`computed` evidence entries were needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| BIZ-20261213-001 | DAAS-BUSINESS | Start-up costs deduction: elect up to $5,000, reduced dollar for dollar above $50,000, gone past $55,000, remainder amortized over 180 months; organizational costs have a separate $5,000 limit (January launch season; most launch Shorts call pre-opening costs fully deductible) | stakes / number / loop | IRS Publication 583 (Rev. Dec 2024); IRS FS-2007-24; Wolters Kluwer |

Endings (E7): the script ends with a content-true loop callback ("past $55,000 your start-up costs get no first-year
deduction"). The growth lint's upload window (the new script plus BIZ-20261212-005/006/007) shows no monoculture
(hooks number/contrast/stakes/stakes; titles number/question/descriptive/number).

Left out because no fetched page states it in readable text or it needs arithmetic in policy evidence: a worked example
(e.g. $52,000 of costs), "15 years", what happens if the business never opens or is sold early, and the Form 4562 line.
IRS Pub 535 and Schedule C instructions on taxmap.irs.gov could not be fetched (robots refusal), so the $55,000 cutoff
is cited to Wolters Kluwer and is also implied by Pub 583's "$5,000 reduced by the amount ... exceed $50,000".

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no
warnings or corrections for BIZ-20261213-001 (it again proposed a description correction on unrelated batch-18 job
MON-20261120-003; that change was not committed); `build_batch.py --check` in sync; full test suite run before commit.
