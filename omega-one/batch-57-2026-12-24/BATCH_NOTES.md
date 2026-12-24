# Batch 57 (2026-12-24): 2 original scripts (FAC 1, LUX 1)

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`, 2026-12-24 08:24 UTC): unrendered scripts 21/24
(target 16), `write_scripts` true, `next_script_batch` = {DAAS-FACTS: 1, DAAS-LUXURY: 1}. State of both jobs: PREPARED_UNREVIEWED.
No metered work, no publishing, `omega-one/policy/` untouched (every figure is copied from a fetched page; 0 computed evidence entries).

| Content ID | Title | Words | Hook | Title style | Ending |
|---|---|---|---|---|---|
| FAC-20261224-001 | Why New Year Is January 1: A Roman Law From 153 BC | 138 | number | number | payoff |
| LUX-20261224-001 | Traditional Balsamic Costs $50: Why It Ages 12 Years | 137 | stakes (price in first 4 words; scene 1 text 4 words) | number | payoff |

## Topics and competitor gaps
- FAC: New Year's Eve in 7 days. Facts covered the ball drop and the 1582 skipped days, never why the year starts on January 1.
  Gap: most origin videos credit Caesar alone and skip the 153 BC consular law and the March clue in September-December.
- LUX: holiday food gifts; Luxury pattern "one object, why it costs what it does". Luxury has covered Parmigiano, Stilton and
  Iberico, never balsamic. Gap: most balsamic videos are recipes or taste tests that skip the 12-year legal minimum, the must-only
  rule and DOP vs IGP.

## Sources (all fetched 2026-12-24 UTC)
- FAC: History.com (new-year-march-ancient-rome); Encyclopaedia Romana, University of Chicago (consuls); National Geographic (the new
  year once started in March); Live Science (why does the new year start on January 1st). Left out: NatGeo dates Caesar's reform
  to 45 BC and Live Science dates Gregory to "the 1570s"; the script uses 46 BC (History.com, Live Science) and 1582 (History.com,
  NatGeo). "Britain and its colonies" is not stated; the script says "England and the American colonies" as Live Science does.
- LUX: Consorzio Aceto Balsamico Tradizionale di Modena, product specifications and "the product" page; Atlas Obscura (price, IGP).
  Left out: Decanter and Atlas Obscura place production in Modena and Reggio Emilia, which conflicts with the Modena DOP
  specification; the script covers the Modena DOP only. No DOP recognition date, cask count, wood list or IGP 60-day figure is
  stated because no fetched page states them.

## Gates
- `build_batch.py --lint`: 0 problems (job_spec, content package, duplicate audit, word window, editorial AUTO_PASS with no
  warnings, growth lint with the per-channel upload window, plan check).
- `editorial_policy evaluate --apply-corrections`: both jobs AUTO_PASS, no warnings, no corrections. The command also re-applied an
  "Education only." correction to the older MON-20261120-003; that change is outside this batch and was not committed.
- Title fixes during lint: FAC took the packaging scorer's best candidate; LUX moved the price stake into the first 30 characters.

## E7 endings
Both end on a payoff. The three most recent FAC scripts hold 2 loops (FAC-20261222-101, FAC-20261223-001) and the three most
recent LUX scripts hold 2 loops (LUX-20261222-101, LUX-20261223-001), so each channel's upload window stays at 2 loops of 4.
