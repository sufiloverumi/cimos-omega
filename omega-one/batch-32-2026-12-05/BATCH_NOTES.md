# Batch 32 (2026-12-05): 12 original scripts, 2 per channel

Written by the scheduled operations run under GROWTH MODE because unrendered scripts fell to 8 (< 12).
State: PREPARED_UNREVIEWED, publish_authorized false. Rendering follows the normal render-request path; nothing here
schedules or publishes.

| Channel | Topics (backlog / seasonal angle) |
| --- | --- |
| DAAS-Facts | 1582: ten days dropped from the calendar (Britannica); leap seconds retired by 2035 (2022 BIPM vote) |
| DAAS-Tech | Gift-card payment demands are always a scam (FTC); SIM swap fraud (FCC) |
| DAAS-Finance | 2027 401(k) $25,500 / IRA $7,500 / catch-ups (IRS IR-2026-136); 2026 gift exclusion $19,000 (IRS IR-2025-103) |
| DAAS-Business | BOI: US-created companies exempt since FinCEN's 2025-03-21 interim final rule; break-even worked example (SBA formula) |
| The Money Systems | Debit/ATM overdraft fees need your opt-in (CFPB); 21-day statement rule and 5 p.m. cutoff (CFPB, OCC) |
| DAAS-Luxury | EU ban on destroying unsold clothes (European Commission); UK hallmark weight thresholds (GOV.UK, Hallmarking Act 1973) |

Gates passed (`build_batch.py --lint` = 0 problems): job_spec, content package, duplicate audit, word window (130–138;
Money Systems ≤134), editorial review AUTO_PASS with no warnings (every figure traced to a source or a `computed`
evidence entry), growth lint (hooks ≤20 words; no generic question hooks; hook mix number 4 / contrast 4 / stakes 2 /
statement 2; title mix question 5 / number 4 / payoff 2 / descriptive 1), packaging (each shipped title is the
best-scoring candidate of 4), and a viewer question in every description.

E7: exactly one loop ending per channel (FAC-001, TEC-001, FIN-002, BIZ-002, MON-002, LUX-002); the others end on a
viewer question (5) or the payoff (TEC-002).

Sources were fetched on 2026-12-05. Facts deliberately left out because the page could not be fetched or did not state
them: the eCFR text of 12 CFR 1005.17 (robots block; the CFPB circular is used instead), IRS Notice 2026-66 and the IRS
gift-tax FAQ (fetch blocked; the IRS news releases are used instead), the 2027 gift exclusion (only a secondary source),
the 21-day figure for Britain's 1752 switch, and carrier-specific SIM-swap protections.
