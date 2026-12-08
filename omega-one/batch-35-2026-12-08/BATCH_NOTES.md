# Batch 35 (2026-12-08): 12 original scripts, 2 per channel

Written by the scheduled script-writer run because `render_request plan` reported unrendered scripts at 2/24
(`write_scripts: true`, `next_script_batch` = 2 per channel; priority Business, Facts, Finance, Money Systems, Luxury, Tech).
State: PREPARED_UNREVIEWED, publish_authorized false. Rendering follows the normal render-request path; nothing here
schedules or publishes. `build_batch.py` takes its per-channel counts from `PER_CHANNEL` (the plan's `next_script_batch`).

| Channel | Topics |
| --- | --- |
| DAAS-Business | Bonus withholding 22% flat / 37% above $1 million, aggregate method, FICA 7.65% (IRS Pub 15, Patriot Software); EIN is free from the IRS, 15-minute timeout, one per responsible party per day (IRS, Taxpayer Advocate Service) |
| DAAS-Facts | Poinsettias: 22,793 exposures, no deaths; 1919 Honolulu origin and 1944 book (NYBG, Poison Control, Illinois Extension); reindeer eyes gold in summer, blue in winter (Science News on Proc. R. Soc. B 2013, UCL) |
| DAAS-Finance | Capital loss deduction capped at $3,000 ($1,500 MFS), carryover, Kiplinger worked example (IRS Topic 409, Kiplinger); Social Security COLA 2027 3.6%, about $75/month, SSI Dec 31, 2026 (SSA press release, SSA advocates update) |
| The Money Systems | Unordered merchandise may be kept (39 U.S.C. 3009) and brushing/QR risk (USPIS, FTC synopsis, FTC alert); deferred interest vs 0% APR, CFPB $400 TV example ($100 left costs $165) (CFPB blog, CFPB release) |
| DAAS-Luxury | Bourbon standard of identity: US-only, 51% corn, 160/125/80 proof, no coloring, straight = 2 years (27 CFR 5.143 via Cornell LII, 27 CFR 5.22 2017 edition via govinfo); gold vermeil: sterling base, 10K gold, 2.5 microns (16 CFR 23.4 via Cornell LII and eCFR.io, Luxe Digital for 0.5-micron plating) |
| DAAS-Tech | U.S. Cyber Trust Mark: voluntary FCC label, NIST criteria, scan for support period (White House archive, Infosecurity Magazine); unknown tracker alerts on iOS 14.5/17.5 and Android 6.0+, 10-second manual scan (Apple Newsroom, Apple Support, Android Help) |

Gates passed (`build_batch.py --lint` = 0 problems): job_spec (2+ distinct sources each), content package, duplicate audit,
word window (130-138; Money Systems <= 134), editorial-v1 AUTO_PASS 12/12 with no warnings (every figure traced to a fetched
source; no `computed` evidence entries were needed, so `omega-one/policy/` is untouched), growth lint (hooks <= 20 words;
hook mix statement 4 / contrast 3 / number 3 / stakes 2; title mix number 6 / payoff 4 / question 2), packaging (each shipped
title is the best-scoring candidate), and a viewer question in every description.
`editorial_policy evaluate --apply-corrections` also returned AUTO_PASS with no warnings for all 12; its unrelated
correction to an older job (MON-20261120-003) was not committed.

E7: exactly one loop ending per channel (BIZ-002, FAC-001, FIN-002, MON-002, LUX-002, TEC-002); the others end on a viewer
question (BIZ-001, FAC-002, FIN-001, MON-001, LUX-001) or the payoff (TEC-001).

Sources were fetched on 2026-12-08 (UTC). Left out because a fetched page did not state them or could not be fetched: the
FCC Cyber Trust Mark page and the CACM article (fetch errors; the Tech script uses only the White House and Infosecurity
pages), the QR-code/registry details and any support-period length for the mark, the eCFR bourbon page (fetch error; Cornell
and govinfo copies used), the 1964 "distinctive product" resolution (Wikipedia not read), the enactment year of 39 U.S.C. 3009,
the reindeer study authors and wavelengths (PubMed blocked), any fixed poisonous dose for children, the IRS Pub 15 statement
that withholding is not the final tax (taken from Patriot Software instead), and the fax/mail EIN timings (cut for length).
The CFPB deferred-interest pages are archived 2017 content; the script presents their example as the CFPB's illustration.
