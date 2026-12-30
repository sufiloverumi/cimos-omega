# Batch 50 (2026-12-22): 10 original scripts

Scheduled script-writer run. `render_request plan` (ledgers from `omega-ledger`) showed unrendered scripts 14/24 and
next_script_batch MON 2, FAC 2, LUX 2, TEC 2, FIN 1, BIZ 1 (script_priority order). `build_batch.py` uses PER_CHANNEL equal
to that plan. Content IDs continue at -003 because batch 49 used 20261222-001/-002. Every source was fetched in this run
(2026-12-22 UTC); every script figure appears in a fetched page's `supports` note, so no `computed` evidence entries were
needed and omega-one/policy/ is untouched.

| ID | Channel | Topic (competitor gap) | Hook / title / ending | Sources |
|---|---|---|---|---|
| MON-20261222-003 | MONEY-SYSTEMS | Debt-to-income ratio: CFPB's own example ($1500 + $100 + $400 = $2,000 on $6,000 = 33%); 36% homeowner guide, some lenders to 43%, renters 15-20% (most posts call 43% a law) | number / number / payoff | CFPB Ask CFPB (DTI); CFPB Your Money, Your Goals DTI tool |
| MON-20261222-004 | MONEY-SYSTEMS | Two mortgage clocks: 3-page Loan Estimate within 3 business days of application; 5-page Closing Disclosure 3 business days before closing; don't close without it (most posts cover only one form) | stakes / question / loop | CFPB Ask CFPB (Loan Estimate; Closing Disclosure); CFPB blog |
| FAC-20261222-003 | DAAS-FACTS | Quadrantids 2027: ~100/hour but a 4-6 hour peak, 3:30 UTC Jan 4, crescent Moon, asteroid 2003 EH1, Quadrans Muralis (1795-1922) | contrast / number / payoff | EarthSky (Dec 18, 2026); Star Walk |
| FAC-20261222-004 | DAAS-FACTS | Ball drop began as a navigation time ball: Portsmouth 1829, Greenwich 1833 (1 p.m.), New York 1877; 1907 ball 700 lb, 100 bulbs; skipped 1942-43 | statement / payoff / loop | South Street Seaport Museum; Smithsonian; NPR |
| LUX-20261222-003 | DAAS-LUXURY | Champagne's 14 official bottle sizes (Comité Champagne), 20 cl quart to 30 L Melchizedek (~40 bottles); 750ml standard since 1866 | number / number / payoff | Comité Champagne factsheet; Decanter |
| LUX-20261222-004 | DAAS-LUXURY | Kobe beef is a certification: Tajima lineage born in Hyogo, heifer/steer, 10-digit ID, Hyogo slaughter, BMS 6+, quality 4+, yield A/B, 499.9 kg cap, chrysanthemum stamp, first export Feb 2012 | contrast / payoff / loop | Kobe Beef Association criteria, bylaws, FAQ |
| TEC-20261222-003 | DAAS-TECH | Toll smishing: IC3 PSA (2,000+ complaints, 3+ states, $12.51 + $50.00 late fee), 10,000+ domains, reply-Y trick, IC3 steps | stakes / question / payoff | FBI IC3 PSA I-041224; AP via ABC News; Infosecurity Magazine |
| TEC-20261222-004 | DAAS-TECH | Tech-support pop-ups: real ones never ask you to call; remote access, gift cards/crypto; FTC case $27-$58 + $199-$499, $26M refunds | contrast / payoff / loop | FTC tech support scams page; FTC alerts (Apr 2025, Mar 2024) |
| FIN-20261222-003 | DAAS-FINANCE | Mandatory Roth catch-up (T21 priority 4): over $155,000 of 2026 wages from the plan's employer means 2027 catch-ups must be Roth; $25,500 + $8,500 = $34,000; $11,750 at 60-63 | number / question / payoff | IRS Notice 2026-66; IRS IR-2026-136; IRS IR-2025-91; Current Federal Tax Developments |
| BIZ-20261222-003 | DAAS-BUSINESS | Social Security wage base 2027 $192,300 (was $184,500); max $11,922.60 each (+$483.60); 12.4% self-employed; Medicare 1.45% uncapped; extra 0.9% over $200,000 | number / number / payoff | SSA OACT; PayrollOrg; The Tax Adviser |

Batch mix: hooks number 4, contrast 3, stakes 2, statement 1; titles number 4, question 3, payoff 3; endings payoff 6,
loop 4. E7: each two-script channel (MON, FAC, LUX, TEC) has exactly one loop ending. FIN carries the spoken
"This is education, not advice." and "Education only" in the description (also added to both MON descriptions); Finance
and Money Systems use a narrator only.

Titles: `PKG_TITLE_NOT_BEST_CANDIDATE` picked the shipped title for FAC-004 and TEC-004 (both accurate). For MON-004, LUX-004,
TEC-003 and BIZ-003 higher-scoring number or "Explained" candidates were reworded instead of shipped, because shipping them
would have made the batch 7/10 number titles.

Time-sensitive: FAC-20261222-003 (Quadrantids, peak Jan 3-4, 2027) and FAC-20261222-004 / LUX-20261222-003 (New Year's Eve)
should publish before January 4; review FAC-003 before publication if it slips past that date.

Left out because no fetched page stated it, or sources conflicted: the 43% qualified-mortgage rule (not on the fetched CFPB
pages; stated only as "some lenders will go up to 43 percent or higher"); what counts as a mortgage application and the
triggers for a new three-day wait; that the Roth test uses FICA (Box 3 vs Box 5) wages (the notice says only "wages";
the script says "2026 wages from the employer sponsoring your plan"); Salomon 18 L vs Decanter's Solomon 20 L and Souverain
sizes (conflict, omitted); the number of Kobe cattle certified per year (Association FAQ ~5,500 vs Wikipedia ~3,000;
Wikipedia also dropped as a weak source); Quadrantid rate 120/hour (Star Walk) vs ~100 (EarthSky; the script uses 100);
Wauchope's 1818 concept date (Smithsonian) vs the 1829 Portsmouth ball (the script uses 1829). The FTC business-guidance
tech support page and the ANA Kobe page failed to fetch and were not used.

Gates: `build_batch.py --lint` = 0 problems; `editorial_policy evaluate --apply-corrections` = AUTO_PASS with no blocking,
warnings or corrections for all 10 (it again proposed a change on the unrelated MON-20261120-003; not committed);
`build_batch.py --check` in sync; full test suite run before commit.
