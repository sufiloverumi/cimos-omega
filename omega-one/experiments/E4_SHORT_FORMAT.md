# Experiment E4: 30-45 s Shorts vs the 50-60 s format

Status: **STARTED 2026-12-07.** The owner reports setting `OMEGA_AUTO_EDITORIAL` to `v3:f475f7378310`. Wave 1 render
request `ops/render-requests/R-20261207-101-e4-wave1.json` filed. Activation is verified when the production ledger's
editorial records show `policy: editorial-v3` and the wave-1 shorts pass (the agent sandbox cannot read Actions variables).

## Question
Do 30-45 s videos earn more views per video at equal age than our 50-60 s videos on the same channel? Once YouTube
Analytics is authorized, the comparison also covers percentage viewed and subscribers gained.

## Design
- **Arms:** `short_30_45` (78-100 words, about 32-41 s at Kokoro speed 0.92) vs `standard` (130-138 words, 50-60 s).
- **Pairing:** each short video is paired with a standard video on the **same channel and the same Pacific day**.
  Each channel keeps 2 slots per day, so one slot carries the short and the other the regular video. This controls
  for channel, topic season and day-to-day traffic.
- **Size:** 2 waves of 6 (one per channel), giving 12 pairs. A verdict needs at least 10 pairs observed at the same
  milestone.
- **Judgement:** `growth.compare_paired` compares views at the same age (24 h, then 72 h, then 7 d). It uses an
  exact two-sided sign test with alpha 0.05; ties are dropped. Short wins only if it beats its pair clearly more often
  than chance. Otherwise the result is NO_CLEAR_DIFFERENCE and the standard format stays.
- **Content:** each pilot script follows every growth rule (fact, stake or number hook; payoff title; specific follow
  line) and is fully sourced. The format is the only planned difference; topic differences are balanced by pairing
  within a channel and day.

## Wave 1 (prepared 2026-12-03; `omega-one/experiments/E4/jobs/`)
| Content | Channel | Title | Words |
|---|---|---|---|
| FAC-20261203-101 | DAAS-Facts | The Shortest Day Isn't the Coldest. Here's Why | 99 |
| TEC-20261203-101 | DAAS-Tech | 128 GB Phone Shows 119? Gigabytes vs Gibibytes | 87 |
| FIN-20261203-101 | DAAS-Finance | FSA Deadline: Use It, Carry It Over, or Lose It | 94 |
| BIZ-20261203-101 | DAAS-Business | Paid a Freelancer? The January 31 Form 1099-NEC Deadline | 97 |
| MON-20261203-101 | Money Systems | Escrow Shortage Letter? The 12-Month Repayment Rule | 98 |
| LUX-20261203-101 | DAAS-Luxury | Only About 5% of Swiss Watches Are COSC Chronometers | 98 |

Every source was fetched on 2026-12-03 (NIST, IRS, OPM, CFPB and Regulation X, AIP, Live Science, HPE, Time+Tide,
MR PORTER). `build_pilot.py --lint` results:
- job spec, content-intel package, duplicate audit and growth lint: 0 problems;
- editorial screening against the **active** policy: blocked only by `FORMAT_NOT_AUTHORIZED_BY_POLICY` (fail-closed proven);
- editorial screening with the format allowed in memory: 6/6 AUTO_PASS, 0 warnings.

## Wave 2 (prepared 2026-12-08; same builder, same gates)
Activation verified: the six wave-1 editorial records read `policy: editorial-v3`, `AUTO_PASS`, released by ops run
47948618810; wave 1 is scheduled on the regular FIFO slots (Dec 11-12 PT).

| Content | Channel | Title | Words |
|---|---|---|---|
| FAC-20261208-101 | DAAS-Facts | Why Onions Make You Cry: An Enzyme Makes a Gas | 93 |
| TEC-20261208-101 | DAAS-Tech | USB-C Is Now the Law in the EU, Laptops Included | 95 |
| FIN-20261208-101 | DAAS-Finance | BNPL Loans: Four Payments, Often With Late Fees | 95 |
| BIZ-20261208-101 | DAAS-Business | Hobby or Business? The IRS Weighs 11 Factors | 93 |
| MON-20261208-101 | Money Systems | Mortgage Points: One Point Costs 1% of the Loan | 100 |
| LUX-20261208-101 | DAAS-Luxury | Diamond Carat Weight: One Carat Is Only 0.2 Grams | 96 |

Every source was fetched on 2026-12-08 (Library of Congress, Live Science, European Commission, CFPB, IRS, GIA).
`build_pilot.py --lint`: 0 problems; active policy (editorial-v3) 6/6 AUTO_PASS. Items carry their own `created`
date so wave-1 jobs stay byte-identical (`--check` OK for all 12).

## Wave 3 (prepared 2026-12-22; same builder, same gates, animated style)
| Content | Channel | Title |
|---|---|---|
| FAC-20261222-101 | DAAS-Facts | Why Blue Fireworks Are the Hardest Color to Make |
| LUX-20261222-101 | DAAS-Luxury | Champagne Cork Speed: Up to 50 MPH if It's Warm |

Best before New Year's Eve. Early read on 2026-12-22, unpaired and small: 9 short videos had a median of 31 views at 72 h and
58 percent viewed; 66 standard videos since Dec 8 had 14 views and 44 percent. This is a reason to continue, not a verdict.
These two also carry the animated style, so compare them with other animated videos only.

## Safety
- Code: `cimos_control/duration_profile.py`. Standard videos keep exactly the 50-60 s gate (full test suite unchanged).
- The pilot jobs are in no batch manifest, so automatic replenishment can never render them. A test enforces this.
- A short video can never be released, scheduled or published unless the active editorial policy lists the format.

## The owner decision (one setting, reversible)
`omega-one/policy/editorial_policy_v3.json` is identical to editorial-v2 except `allowed_formats: ["short_30_45"]`.
A script check confirms every other rule matches v2.
- **To start E4:** set repository variable `OMEGA_AUTO_EDITORIAL` to `v3:f475f7378310` (Settings → Secrets and
  variables → Actions → Variables).
- **To stop E4 at any time:** set it back to `v2:fbec29816dd0`. Every standard video is unaffected either way.

## After the switch (automatic, no further approvals)
1. The scheduled operations run files one render request listing the 6 wave-1 jobs by path, then a reconcile.
   Editorial-v3 screens them, and they take normal FIFO slots on their channels.
2. It prepares wave 2 (6 more) with the same builder.
3. Daily: `growth.compare_paired` at 24 h / 72 h / 7 d. You are notified only when a verdict is reached.
4. If short wins, a PR proposes making it a regular format share; that change is yours. If not, E4 closes and the
   pilot jobs stay as evidence.
