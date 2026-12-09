# L2 and L3 preparation (facts verified 2026-12-08; full storyboards follow the L1 pattern)

Shorts come first. Each pilot renders only when Shorts stock is at least 48 publish-ready AND 24 scripts. Storyboards are
built with `build_story.py`, where every figure is computed; they are validated by `cinema validate`; and they get the
same joint review as L1. The L1 lessons are applied from the start:
- a progress card at each calculation chapter;
- no prop-less calculation scenes;
- acronyms never directly after "or";
- text sizes at the mobile minimums;
- three packaging options.

## L2 · DAAS-Finance · Penn · due Dec 15
**Working title (search):** "2027 401(k), IRA and HSA Limits, Explained With One Household's Numbers"
**Angle:** one hypothetical two-earner household fills its tax-advantaged space in order. The hook is the total yearly
room (computed below), not a promise of returns. Education only; no product recommendation; no "guaranteed".

| 2027 figure (official) | Value | Source |
|---|---|---|
| 401(k)/403(b)/457/TSP employee deferral | $25,500 (2026: $24,500) | IRS IR-2026-136, Nov 12 2026; Notice 2026-66 |
| Catch-up, age 50+ | $8,500 (total $34,000) | same |
| Higher catch-up, ages 60–63 | $11,750 | same (as reported by PSCA/Ascensus; confirm in Notice 2026-66 before render) |
| IRA contribution limit | $7,500, unchanged; IRA catch-up $1,100 | IRS IR-2026-136 |
| Roth IRA phase-out, single / HoH | $158,000–$173,000 | IRS release (as reported by PLANSPONSOR); confirm MFJ range in the release before render |
| Traditional IRA deduction phase-out, MFJ, contributor covered at work | $133,000–$153,000 | IRS IR-2026-136 |
| HSA self-only / family | $4,500 / $9,000; age 55+ catch-up $1,000 | IRS Rev. Proc. 2026-24 |

**Worked example (hypothetical, both earners under 50, family HDHP):**
2 × $25,500 + 2 × $7,500 + $9,000 = **$75,000 of tax-advantaged room in 2027**.

**Chapters:**
1. The $75,000 number.
2. 401(k): the biggest bucket.
3. The match comes first. This is a general principle; no specific match is assumed.
4. IRA: traditional vs Roth, and the income lines.
5. HSA: the only triple-tax-advantaged account. Medicare enrollees cannot contribute.
6. Catch-ups at 50, 55 and 60–63.
7. Three mistakes: over-contributing across two jobs, a Roth over the income line, and HSA eligibility gaps.
8. Recap.

Spoken disclaimer: limits are set by the IRS each year; individual situations differ.

## L3 · DAAS-Business · Tally · due Dec 22
**Working title:** "LLC vs S Corp in 2027: Where the Tax Savings Start, Worked Step by Step"
**Angle:** one hypothetical single-owner consultancy. At what profit does paying yourself a salary through an S corp
beat sole-proprietor self-employment tax, once the extra costs are counted? The break-even is computed and shown on
screen, never stated as a rule.

| Figure | Value | Source |
|---|---|---|
| Social Security wage base 2027 | $192,300 (2026: $184,500) | SSA notice, Federal Register docket SSA-2026-1024 |
| Max employee OASDI tax 2027 | $11,922.60 | SSA / Journal of Accountancy, Oct 2026 |
| Medicare tax | 1.45% each side, no wage cap; +0.9% Additional Medicare above thresholds | SSA / Bloomberg Tax, Oct 2026 |
| Self-employment tax | 15.3% on 92.35% of net SE earnings (12.4% up to the wage base) | IRS Schedule SE instructions: **fetch and cite before render** |
| S corp owner-employee pay | must be reasonable compensation | IRS "S corporation compensation and medical insurance issues": **fetch and cite before render** |

**Worked example (all assumptions labelled):**
- net profit $100,000; salary $55,000;
- assumed extra S-corp costs: payroll service plus separate return. The dollar figure will be marked "assumed" and taken
  from no vendor;
- the computed savings and the profit at which savings cover the extra costs are shown on screen.

The script must say that state taxes, the QBI deduction and retirement-plan effects can change the answer, and to ask a
tax professional.

**Chapters:**
1. The question.
2. Sole proprietor: SE tax math.
3. S corp: salary vs distribution.
4. Reasonable compensation (the IRS line).
5. The hidden costs.
6. Break-even.
7. Three mistakes.
8. Recap.

## Before either render
- Fetch the primary IRS/SSA pages named above and record page and date in `story.json` sources.
  Notice 2026-66, Rev. Proc. 2026-24, Schedule SE instructions, S-corp compensation page.
- Character sheets for Penn (glasses) and Tally (tie) are in the engine already (`character.STYLES`). Render one
  sheet each and check them at phone size.
