# Storyboard: MON-LF-20261208-001 (L1 pilot, The Money Systems)

Status: **NARRATED REVIEW BUILD READY: QA PASS, awaiting joint editorial review** (ChatGPT + Claude). Not published.

- **Review package:** GitHub Actions run 48193200673, artifact `longform-review-48193200673` (28.8 MB zip, expires 2027-01-08). It holds MON-LF-20261208-001.mp4, thumbnail.png, result.json and story.json.
- **QA:** PASS. 9:22 (561.97 s), 1920x1080 h264 30 fps, −15.01 LUFS, true peak −1.33 dBTP; 0 black, 0 frozen, 0 silences over 1.5 s; music mixed 23 LU under the voice.
- The scene-list times below are estimates; the chapters above are measured.

- **Title:** DSCR, Cap Rate and NOI: How a Bank Sizes a Property Loan
- **Title candidates:** DSCR, Cap Rate and NOI: How a Bank Sizes a Property Loan | DSCR, Cap Rate and NOI: Why the Bank Cut This Loan by $104,815 (example) | How Banks Size a Property Loan: NOI, Cap Rate and DSCR (One Deal) | The 3 Numbers Lenders Check on Every Rental Building | DSCR Explained With One 8-Unit Building, Step by Step
- **Length (estimated):** 9.0 min, 95 scenes, 1286 words
- **Character:** Ledge, original, locked sheet in character_sheet_Ledge.png
- **Thumbnail draft:** thumbnail_draft.png ('Bank cut the loan' / -$104,815)
- **Feasibility frames:** render_contact_sheet.png

## Description (as it would publish)

```
DSCR, cap rate and NOI explained with one hypothetical 8-unit apartment building: why a $806,250 loan request became a $701,435 offer. Education only, not lending or investment advice; every number in the example is hypothetical and worked on screen.

What you'll learn: net operating income (NOI), cap rate and direct capitalization, annual debt service, the debt service coverage ratio (DSCR), two stress tests (an 8% rate; higher vacancy and costs), how a lender sizes the maximum loan, and debt yield.

Sources: OCC Comptroller's Handbook, Commercial Real Estate Lending (v2.0, March 2022); OTS Examination Handbook Section 210, Appendix A, Income Property Lending (2009).

Question for you: which of the three numbers do you check first?

Chapters (measured from the narrated render 48193200673):
0:00 The loan that got cut
0:45 Meet the building
1:19 Step 1: Net operating income
2:33 Step 2: Cap rate and value
3:53 Before step 3: The loan payment
4:34 Step 3: The coverage test (DSCR)
5:33 Stress test
6:27 How the lender sizes the loan
7:42 Bonus: Debt yield
8:13 Four mistakes to avoid
8:39 Recap

#TheMoneySystems #RealEstateInvesting #DSCR #CapRate
```

## Sources (fetched 2026-12-08)

