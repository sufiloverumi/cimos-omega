# Batch 62 (2026-12-30): 5 original scripts (BIZ 3, MON 2)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2026-12-30 20:24 UTC): unrendered scripts 19/24,
`write_scripts` true, `next_script_batch` = {DAAS-BUSINESS: 3, MONEY-SYSTEMS: 2} (both channels back in production by owner
decision 2026-12-30, GROWTH_MODE section 0). State: PREPARED_UNREVIEWED. No metered work, no publishing, `omega-one/policy/`
untouched: every figure is copied from a fetched page, 0 computed evidence entries.

| Content ID | Title | Words | Hook | Title style | Ending | Mix label |
|---|---|---|---|---|---|---|
| BIZ-20261230-001 | Minimum Wage 2027: 16 States Rise, Washington Hits $17.73 | 133 | number | number | payoff | VARIATION (changed 2027 number for a small firm) |
| BIZ-20261230-002 | Exempt Salary 2027: Can a Salaried Job Still Owe Overtime? | 134 | contrast | question | loop | VARIATION (normal thing works the opposite way) |
| BIZ-20261230-003 | SAM.gov Registration Is Free: Never Pay for It | 134 | number | payoff | payoff | EXPERIMENT (scam-warning frame, government contracting) |
| MON-20261230-001 | Medicare Part B 2027: Did Your Premium Jump to $209.40? | 132 | number | question | loop | VARIATION (two real prices; changed: a yearly price reset, comparison stated by the source) |
| MON-20261230-002 | Why Do Generic Drugs Cost 80-85% Less? Same Medicine | 132 | stakes | question | payoff | EXPERIMENT (same product, two prices, one reason) |

70/20/10: neither channel has a PROVEN format of its own (section 0a), so borrowed formats are labelled VARIATION; 3 VARIATION and
2 EXPERIMENT in a 5-script batch. Section 0a exclusions respected: no "X Rules"/"X Explained" titles, no deadline or form
walk-throughs, no topic already published on either channel. Titles and hooks vary (title styles in the 8-video upload window:
number 4/8, question 3/8).

## Topics and competitor gaps
- BIZ-001: January 1, 2027 state minimum wage increases (seasonal, 2 days out). Gap: most clips list every state; this gives the
  biggest moves, tipped cash wages and the New York non-change.
- BIZ-002: 2027 state exempt salary thresholds (CA $72,384, WA $92,196). Gap: most clips cover only the federal threshold.
- BIZ-003: SAM.gov registration and renewal are free; paid sites charged $597. Gap: few clips name the fee and the free help routes.
- MON-001: Medicare Part B 2027 premium $202.90 -> $209.40, deductible $283 -> $292, vs the 3.6% COLA. Different topic from the
  Finance COLA video (FIN-20261208-002).
- MON-002: generics typically cost 80-85% less (FDA estimates, via FTC); same active ingredient; no repeat clinical trials.

## Sources (all fetched 2026-12-30 UTC)
- Polsinelli, Ogletree Deakins, Epstein Becker Green (2027 minimum wage and exempt-salary updates).
- GSA bulletin (SAM.gov always free), NBC News ($597 / $599, SBA and PTAC free help), SSA Ticket to Work bulletin (annual renewal, free).
- Federal Register CMS-8094-N (Part B 2027 premium, deductible, 3.2%), 401(k) Specialist (COLA comparison, first since 2023), KBTX.
- FTC Consumer Advice (80-85%), FDA Generic Drugs Q&A (same ingredients, standards, no repeat trials).
- Not usable: IRS self-employment tax page (fetch permission not granted; that topic was dropped), USDA AMS SAM page (robots.txt
  unreachable), DOL consolidated minimum wage table (stored copy predates January 2027; not cited).
- Left out: New York's proposed March 2027 increase (not enacted); Colorado and New York exempt lines in narration (on screen and
  in the description instead, to keep narration under 66 s).

## Gates
- `build_batch.py --lint`: 0 problems. Fixes during lint: word windows (150 -> 134, 148 -> 134, 121 -> 132, 149 -> 132), narration
  length (77 s and 85 s -> under 66 s by speaking fewer figures), titles over 60 characters, best-candidate titles (keyword in the
  first 40 characters), and title-style monoculture (number 8/8 -> 4/8 with question titles).
- `editorial_policy evaluate --apply-corrections`: all five AUTO_PASS, no warnings, no corrections. As in earlier batches the command
  re-applied an "Education only." correction to MON-20261120-003; that change is outside this batch and was not committed.
- Full test suite: 1205 passed.

## E7 endings
- Business: BIZ-002 loops back to the hook (California's $72,384 line); BIZ-001 and BIZ-003 end on the action.
- Money Systems: MON-001 loops back to the two prices; MON-002 ends on the action.
