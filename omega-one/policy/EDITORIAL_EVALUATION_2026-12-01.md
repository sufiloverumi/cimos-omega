# editorial-v1 evaluation: initial batch (2026-12-01)

Policy token: `v1:eeb6d2e42fe4`. Deterministic run, offline: no AI or API calls, no re-renders, $0.

Scope: 43 prepared jobs. That is 24 rendered videos, 18 unrendered batch-24 scripts and the FAC-20261128-001 pilot. Media checks here use the production ledger (an entry exists only after the technical, final-AV and audio gates passed). In CI, the automated path also reads each render's QA record and blocks material audio warnings.

**Result: 41 AUTO_PASS, 0 AUTO_CORRECT, 2 ESCALATE.**

## Escalated (genuine findings)

| Content ID | Rendered | Reason |
|---|---|---|
| MON-20261120-003 | yes | METADATA_FIX_NEEDS_RERENDER_RECORD [('description', 'append', ' Education only.')] |
| FAC-20261128-001 | no | CTA_NAMES_WRONG_CHANNEL want 'Follow DAAS Facts' |

## Pre-release samples (tier C, 1 in 3; a human checks these before release)

FIN-20261120-001, FIN-20261120-002, MON-20261120-001, MON-20261120-002, FIN-20261201-002, MON-20261201-004

## Post-publication samples (tier A 1 in 10, tier B 1 in 5)

BIZ-20261120-003, TEC-20261201-003, TEC-20261201-004

## How the finance items reached AUTO_PASS

First pass: 11 escalations, 9 of them tier C. They cleared only through evidence the engine re-checks itself (`omega-one/policy/editorial_evidence.json`):
- **Worked examples:** each calculation is re-run and the stated result must match within 2%, for example the SEC fee illustration `100000*(1+(4-0.25)/100)**20` = $208,815, stated as about $208,000. Hypothetical input values count only as inputs to a verified calculation.
- **Official sources added for three items:** the SEC Investor.gov real-return glossary (FIN-20261120-002), the Nebraska Department of Banking and Finance Rule of 72 page (FIN-20261201-004), and USU Extension plus a CFPB spending-tips sheet (MON-20261201-001).
No script, rendered video or job file was changed.

## All items

| Content ID | Tier | Decision | Warnings |
|---|---|---|---|
| BIZ-20261120-001 | B | AUTO_PASS | 6 |
| BIZ-20261120-002 | B | AUTO_PASS | 5 |
| BIZ-20261120-003 | B | AUTO_PASS | 5 |
| FAC-20261120-001 | A | AUTO_PASS | 0 |
| FAC-20261120-002 | A | AUTO_PASS | 0 |
| FAC-20261120-003 | A | AUTO_PASS | 0 |
| FIN-20261120-001 | C | AUTO_PASS | 0 |
| FIN-20261120-002 | C | AUTO_PASS | 0 |
| FIN-20261120-003 | C | AUTO_PASS | 0 |
| LUX-20261120-001 | A | AUTO_PASS | 0 |
| LUX-20261120-002 | A | AUTO_PASS | 0 |
| LUX-20261120-003 | A | AUTO_PASS | 0 |
| MON-20261120-001 | C | AUTO_PASS | 0 |
| MON-20261120-002 | C | AUTO_PASS | 0 |
| MON-20261120-003 | C | ESCALATE | 0 |
| TEC-20261120-001 | A | AUTO_PASS | 0 |
| TEC-20261120-002 | A | AUTO_PASS | 0 |
| TEC-20261120-003 | A | AUTO_PASS | 0 |
| BIZ-20261201-001 | B | AUTO_PASS | 0 |
| BIZ-20261201-002 | B | AUTO_PASS | 2 |
| BIZ-20261201-003 | B | AUTO_PASS | 2 |
| BIZ-20261201-004 | B | AUTO_PASS | 0 |
| FAC-20261201-001 | A | AUTO_PASS | 2 |
| FAC-20261201-002 | A | AUTO_PASS | 0 |
| FAC-20261201-003 | A | AUTO_PASS | 0 |
| FAC-20261201-004 | A | AUTO_PASS | 0 |
| FIN-20261201-001 | C | AUTO_PASS | 0 |
| FIN-20261201-002 | C | AUTO_PASS | 0 |
| FIN-20261201-003 | C | AUTO_PASS | 0 |
| FIN-20261201-004 | C | AUTO_PASS | 0 |
| LUX-20261201-001 | A | AUTO_PASS | 0 |
| LUX-20261201-002 | A | AUTO_PASS | 0 |
| LUX-20261201-003 | A | AUTO_PASS | 0 |
| LUX-20261201-004 | A | AUTO_PASS | 0 |
| MON-20261201-001 | C | AUTO_PASS | 0 |
| MON-20261201-002 | C | AUTO_PASS | 0 |
| MON-20261201-003 | C | AUTO_PASS | 0 |
| MON-20261201-004 | C | AUTO_PASS | 0 |
| TEC-20261201-001 | A | AUTO_PASS | 0 |
| TEC-20261201-002 | A | AUTO_PASS | 0 |
| TEC-20261201-003 | A | AUTO_PASS | 0 |
| TEC-20261201-004 | A | AUTO_PASS | 0 |
| FAC-20261128-001 | A | ESCALATE | 3 |
