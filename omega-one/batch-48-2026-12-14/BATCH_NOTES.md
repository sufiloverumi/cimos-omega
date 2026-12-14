# Batch 48 (2026-12-14): 1 original script

Scheduled script-writer run. `render_request plan` showed unrendered scripts 23/24 and next_script_batch
BIZ 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to that plan.
Every source was fetched on 2026-12-14 (UTC); every script figure appears in a fetched page's `supports` note, so no
`computed` evidence entries were needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| BIZ-20261214-001 | DAAS-BUSINESS | Small business set-asides and the Rule of Two: federal contracts above the micro-purchase threshold and up to the simplified acquisition threshold must go to a small business when two or more responsible small firms are expected to offer at fair market prices, quality and delivery; the October 1, 2025 inflation adjustment raised the MPT from $10,000 to $15,000 and the SAT from $250,000 to $350,000; adjustments every five years; purchase cards below $15,000 (first government-contracting script in the inventory, a core channel focus; the recent BIZ inventory is all tax deadlines, and set-aside explainers predating October 2025 quote the old limits) | number / payoff / loop | CRS In Focus IF13123; Federal Register 2025-16412; Acquisition.gov threshold changes; Acquisition.gov MPT/SAT effective-dates table |

Ending (E7): loop callback to the hook (federal contracts / small / $15,000 to $350,000). Growth-lint upload window
(the new script plus the three most recent BIZ scripts) shows no monoculture: the new hook is number and the new title
is payoff, neither shared with a dominant label in the window.

Left out because no fetched page stated it: what a contracting officer does when no acceptable small business offers
arrive, the government-wide small business goal percentage, set-aside rules above the SAT (CRS describes them as a
regulatory rule; not used beyond the scene-6 label "Over $350,000: other rules"), and any claim about how many
outside guides still quote the old limits (an earlier draft line was removed for that reason).

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no
warnings or corrections for BIZ-20261214-001 (it again proposed changes on unrelated older jobs, e.g.
MON-20261120-003; those changes were not committed); `build_batch.py --check` in sync; full test suite run before commit.
