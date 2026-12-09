# L1 editorial verification (Claude's half of the joint review), 2026-12-08

Media under review: run 48193200673, artifact `longform-review-48193200673`. Durable copy and sha256 manifest:
R2 `cimos/longform/MON-LF-20261208-001/48193200673/`, created by `omega-longform-review-package.yml`.
**Verdict: NOT YET APPROVED.** The automated checks below pass. The listening and viewing checks are still open until the
review aids (transcript comparison and frame sheets) land, and they do not replace a human watch-and-listen.

| Check | Status | Evidence |
|---|---|---|
| Financial calculations | **PASS** | All 20 figures recomputed independently of `build_story.py` (separate amortization code), and every one matches the on-screen value after rounding. See the table below |
| Source accuracy | **PASS** | OCC Comptroller's Handbook, Commercial Real Estate Lending v2.0 (Mar 2022), re-read 2026-12-08. p.44: DSCR = NOI / annual debt service, and the right level depends on amortization and cash-flow volatility. Debt yield = NOI / loan, independent of rate, amortization and cap rate; lower means more leverage. Direct capitalization = NOI / cap rate. p.12: rate changes can move cap rates and values; floating-rate debt with fixed rents hurts repayment |
| Description accuracy | **FIXED** | It said "a stress test at 8% and higher vacancy", but the video runs two separate tests (8% rate; then 7% with 10% vacancy and +6% costs). Now "two stress tests (an 8% rate; higher vacancy and costs)". Metadata only, no re-render |
| Disclaimers | PASS | "Education only" spoken at 0:38 and in the description; all figures labelled hypothetical; no guarantee language (validator) |
| Narration pronunciation | **OPEN** | Automatic transcript vs script, from the review-package run. Words to listen for: DSCR (7×), NOI (13×), "$933,333.", "1.09.", "6.5", "0.95" |
| Visual readability | **OPEN** | 20-second frame sheets from the real MP4 (review-package run). Feasibility frames were readable at 1080p; phone-size readability is still unchecked |
| Storytelling / retention | Assessed (opinion, not data) | See below |
| Thumbnail | **CHANGE PROPOSED** | See below |

## Financial figures (independent recompute)
| Figure | On screen | Recomputed |
|---|---|---|
| Gross rent (8 × $1,250 × 12) | $120,000 | 120,000 |
| Vacancy 5% → effective gross income | $114,000 | 114,000 |
| NOI (− $44,000 expenses) | $70,000 | 70,000 |
| Cap rate (70,000 / 1,075,000) | 6.5% | 6.512% |
| Loan (75% of price) | $806,250 | 806,250 |
| Monthly payment, 7% / 30 yr | $5,364 | 5,364.00 |
| Annual debt service at 7% | $64,368 | 64,368 |
| DSCR at 7% | 1.09 | 1.0875 |
| Monthly / annual at 8% | $5,916 / $70,992 | 5,915.98 / 70,992 |
| DSCR at 8% | 0.99 | 0.9860 |
| Stress NOI (10% vacancy, +6% costs) | $61,360 | 61,360 |
| Stress DSCR at 7% | 0.95 | 0.9533 |
| Value at a 7.5% cap rate | $933,333 | 933,333 |
| Max debt service at DSCR 1.25 | $56,000 | 56,000 |
| Max loan at 7% / 8% | $701,435 / $635,990 | 701,435.32 / 635,989.64 |
| Gap (806,250 − 701,435) | $104,815 | 104,814.68 |
| Debt yield: requested / sized loan | 8.7% / 10.0% | 8.68% / 9.98% |

## Storytelling and retention (assessment, not data)
- **Strengths:**
  - The first 10 s state a concrete gap ($806,250 asked, about $701,435 offered), which gives a reason to stay.
  - One building carries the whole video.
  - Every step ends on a number shown on screen.
- **Risk:** the stretch from 1:19 to 4:34 is three consecutive calculation chapters. That is where a 30% average
  viewed is most at risk. It is not a reason to block L1, since the pilot's job is to measure this.
- **For L2:** add a re-hook at each chapter start (a one-line "here's why this matters to the loan") and shorten
  the walk-through of each step.

## Thumbnail (proposal for the joint review)
The current claim, "Bank cut the loan / −$104,815", reads as a real event, the same issue that made us change the title.
- **Proposed:** "Why the loan shrank" / "−$104,815". It keeps the number and the curiosity, and drops the implied real bank.
- **Cost:** a thumbnail-only regeneration (`cinema thumbnail`), no re-render. Applied only if both reviewers agree.
