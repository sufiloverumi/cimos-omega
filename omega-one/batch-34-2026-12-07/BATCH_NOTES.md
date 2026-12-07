# Batch 34 (2026-12-07): 12 original scripts, 2 per channel

Written by the scheduled operations run under GROWTH MODE because unrendered scripts fell to 11 (< 12).
State: PREPARED_UNREVIEWED, publish_authorized false. Rendering follows the normal render-request path; nothing here
schedules or publishes.

| Channel | Topics |
| --- | --- |
| DAAS-Facts | Earliest sunset comes ~December 8, before the solstice (EarthSky, timeanddate); Geminids 2026 from asteroid 3200 Phaethon (NASA Science, NASA blog) |
| DAAS-Tech | FBI PSA on end-of-life routers, 2010-or-earlier cut-off (FBI IC3 I-050725-PSA, Bitdefender); UK default-password ban since 29 April 2024 (GOV.UK x2) |
| DAAS-Finance | 2027 401(k) limits $25,500 / $8,500 / $11,750 (IRS IR-2026-136, CPA Practice Advisor); 2026 IRA contributions until April 15, 2027 (IRS, Vanguard) |
| DAAS-Business | Staff holiday party 100% deductible exception (IRS IR-2020-225, Journal of Accountancy); IRS record retention 3/4/6/7 years (IRS, U.S. Chamber) |
| The Money Systems | Debit card liability tiers $0/$50/$500/unlimited (FTC, CFPB Reg E, Ohio AG); free credit freezes since 2018 (FTC x2) |
| DAAS-Luxury | Scotch age statement = youngest whisky (Scotch Whisky Regulations 2009 reg 12, DLA Piper); sterling 925 vs coin 900 (16 CFR 23.5 via eCFR and govinfo) |

FIN-20261207-001 is the shorter rewrite of FIN-20261205-001 (59.65 s narration at the 1.10 speed clamp, over the 59 s gate;
isolated by PR #143). The rewrite removes the four IRA dollar figures (the longest spoken stretch), is reworded (the
near-duplicate audit against the held job passes) and keeps the same IRS figures. FIN-20261205-001 stays isolated; it is not
retired here.

Gates passed (`build_batch.py --lint` = 0 problems): job_spec (2+ distinct sources each), content package, duplicate audit,
word window (130-138; Money Systems <= 134), editorial-v1 AUTO_PASS 12/12 with no warnings (every figure traced to a source
or a `computed` evidence entry: FIN-001 25500-24500, LUX-002 925/1000), growth lint (hooks <= 20 words; hook mix number 5 /
contrast 3 / stakes 3 / statement 1; title mix number 5 / question 4 / payoff 3), packaging (each shipped title is the
best-scoring candidate), and a viewer question in every description.

E7: exactly one loop ending per channel (FAC-001, TEC-001, FIN-002, BIZ-002, MON-002, LUX-001); the others end on a
viewer question (5) or the payoff (TEC-002).

Sources were fetched on 2026-12-07. Left out because a fetched page did not state them or could not be fetched: EE bond
rules (TreasuryDirect pages were not reachable, so that topic was dropped), malware names other than TheMoon (only the
Bitdefender summary names them), the size of the daily solar-noon shift, any "tell your provider the tax year" step for
prior-year IRA deposits (no fetched source states it), and the oak-cask requirement for Scotch (DLA Piper's page does not
mention oak). The IRS meals release is marked historical; the holiday-party exception is taken from the Journal of
Accountancy worked example, and the script tells viewers to confirm with a tax professional.
