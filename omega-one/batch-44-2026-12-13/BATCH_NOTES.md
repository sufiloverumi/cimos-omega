# Batch 44 (2026-12-13): 2 original scripts

Scheduled script-writer run. `render_request plan` showed unrendered scripts 22/24 and next_script_batch
FAC 1, MON 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan.
Every source was fetched on 2026-12-13 (UTC); every script figure appears in a fetched page's `supports` note, so no
`computed` evidence entries were needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| FAC-20261213-001 | DAAS-FACTS | Why frozen pipes burst: trapped liquid water, not expanding ice, splits the pipe where there's no ice; 20 F danger point; why a drip helps | contrast / payoff / loop | Live Science; Journal of Light Construction; This Old House; HowStuffWorks |
| MON-20261213-001 | MONEY-SYSTEMS | Balance transfers: 6-month legal minimum, 60-days-late exception, fee formula, variable intro rates, no grace period on new purchases | number / number / question | CFPB Ask CFPB (2); OCC HelpWithMyBank; CFPB blog (archived) |

Endings (E7): Facts ends with a content-true loop callback ("trapped water, not ice, splits the pipe"); Money Systems ends
with a viewer question. Hook, title style and ending each differ across the two scripts; the growth lint's upload window
(new scripts plus each channel's latest 3 earlier scripts) shows no monoculture.
Tier C: MON cites consumerfinance.gov and helpwithmybank.gov (OCC), narrator voice, no guarantees, "Education only." in the
description.

Topic change: the first Money Systems draft (fake delivery texts, FTC) failed the duplicate audit
(TOPIC_COVERED_BY TEC-20261204-001, an existing delivery-text scam Short) and was dropped before commit; it was replaced
with balance transfers, which no earlier job covers.
Left out because no fetched page states them: a typical balance transfer fee percentage, payment allocation to the
highest-rate balance, and a burst-pressure psi figure (two pipe sources disagree: 25,000 vs 43,511 psi).

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS for both with no
warnings or corrections (it also proposed a description correction on unrelated batch-18 job MON-20261120-003; that change
was not committed); `build_batch.py --check` in sync; full test suite run before commit.