- [OCC Comptroller's Handbook: Commercial Real Estate Lending, v2.0 (March 2022)](https://www.occ.treas.gov/publications-and-resources/publications/comptrollers-handbook/files/commercial-real-estate-lending/pub-ch-commercial-real-estate.pdf): DSCR = NOI / annual debt service (p.44); debt yield = NOI / loan, lower = higher leverage, riskier properties warrant higher (p.44); direct capitalization: value = NOI / cap rate (p.44); appropriate DSCR depends on amortization and cash-flow volatility (p.44); rate changes can change cap rates and property values; floating-rate debt with fixed rents hurts repayment capacity (p.12)
- [OTS Examination Handbook Section 210, Appendix A: Income Property Lending (January 2009)](https://www.comptrollerofthecurrency.gov/static/ots/exam-handbook/ots-exam-handbook-210aa.pdf): DSCR is NOI divided by total debt service; NOI is total income net of operating expenses; total debt service includes principal and interest of all loans on the property

## Computed figures (hypothetical inputs, all derived in build_story.py)

```json
{
 "inputs (hypothetical)": {
  "units": 8,
  "rent_per_unit_month": 1250,
  "vacancy": 0.05,
  "operating_expenses": 44000,
  "price": 1075000,
  "ltv": 0.75,
  "rate": 0.07,
  "amortization_years": 30,
  "example_dscr_target": 1.25
 },
 "gross": 120000,
 "egi": 114000.0,
 "noi": 70000.0,
 "cap_rate": 0.06512,
 "loan": 806250.0,
 "monthly_7": 5364.0,
 "ads_7": 64368,
 "dscr_7": 1.087,
 "monthly_8": 5915.98,
 "ads_8": 70992,
 "dscr_8": 0.986,
 "noi_stress": 61360.0,
 "dscr_stress": 0.953,
 "value_at_7_5": 933333,
 "max_ads": 56000.0,
 "max_loan_7": 701435,
 "max_loan_8": 635990,
 "gap": 104815,
 "debt_yield_loan": 0.0868,
 "debt_yield_max_loan": 0.0998
}
```

## Scene list

| # | Time | Chapter | Narration | Visual (pose → prop) |
|---|---|---|---|---|
| S001 | 0:00 | The loan that got cut | A buyer found an eight unit apartment building and asked the bank for a big loan. | neutral → point · **building**: 8 units · $1,075,000 |
| S002 | 0:06 | The loan that got cut | The bank said yes, but only to about $701,435, not the $806,250 the buyer wanted. | point → shrug · **compare**: Asked for vs Bank offered |
| S003 | 0:12 | The loan that got cut | That is a $104,815 hole in the deal, and it was not about the buyer's credit score. | shrug → worried · **number**: $104,815 |
| S004 | 0:19 | The loan that got cut | It came down to three numbers that lenders run on almost every income property. | worried → point_up · **checklist**: Net operating income Cap rate Debt service coverage |
| S005 | 0:25 | The loan that got cut | I'm Ledge, and in the next few minutes we'll run all three on this one building, step by step. | wave · **title**: One deal. Three numbers. |
| S006 | 0:33 | The loan that got cut | Everything here is a made up example for education only, not lending advice. | present · **warning**: Hypothetical example · Education only |
| S007 | 0:38 | The loan that got cut | Real loans depend on the lender, the property and the market at the time. | present → think |
| S008 | 0:44 | Meet the building | Here's our building: eight apartments, asking price $1,075,000. | walk · **building**: Asking price $1,075,000 |
| S009 | 0:48 | Meet the building | Each unit rents for $1,250 a month. | point · **number**: $1,250 |
| S010 | 0:51 | Meet the building | Eight units, times $1,250, times twelve months, is $120,000 a year. | calculate · **equation**: 8 units × $1,250 × 12 = $120,000 |
| S011 | 0:56 | Meet the building | That is the gross rent: the most this building could ever collect if nothing went wrong. | present · **number**: $120,000 |
| S012 | 1:02 | Meet the building | And that word, gross, is where most beginners make their first mistake. | point_up · **warning**: Gross rent is not profit |
| S013 | 1:07 | Meet the building | Because a lender doesn't care what a building could collect. It cares what it actually keeps. | shrug → point |
| S014 | 1:14 | Step 1: Net operating income | Number one is net operating income, or NOI. | point_up · **title**: Step 1: NOI |
| S015 | 1:17 | Step 1: Net operating income | Bank examiners describe it simply: the property's income, minus its operating expenses. | present · **flow**: Income − Operating expenses = NOI |
| S016 | 1:22 | Step 1: Net operating income | Let's build it. First, no building is full every single day of the year. | think |
| S017 | 1:28 | Step 1: Net operating income | Tenants move out, units sit empty for a few weeks. We'll assume five percent vacancy. | think → point · **number**: 5% |
| S018 | 1:34 | Step 1: Net operating income | Five percent of $120,000 is $6,000, which leaves $114,000. | calculate · **equation**: $120,000 − $6,000 = $114,000 |
| S019 | 1:38 | Step 1: Net operating income | Next come the costs of running the place. | point · **checklist**: Property taxes Insurance Repairs and maintenance Management Utilities and reserves |
| S020 | 1:42 | Step 1: Net operating income | Taxes, insurance, repairs, management, utilities and reserves add up to $44,000 a year in our example. | present · **number**: $44,000 |
| S021 | 1:48 | Step 1: Net operating income | Notice what is not on that list: the mortgage payment. | point_up · **warning**: The loan payment is NOT an operating expense |
| S022 | 1:53 | Step 1: Net operating income | NOI is measured before any loan, so we can ask how much loan the building can carry. | think → point |
| S023 | 2:00 | Step 1: Net operating income | So: $120,000 of gross rent, minus $6,000 of vacancy, minus $44,000 of expenses. | calculate · **waterfall**: Gross rent Vacancy Expenses |
| S024 | 2:05 | Step 1: Net operating income | Our net operating income is $70,000 a year. | celebrate · **number**: $70,000 |
| S025 | 2:09 | Step 1: Net operating income | That's $50,000 less than the gross rent, which is why gross numbers make deals look better than they are. | shrug · **compare**: Gross rent vs NOI |
| S026 | 2:16 | Step 1: Net operating income | Hold on to that number. Every other step uses it. | point · **number**: $70,000 |
| S027 | 2:21 | Step 2: Cap rate and value | Number two is the capitalization rate, or cap rate. | point_up · **title**: Step 2: Cap rate |
| S028 | 2:25 | Step 2: Cap rate and value | It answers a simple question: how much NOI do you get for the price you pay? | think |
| S029 | 2:31 | Step 2: Cap rate and value | Divide NOI by the price: $70,000 divided by $1,075,000. | calculate · **equation**: NOI $70,000 ÷ Price $1,075,000 = 6.5% |
| S030 | 2:35 | Step 2: Cap rate and value | That gives a cap rate of about 6.5 percent. | present · **number**: 6.5% |
| S031 | 2:39 | Step 2: Cap rate and value | Now flip it around, and you get one of the most important ideas in property finance. | point_up |
| S032 | 2:46 | Step 2: Cap rate and value | Appraisers can estimate value by dividing NOI by a market cap rate. It's called direct capitalization. | present · **equation**: Value = NOI ÷ Cap rate |
| S033 | 2:52 | Step 2: Cap rate and value | Which means a building's value moves when cap rates in the market move, even if the rent never changes. | think → point |
| S034 | 3:00 | Step 2: Cap rate and value | Same building, same $70,000 of NOI, but suppose buyers start demanding seven and a half percent. | think · **equation**: $70,000 ÷ 7.5% = $933,333 |
| S035 | 3:07 | Step 2: Cap rate and value | The value drops to about $933,333. That's roughly $141,667 less, with not one tenant leaving. | worried · **bars**: Value at 6.5% cap rate Value at 7.5% cap rate |
| S036 | 3:13 | Step 2: Cap rate and value | Bank examiners point out that changes in interest rates can change cap rates, and so property values. | present · **flow**: Rates rise Cap rates rise Values fall |
| S037 | 3:20 | Step 2: Cap rate and value | One quick warning: the cap rate is not your interest rate. It's a return on the price, before any loan. | point_up · **compare**: Cap rate vs Interest rate |
| S038 | 3:28 | Step 2: Cap rate and value | Mixing those two up is mistake number two, and we're about to see why the loan matters so much. | point |
| S039 | 3:36 | Before step 3: The loan payment | Before the third number, we need the loan payment, which lenders call debt service. | point_up · **title**: Debt service |
| S040 | 3:42 | Before step 3: The loan payment | Our buyer wants seventy five percent of the price, a loan of $806,250. | present · **equation**: $1,075,000 × 75% = $806,250 |
| S041 | 3:47 | Before step 3: The loan payment | Let's say the loan costs seven percent a year, paid down over thirty years. | think · **checklist**: Loan: $806,250 Rate: 7% (assumed) Paid down over 30 years |
| S042 | 3:53 | Before step 3: The loan payment | The monthly payment of principal and interest comes to about $5,364. | calculate · **number**: $5,364 |
| S043 | 3:58 | Before step 3: The loan payment | Times twelve, that's $64,368 of debt service every year. | present · **number**: $64,368 |
| S044 | 4:02 | Before step 3: The loan payment | Debt service counts every payment on the property, principal and interest, for every loan on it. | present · **flow**: Principal + Interest = Debt service |
| S045 | 4:08 | Before step 3: The loan payment | Now we have the two numbers a lender puts side by side. | point · **compare**: NOI vs Debt service |
| S046 | 4:13 | Step 3: The coverage test (DSCR) | Number three is the debt service coverage ratio, or DSCR. | point_up · **title**: Step 3: DSCR |
| S047 | 4:18 | Step 3: The coverage test (DSCR) | Bank examiners define it as net operating income divided by annual debt service. | present · **equation**: DSCR = NOI ÷ Annual debt service |
| S048 | 4:23 | Step 3: The coverage test (DSCR) | It measures one thing: can the building's own income pay the loan? | think |
| S049 | 4:28 | Step 3: The coverage test (DSCR) | Ours is $70,000 divided by $64,368. | calculate · **equation**: $70,000 ÷ $64,368 = 1.09 |
| S050 | 4:31 | Step 3: The coverage test (DSCR) | That's a DSCR of about 1.09. | present · **gauge**: 1.09 |
| S051 | 4:33 | Step 3: The coverage test (DSCR) | In plain words: for every dollar of loan payment, the building earns about one dollar and 9 cents. | present → point · **compare**: Loan payment vs NOI earned |
| S052 | 4:41 | Step 3: The coverage test (DSCR) | The cushion is $5,632 a year. Over twelve months, that's about $469 a month for the whole building, under $60 per unit. *(fixed 2026-12-08 in review: the narration said "spread across eight units"; re-render required)* | worried · **number**: $469 |
| S053 | 4:49 | Step 3: The coverage test (DSCR) | One bad roof repair or two empty units, and that cushion is gone. | worried · **warning**: Thin cushion |
| S054 | 4:54 | Step 3: The coverage test (DSCR) | A DSCR of exactly one means the income just covers the payment, with nothing left over. | think · **gauge**: 1.0 |
| S055 | 5:01 | Step 3: The coverage test (DSCR) | Below one, the owner has to feed the building money every month just to pay the loan. | worried · **gauge**: 0.9 |
| S056 | 5:08 | Stress test | Lenders don't just look at today. They ask what happens if things get worse. | think · **title**: Stress test |
| S057 | 5:14 | Stress test | Test one: the rate is eight percent instead of seven. | point · **number**: 8% |
| S058 | 5:18 | Stress test | The payment rises to about $5,916 a month, or $70,992 a year. | calculate · **bars**: Debt service at 7% Debt service at 8% |
| S059 | 5:23 | Stress test | Now the DSCR is about 0.99. The building no longer covers its own loan. | worried · **gauge**: 0.99 |
| S060 | 5:29 | Stress test | Examiners note exactly this risk: rising rates on floating rate debt can hurt a borrower's ability to repay. | present · **flow**: Rate up Payment up Coverage down |
| S061 | 5:36 | Stress test | Test two: back at seven percent, but vacancy doubles to ten percent and expenses rise six percent. | think · **checklist**: Vacancy 10% Expenses +6% Rate 7% |
| S062 | 5:43 | Stress test | NOI falls to $61,360, and the DSCR drops to about 0.95. | worried · **gauge**: 0.95 |
| S063 | 5:48 | Stress test | Neither change is extreme. Both push this loan underwater. | shrug · **compare**: Base case vs Stressed |
| S064 | 5:52 | Stress test | And that is why the bank cut the loan. | point |
| S065 | 5:56 | How the lender sizes the loan | So how does a lender decide the loan size? It works backwards from coverage. | point_up · **title**: Sizing the loan |
| S066 | 6:01 | How the lender sizes the loan | There's no single magic number. Examiners say the right coverage depends on things like the loan's paydown period and how steady the income is. | present → think · **checklist**: Stable income: lower coverage may be fine Volatile income: higher coverage Shorter paydown: lower coverage may be fine |
| S067 | 6:11 | How the lender sizes the loan | For our example, suppose this lender wants a DSCR of at least one point two five. | point · **gauge**: 1.25 |
| S068 | 6:18 | How the lender sizes the loan | Then the most the building can pay toward the loan is $70,000 divided by 1.25. | calculate · **equation**: $70,000 ÷ 1.25 = $56,000 |
| S069 | 6:24 | How the lender sizes the loan | That's $56,000 a year, or about $4,667 a month. | present · **number**: $56,000 |
| S070 | 6:28 | How the lender sizes the loan | At seven percent over thirty years, that payment supports a loan of about $701,435. | calculate → present · **number**: $701,435 |
| S071 | 6:34 | How the lender sizes the loan | There it is: the $701,435 the bank offered. That's about 65 percent of the price, not seventy five. | point · **bars**: Loan wanted (75%) Loan the NOI supports (65%) |
| S072 | 6:41 | How the lender sizes the loan | The buyer now needs about $104,815 more cash at closing, or a better deal. | shrug · **number**: $104,815 |
| S073 | 6:47 | How the lender sizes the loan | And if rates were eight percent, the same test would support only about $635,990. | worried · **bars**: Max loan at 7% Max loan at 8% |
| S074 | 6:53 | How the lender sizes the loan | Higher rates don't just raise your payment. They shrink the loan you can get in the first place. | point_up · **warning**: Higher rate = smaller loan |
| S075 | 7:00 | Bonus: Debt yield | Some lenders add one more check, called debt yield. | point · **title**: Bonus: Debt yield |
| S076 | 7:04 | Bonus: Debt yield | It's simply NOI divided by the loan amount, shown as a percent, and it ignores the interest rate completely. | present · **equation**: Debt yield = NOI ÷ Loan amount |
| S077 | 7:12 | Bonus: Debt yield | On the loan the buyer wanted, it's $70,000 over $806,250, about 8.7 percent. | calculate · **equation**: $70,000 ÷ $806,250 = 8.7% |
| S078 | 7:17 | Bonus: Debt yield | On the smaller loan, it's about 10.0 percent. | present · **bars**: Debt yield, loan wanted Debt yield, smaller loan |
| S079 | 7:21 | Bonus: Debt yield | Examiners describe lower debt yields as a sign of higher leverage, and riskier properties call for higher ones. | think |
| S080 | 7:28 | Four mistakes to avoid | Let's put it together as four mistakes to avoid. | point_up · **title**: 4 mistakes |
| S081 | 7:32 | Four mistakes to avoid | Mistake one: judging a deal by gross rent instead of NOI. | point · **checklist**: Gross rent instead of NOI |
| S082 | 7:37 | Four mistakes to avoid | Mistake two: forgetting vacancy and reserves, which makes NOI look bigger than it is. | point · **checklist**: Gross rent instead of NOI No vacancy or reserves |
| S083 | 7:43 | Four mistakes to avoid | Mistake three: mixing up the cap rate with the interest rate. | point · **checklist**: Gross rent instead of NOI No vacancy or reserves Cap rate = interest rate |
| S084 | 7:47 | Four mistakes to avoid | Mistake four: testing the deal only at today's rate and today's rents. | point · **checklist**: Gross rent instead of NOI No vacancy or reserves Cap rate = interest rate Only testing today |
| S085 | 7:52 | Four mistakes to avoid | Each one makes a deal look safer than the bank will see it. | shrug |
| S086 | 7:58 | Recap | Here's the whole method in four lines. | present · **title**: The method |
| S087 | 8:01 | Recap | One: NOI is income minus vacancy and operating expenses, before any loan. | point · **checklist**: NOI = income − vacancy − expenses |
| S088 | 8:06 | Recap | Two: cap rate is NOI divided by price, and value moves when market cap rates move. | point · **checklist**: NOI = income − vacancy − expenses Cap rate = NOI ÷ price |
| S089 | 8:13 | Recap | Three: DSCR is NOI divided by the yearly loan payments. | point · **checklist**: NOI = income − vacancy − expenses Cap rate = NOI ÷ price DSCR = NOI ÷ debt service |
| S090 | 8:17 | Recap | Four: the lender's coverage target sets the maximum payment, and the payment sets the maximum loan. | point · **checklist**: NOI = income − vacancy − expenses Cap rate = NOI ÷ price DSCR = NOI ÷ debt service Target DSCR → max loan |
| S091 | 8:24 | Recap | Which brings us back to the start: the bank never said no to the building. | present · **building**: Same building |
| S092 | 8:30 | Recap | It said no to a loan the building's own income couldn't safely carry. | point · **compare**: Asked for vs Income supports |
| S093 | 8:35 | Recap | Run these three numbers before you make an offer, and you'll see the deal the way the lender will. | celebrate |
| S094 | 8:43 | Recap | On The Money Systems we take one real money system apart at a time, with the math on screen. | wave · **title**: The Money Systems |
| S095 | 8:51 | Recap | If that's useful, subscribe, and tell me in the comments which number surprised you most. | wave |

## Editorial checklist (both reviewers)

- [ ] Every figure matches the computed block and is labelled hypothetical
- [ ] Definitions match the OCC 2022 p.44 and OTS 210A wording
- [ ] No advice framing (the narrator explains; never 'you should borrow')
- [ ] Spoken disclaimer at about 0:38 and 'Education only' in the description
- [ ] Title and thumbnail are accurate: the $104,815 gap is computed in the example, not a real bank's decision
- [ ] No claim implies a universal DSCR minimum (1.25 is stated as an example)
- [ ] Captions are readable
- [ ] Rights: all art and music are original in-repo; the voice is Kokoro
