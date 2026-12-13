# Batch 46 (2026-12-13): 1 original script

Scheduled script-writer run. `render_request plan` showed unrendered scripts 23/24 and next_script_batch
MON 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan. The content ID is
MON-20261213-002 because MON-20261213-001 was used by batch 44.
Every source was fetched on 2026-12-13 (UTC); every script figure appears in a fetched page's `supports` note, so no
`computed` evidence entries were needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| MON-20261213-002 | MONEY-SYSTEMS | Debt collector call cap (Regulation F): more than seven calls in seven days about one debt, or a call within seven days after a phone conversation, is a presumed violation; voicemails count, texts and emails don't; no contact before 8 a.m. or after 9 p.m. (post-holiday collections season; most Shorts push scripted phrases to say to collectors and skip the actual cap and what counts toward it) | stakes / number / loop | CFPB Ask CFPB; CFPB blog (archived) on the Debt Collection Rule; 12 CFR 1006.14 |

Endings (E7): the script ends with a content-true loop callback ("more than seven calls in seven days about one debt
is presumed to break the law"). The growth lint's upload window (the new script plus MON-20261212-005/006 and
MON-20261213-001) shows no monoculture (hooks number/stakes/number/stakes; titles descriptive/payoff/number/number;
endings question/loop/question/loop).

Tier C: regulator sources only (CFPB and the regulation text), narrator voice, "Education only" in the description,
no guarantees. Left out because the fetched text did not state it fully: how to send a stop-contact request in writing
and what a collector may still do afterwards (12 CFR 1006.6 and 1006.14(h) were not read), and any penalty amounts.

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no
warnings or corrections for MON-20261213-002 (it again proposed a description correction on unrelated batch-18 job
MON-20261120-003; that change was not committed); `build_batch.py --check` in sync; full test suite run before commit.
