# Batch 33 (2026-12-06): 12 original scripts, 2 per channel

Written by the scheduled operations run under GROWTH MODE because unrendered scripts fell to 10 (< 12).
State: PREPARED_UNREVIEWED, publish_authorized false. Rendering follows the normal render-request path; nothing here
schedules or publishes.

The GROWTH_MODE.md section 7 backlog and the research/LATEST.md gap list were fully used by batches 30-32, so these are
new seasonal (December/January) topics from the channel mandates, each with an angle the existing Shorts in the niche
leave out (one exact rule or number from a regulator or primary source).

| Channel | Topics |
| --- | --- |
| DAAS-Facts | Earth is closest to the Sun in early January (NASA APOD, EarthSky); why snowflakes have six sides (SciJinks, Smithsonian) |
| DAAS-Tech | QR code scam stickers on parking meters (FTC, Dec 2023); smart TV viewing data: the 2017 VIZIO $2.2 million settlement (FTC) |
| DAAS-Finance | I bonds: $10,000 yearly limit, 1-year lock, 3-month penalty (TreasuryDirect); Saver's Credit 50/20/10% (IRS) |
| DAAS-Business | 2026 mileage rate 72.5 cents and the first-year rule (IRS IR-2025-128); $25 business gift limit (IRS FAQ / Pub 463) |
| The Money Systems | Gift cards: 5-year expiry floor and 12-month fee rule (CFPB, Federal Reserve); 60-day billing dispute deadline (FTC) |
| DAAS-Luxury | Cognac VS/VSOP/XO minimum ages and the 2018 XO change (Cognac.com, Difford's); lab-grown diamond labelling (FTC Jewelry Guides) |

Gates passed (`build_batch.py --lint` = 0 problems): job_spec (2 distinct sources each), content package, duplicate
audit, word window (130–138; Money Systems ≤134), editorial review AUTO_PASS with no warnings (every figure traced to a
source or a `computed` evidence entry), growth lint (hooks ≤20 words; hook mix number 4 / contrast 3 / stakes 3 /
statement 2; title mix number 5 / question 5 / payoff 2), packaging (each shipped title is the best-scoring candidate
of 4), and a viewer question in every description.

E7: exactly one loop ending per channel (FAC-001, TEC-001, FIN-002, BIZ-002, MON-002, LUX-001); the others end on a
viewer question (5) or the payoff (TEC-002).

Sources were fetched on 2026-12-06. Facts deliberately left out because the fetched page did not state them or they
were stale: current I bond rates (TreasuryDirect's page showed a 2022 rate), Saver's Credit income limits for 2025/2026
(the IRS page's table is for 2024; the script tells viewers to check the current table), EarthSky's mile-difference
figure (inconsistent with its own 3% figure; NASA's two km distances are used instead), the "company gift counts toward
the individual" rule (Publication 463 itself could not be fetched), and a mandatory reading of the jewelry descriptors
(JCK reports them as recommended, so the script says the Guides "call for" them).
