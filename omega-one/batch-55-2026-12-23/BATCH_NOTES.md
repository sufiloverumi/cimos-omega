# Batch 55 (2026-12-23): 5 original scripts

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`) showed unrendered scripts 18/24 (plan target 16,
write_scripts true) and next_script_batch FAC 2, LUX 2, FIN 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal to
that plan. Content IDs: FAC-20261223-001/-002, LUX-20261223-001/-002, FIN-20261223-002. Every source was fetched in this run
(2026-12-23 UTC); every script figure appears in a fetched page's `supports` note, so no `computed` evidence entries were needed
and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| FAC-20261223-001 | DAAS-FACTS | Why ice is slippery (seasonal: icy sidewalks, rinks): skating works at -30°C; pressure can't lower the melting point below -22°C; Joly 1886, 466 atm, -3.5°C; friction (1939) fails for someone standing still; liquid-like surface layer, 12 nm at -24°C to 70 nm near melting (upper limit); cause still debated (most videos still teach pressure melting) | number / question / loop | Physics Today (2005); West Texas A&M (2013); Science News (2024); Quanta (2025) |
| FAC-20261223-002 | DAAS-FACTS | Venus morning star (seasonal: greatest western elongation Jan 3, 2027, about 47°): only seen east before sunrise or west after sunset; west of the Sun = morning star; about magnitude -4.5, brightest planet; 584-day cycle; predawn until late June/early July 2027 (Facts has no Venus video) | contrast / number / payoff | EarthSky; Star Walk; timeanddate; hemel.waarnemen.com |
| LUX-20261223-001 | DAAS-LUXURY | Harris Tweed Act 1993 (dated 20 July 1993): three-part statutory definition (handwoven by islanders at home in the Outer Hebrides, finished there, pure virgin wool dyed and spun there); Harris Tweed Authority succeeds the association formed in 1909, which registered the orb and Maltese cross mark that year (most videos show looms, skip the statute) | statement / question / loop | legislation.gov.uk s.7; legislation.gov.uk introduction and recitals |
| LUX-20261223-002 | DAAS-LUXURY | Stilton cheese PDO (seasonal: Christmas cheese board): can't be made in Stilton village (Cambridgeshire); three counties; PDO since 1996; pasteurized milk, cylinder never pressed, own crust, P. roqueforti, min 48% fat in dry matter; Defra rejected adding the village in October 2013; six major dairies, over a million cheeses a year | contrast / payoff / payoff | UK PDO specification (gov.uk); DairyReporter (24-Oct-2013); ITV News Central (22-Oct-2013); Slow Food Foundation |
| FIN-20261223-002 | DAAS-FINANCE | Estimated tax penalty safe harbor (seasonal: Jan 15, 2027 Q4 payment): $1,000 threshold; smaller of 90% of 2026 tax or 100% of 2025 tax; 110% if 2025 AGI over $150,000 ($75,000 MFS); file by Jan 31, 2027 and pay the rest instead; penalty figured per payment period, even with a refund (most videos skip the threshold, the smaller-of rule and the Jan 31 alternative) | stakes / number / loop | IRS Pub. 505 (2026); IRS estimated tax FAQs (reviewed 16-Oct-2026) |

Batch mix (with each channel's most recent earlier scripts up to 4, as build_batch checks it): no hook type, title style or
ending above half. E7: one of two FAC, one of two LUX and the FIN script end with a content-true loop callback (FAC-001 "So at
minus 30, it isn't pressure that lets skaters glide; it's that layer."; LUX-001 "So every genuine length starts the same way:
handwoven by islanders in their own homes."; FIN-002 "So check last year's return, and the safe harbor tells you what to
pay."); FAC-002 and LUX-002 end on a payoff. Tier C (FIN): IRS sources only, narrator, spoken "This is education, not advice.",
"Education only" in the description, no guarantees.

Fixes during gates: first drafts were over the word window (148 / 140 / 142 / 146); Wikipedia sources tripped
WEAK_SOURCE_PRESENT on both Luxury scripts, so Harris Tweed now rests on the two legislation.gov.uk pages (the 2009/2012 output
figures and the HTA inspection line were removed) and Stilton's village, 2013 and dairy facts were re-sourced to DairyReporter,
ITV and Slow Food (Huntingdonshire, the 1966 trade mark and "six licensed dairies by September 2016" were dropped: no non-weak
fetched page stated them). `PKG_TITLE_NOT_BEST_CANDIDATE` picked the LUX-001, LUX-002 and FIN titles (FIN primary query is now
"estimated tax penalty").

Left out because no fetched page stated it verbatim or sources conflicted: the exact time of Venus's elongation (17:58 UTC vs
19 UTC), its magnitude beyond "about -4.5" (sources give -4.3 to -4.6), why Venus is so bright; Faraday's date (1842 / 1850 /
1859 across sources); the penalty rate (Form 2210 instructions and Form 1040-ES could not be fetched); the farmer/fisher
two-thirds rule; the treadle-loom rule (secondary source only); Stilton maturation (sources conflict).

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no blocking,
warnings or corrections for all five (it again proposed a change on the unrelated MON-20261120-003; not committed);
`build_batch.py --check` in sync; full test suite run before commit.
