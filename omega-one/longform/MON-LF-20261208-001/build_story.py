"""L1 pilot (The Money Systems): storyboard builder. Run: python omega-one/longform/MON-LF-20261208-001/build_story.py
Every figure below is computed here from the stated hypothetical inputs (see COMPUTED), so narration and visuals
always agree. Definitions come from the OCC and OTS examination handbooks (SOURCES)."""
import json
from pathlib import Path

HERE = Path(__file__).parent


def pmt(loan, rate, years=30):
    r, n = rate / 12, years * 12
    return loan * r / (1 - (1 + r) ** -n)


def max_loan(annual_payment, rate, years=30):
    r, n = rate / 12, years * 12
    return annual_payment / 12 * (1 - (1 + r) ** -n) / r


UNITS, RENT = 8, 1250
GROSS = UNITS * RENT * 12                     # 120,000
VAC = 0.05
EGI = GROSS * (1 - VAC)                       # 114,000
OPEX = 44_000
NOI = EGI - OPEX                              # 70,000
PRICE = 1_075_000
CAP = NOI / PRICE                             # 6.51%
LOAN = 0.75 * PRICE                           # 806,250
M7 = pmt(LOAN, 0.07)                          # 5,364
ADS7 = 12 * M7                                # 64,368
DSCR7 = NOI / ADS7                            # 1.09
M8 = pmt(LOAN, 0.08)
ADS8 = 12 * M8                                # 70,992
DSCR8 = NOI / ADS8                            # 0.99
NOI_STRESS = GROSS * 0.90 - OPEX * 1.06       # 61,360
DSCR_STRESS = NOI_STRESS / ADS7               # 0.95
VAL75 = NOI / 0.075                           # 933,333
MAX_ADS = NOI / 1.25                          # 56,000
MAXL7 = max_loan(MAX_ADS, 0.07)               # 701,435
MAXL8 = max_loan(MAX_ADS, 0.08)               # 635,990
GAP = LOAN - MAXL7                            # 104,815
DY = NOI / LOAN                               # 8.68%
DY2 = NOI / MAXL7                             # 9.98%


def d(x):
    return f"${x:,.0f}"


C = "MONEY-SYSTEMS"
S = []


def sc(chapter, text, pose=("neutral",), expression="smile", prop=None):
    S.append({"id": f"S{len(S) + 1:03d}", "chapter": chapter, "text": text, "pose": list(pose),
              "expression": expression, **({"prop": prop} if prop else {})})


# 1. Hook
ch = "The loan that got cut"
sc(ch, "A buyer found an eight unit apartment building and asked the bank for a big loan.", ("neutral", "point"), "smile",
   {"kind": "building", "floors": 2, "cols": 4, "label": f"8 units · {d(PRICE)}"})
sc(ch, f"The bank said yes, but only to about {d(MAXL7)}, not the {d(LOAN)} the buyer wanted.", ("point", "shrug"), "surprised",
   {"kind": "compare", "left": {"title": "Asked for", "lines": [d(LOAN)]}, "right": {"title": "Bank offered", "lines": [d(MAXL7)]}})
sc(ch, f"That is a {d(GAP)} hole in the deal, and it was not about the buyer's credit score.", ("shrug", "worried"), "worried",
   {"kind": "number", "value": d(GAP), "label": "missing from the deal"})
sc(ch, "It came down to three numbers that lenders run on almost every income property.", ("worried", "point_up"), "confident",
   {"kind": "checklist", "items": ["Net operating income", "Cap rate", "Debt service coverage"]})
sc(ch, "I'm Ledge, and in the next few minutes we'll run all three on this one building, step by step.", ("wave",), "smile",
   {"kind": "title", "text": "One deal. Three numbers.", "sub": "NOI · Cap rate · DSCR"})
sc(ch, "Everything here is a made up example for education only, not lending advice.", ("present",), "neutral",
   {"kind": "warning", "text": "Hypothetical example · Education only"})
sc(ch, "Real loans depend on the lender, the property and the market at the time.", ("present", "think"), "neutral")

# 2. The deal
ch = "Meet the building"
sc(ch, f"Here's our building: eight apartments, asking price {d(PRICE)}.", ("walk",), "smile",
   {"kind": "building", "floors": 2, "cols": 4, "label": f"Asking price {d(PRICE)}"})
sc(ch, f"Each unit rents for {d(RENT)} a month.", ("point",), "smile", {"kind": "number", "value": d(RENT), "label": "rent per unit, per month"})
sc(ch, f"Eight units, times {d(RENT)}, times twelve months, is {d(GROSS)} a year.", ("calculate",), "smile",
   {"kind": "equation", "terms": ["8 units", "×", f"{d(RENT)} × 12", "=", d(GROSS)]})
sc(ch, "That is the gross rent: the most this building could ever collect if nothing went wrong.", ("present",), "smile",
   {"kind": "number", "value": d(GROSS), "label": "gross rent per year"})
sc(ch, "And that word, gross, is where most beginners make their first mistake.", ("point_up",), "surprised",
   {"kind": "warning", "text": "Gross rent is not profit"})
sc(ch, "Because a lender doesn't care what a building could collect. It cares what it actually keeps.", ("shrug", "point"), "confident")

# 3. NOI
ch = "Step 1: Net operating income"
sc(ch, f"Three numbers stand between the buyer and that missing {d(GAP)}. Here is the first.", ("point",), "confident",
   {"kind": "progress", "steps": ["NOI", "Cap rate", "DSCR"], "done": 0, "current": 0, "question": f"Where did {d(GAP)} go?"})
sc(ch, "Number one is net operating income. Lenders shorten it to NOI.", ("point_up",), "confident", {"kind": "title", "text": "Step 1: NOI", "sub": "What the building actually keeps"})
sc(ch, "Bank examiners describe it simply: the property's income, minus its operating expenses.", ("present",), "smile",
   {"kind": "flow", "nodes": ["Income", "− Operating expenses", "= NOI"]})
sc(ch, "Let's build it. First, no building is full every single day of the year.", ("think",), "neutral",
   {"kind": "building", "floors": 2, "cols": 4, "vacant": 1, "label": "Not every unit, every day"})
sc(ch, f"Tenants move out, units sit empty for a few weeks. We'll assume five percent vacancy.", ("think", "point"), "neutral",
   {"kind": "number", "value": "5%", "label": "vacancy and lost rent (assumed)"})
sc(ch, f"Five percent of {d(GROSS)} is {d(GROSS * VAC)}, which leaves {d(EGI)}.", ("calculate",), "smile",
   {"kind": "equation", "terms": [d(GROSS), "−", d(GROSS * VAC), "=", d(EGI)]})
sc(ch, "Next come the costs of running the place.", ("point",), "neutral",
   {"kind": "checklist", "items": ["Property taxes", "Insurance", "Repairs and maintenance", "Management", "Utilities and reserves"]})
sc(ch, f"Taxes, insurance, repairs, management, utilities and reserves add up to {d(OPEX)} a year in our example.", ("present",), "neutral",
   {"kind": "number", "value": d(OPEX), "label": "operating expenses per year (assumed)"})
sc(ch, "Notice what is not on that list: the mortgage payment.", ("point_up",), "surprised",
   {"kind": "warning", "text": "The loan payment is NOT an operating expense"})
sc(ch, "NOI is measured before any loan, so we can ask how much loan the building can carry.", ("think", "point"), "confident",
   {"kind": "flow", "nodes": ["Income minus costs", "= NOI", "Then the loan"]})
sc(ch, f"So: {d(GROSS)} of gross rent, minus {d(GROSS * VAC)} of vacancy, minus {d(OPEX)} of expenses.", ("calculate",), "smile",
   {"kind": "waterfall", "steps": [{"label": "Gross rent", "value": GROSS}, {"label": "Vacancy", "value": -GROSS * VAC},
                                   {"label": "Expenses", "value": -OPEX}], "result_label": "NOI"})
sc(ch, f"Our net operating income is {d(NOI)} a year.", ("celebrate",), "smile", {"kind": "number", "value": d(NOI), "label": "net operating income (NOI)"})
sc(ch, f"That's {d(GROSS - NOI)} less than the gross rent, which is why gross numbers make deals look better than they are.", ("shrug",), "neutral",
   {"kind": "compare", "left": {"title": "Gross rent", "lines": [d(GROSS)]}, "right": {"title": "NOI", "lines": [d(NOI)]}})
sc(ch, "Hold on to that number. Every other step uses it.", ("point",), "confident", {"kind": "number", "value": d(NOI), "label": "remember this"})

# 4. Cap rate
ch = "Step 2: Cap rate and value"
sc(ch, "One down. The second number decides what the bank thinks this building is worth.", ("point",), "confident",
   {"kind": "progress", "steps": ["NOI", "Cap rate", "DSCR"], "done": 1, "current": 1, "question": "What is it worth?"})
sc(ch, "Number two is the capitalization rate, or cap rate.", ("point_up",), "confident", {"kind": "title", "text": "Step 2: Cap rate", "sub": "NOI compared with price"})
sc(ch, "It answers a simple question: how much NOI do you get for the price you pay?", ("think",), "smile",
   {"kind": "compare", "left": {"title": "You get", "lines": [f"NOI {d(NOI)}"]}, "right": {"title": "You pay", "lines": [d(PRICE)]}})
sc(ch, f"Divide NOI by the price: {d(NOI)} divided by {d(PRICE)}.", ("calculate",), "smile",
   {"kind": "equation", "terms": [f"NOI {d(NOI)}", "÷", f"Price {d(PRICE)}", "=", f"{CAP * 100:.1f}%"]})
sc(ch, f"That gives a cap rate of about {CAP * 100:.1f} percent.", ("present",), "smile", {"kind": "number", "value": f"{CAP * 100:.1f}%", "label": "cap rate"})
sc(ch, "Now flip it around, and you get one of the most important ideas in property finance.", ("point_up",), "surprised",
   {"kind": "title", "text": "Flip it around", "sub": "Value = NOI ÷ cap rate"})
sc(ch, "Appraisers can estimate value by dividing NOI by a market cap rate. It's called direct capitalization.", ("present",), "confident",
   {"kind": "equation", "terms": ["Value", "=", "NOI", "÷", "Cap rate"]})
sc(ch, "Which means a building's value moves when cap rates in the market move, even if the rent never changes.", ("think", "point"), "neutral",
   {"kind": "flow", "nodes": ["Market cap rate ↑", "Same NOI", "Value ↓"]})
sc(ch, f"Same building, same {d(NOI)} of NOI, but suppose buyers start demanding seven and a half percent.", ("think",), "neutral",
   {"kind": "equation", "terms": [d(NOI), "÷", "7.5%", "=", d(VAL75)]})
sc(ch, f"The value drops to about {d(VAL75)}. That's roughly {d(PRICE - VAL75)} less, with not one tenant leaving.", ("worried",), "worried",
   {"kind": "bars", "items": [{"label": "Value at 6.5% cap rate", "value": PRICE}, {"label": "Value at 7.5% cap rate", "value": VAL75, "color": [214, 69, 65]}]})
sc(ch, "Bank examiners point out that changes in interest rates can change cap rates, and so property values.", ("present",), "neutral",
   {"kind": "flow", "nodes": ["Rates rise", "Cap rates rise", "Values fall"]})
sc(ch, "One quick warning: the cap rate is not your interest rate. It's a return on the price, before any loan.", ("point_up",), "surprised",
   {"kind": "compare", "left": {"title": "Cap rate", "lines": ["NOI ÷ price", "No loan involved"]}, "right": {"title": "Interest rate", "lines": ["Cost of the loan", "Set by the lender"]}})
sc(ch, "Mixing those two up is mistake number two, and we're about to see why the loan matters so much.", ("point",), "confident")

# 5. Debt service
ch = "Before step 3: The loan payment"
sc(ch, f"Two down. Now the loan enters, and this is where the {d(GAP)} starts to appear.", ("point",), "worried",
   {"kind": "progress", "steps": ["NOI", "Cap rate", "DSCR"], "done": 2, "current": 2, "question": "Can it carry the loan?"})
sc(ch, "Before the third number, we need the loan payment, which lenders call debt service.", ("point_up",), "confident",
   {"kind": "title", "text": "Debt service", "sub": "Principal + interest, per year"})
sc(ch, f"Our buyer wants seventy five percent of the price, a loan of {d(LOAN)}.", ("present",), "smile",
   {"kind": "equation", "terms": [d(PRICE), "×", "75%", "=", d(LOAN)]})
sc(ch, "Let's say the loan costs seven percent a year, paid down over thirty years.", ("think",), "neutral",
   {"kind": "checklist", "items": ["Loan: " + d(LOAN), "Rate: 7% (assumed)", "Paid down over 30 years"]})
sc(ch, f"The monthly payment of principal and interest comes to about {d(M7)}.", ("calculate",), "smile", {"kind": "number", "value": d(M7), "label": "per month at 7%"})
sc(ch, f"Times twelve, that's {d(ADS7)} of debt service every year.", ("present",), "smile", {"kind": "number", "value": d(ADS7), "label": "annual debt service"})
sc(ch, "Debt service counts every payment on the property, principal and interest, for every loan on it.", ("present",), "neutral",
   {"kind": "flow", "nodes": ["Principal", "+ Interest", "= Debt service"]})
sc(ch, "Now we have the two numbers a lender puts side by side.", ("point",), "confident",
   {"kind": "compare", "left": {"title": "NOI", "lines": [d(NOI)]}, "right": {"title": "Debt service", "lines": [d(ADS7)]}})

# 6. DSCR
ch = "Step 3: The coverage test (DSCR)"
sc(ch, "Number three is the debt service coverage ratio, or DSCR.", ("point_up",), "confident", {"kind": "title", "text": "Step 3: DSCR", "sub": "Can the building pay its own loan?"})
sc(ch, "Bank examiners define it as net operating income divided by annual debt service.", ("present",), "smile",
   {"kind": "equation", "terms": ["DSCR", "=", "NOI", "÷", "Annual debt service"]})
sc(ch, "It measures one thing: can the building's own income pay the loan?", ("think",), "neutral",
   {"kind": "title", "text": "Can it pay its own loan?", "sub": "Income ÷ loan payments"})
sc(ch, f"Ours is {d(NOI)} divided by {d(ADS7)}.", ("calculate",), "smile", {"kind": "equation", "terms": [d(NOI), "÷", d(ADS7), "=", f"{DSCR7:.2f}"]})
sc(ch, f"That's a DSCR of about {DSCR7:.2f}.", ("present",), "neutral", {"kind": "gauge", "value": round(DSCR7, 2), "label": "DSCR at 7%"})
sc(ch, f"In plain words: for every dollar of loan payment, the building earns about one dollar and {round((DSCR7 - 1) * 100)} cents.", ("present", "point"), "neutral",
   {"kind": "compare", "left": {"title": "Loan payment", "lines": ["$1.00"]}, "right": {"title": "NOI earned", "lines": [f"${DSCR7:.2f}"]}})
sc(ch, f"The cushion is {d(NOI - ADS7)} a year. Over twelve months, that's about {d((NOI - ADS7) / 12)} a month for the whole building, under {d(60)} per unit.", ("worried",), "worried",
   {"kind": "number", "value": d((NOI - ADS7) / 12), "label": "monthly cushion, whole building"})
sc(ch, "One bad roof repair or two empty units, and that cushion is gone.", ("worried",), "worried", {"kind": "warning", "text": "Thin cushion"})
sc(ch, "A DSCR of exactly one means the income just covers the payment, with nothing left over.", ("think",), "neutral",
   {"kind": "gauge", "value": 1.0, "label": "DSCR 1.00 = break even"})
sc(ch, "Below one, the owner has to feed the building money every month just to pay the loan.", ("worried",), "worried",
   {"kind": "gauge", "value": 0.9, "label": "Below 1.00 = shortfall"})

# 7. Stress test
ch = "Stress test"
sc(ch, "Lenders don't just look at today. They ask what happens if things get worse.", ("think",), "neutral", {"kind": "title", "text": "Stress test", "sub": "What if things change?"})
sc(ch, "Test one: the rate is eight percent instead of seven.", ("point",), "neutral", {"kind": "number", "value": "8%", "label": "loan rate in this test"})
sc(ch, f"The payment rises to about {d(M8)} a month, or {d(ADS8)} a year.", ("calculate",), "worried",
   {"kind": "bars", "items": [{"label": "Debt service at 7%", "value": ADS7}, {"label": "Debt service at 8%", "value": ADS8, "color": [214, 69, 65]}]})
sc(ch, f"Now the DSCR is about {DSCR8:.2f}. The building no longer covers its own loan.", ("worried",), "worried",
   {"kind": "gauge", "value": round(DSCR8, 2), "label": "DSCR at 8%"})
sc(ch, "Examiners note exactly this risk: rising rates on floating rate debt can hurt a borrower's ability to repay.", ("present",), "neutral",
   {"kind": "flow", "nodes": ["Rate up", "Payment up", "Coverage down"]})
sc(ch, "Test two: back at seven percent, but vacancy doubles to ten percent and expenses rise six percent.", ("think",), "neutral",
   {"kind": "checklist", "items": ["Vacancy 10%", "Expenses +6%", "Rate 7%"]})
sc(ch, f"NOI falls to {d(NOI_STRESS)}, and the DSCR drops to about {DSCR_STRESS:.2f}.", ("worried",), "worried",
   {"kind": "gauge", "value": round(DSCR_STRESS, 2), "label": "DSCR: vacancy and costs up"})
sc(ch, "Neither change is extreme. Both push this loan underwater.", ("shrug",), "worried",
   {"kind": "compare", "left": {"title": "Base case", "lines": [f"DSCR {DSCR7:.2f}"]}, "right": {"title": "Stressed", "lines": [f"8%: {DSCR8:.2f}", f"Vacancy: {DSCR_STRESS:.2f}"], "color": [214, 69, 65]}})
sc(ch, "And that is why the bank cut the loan.", ("point",), "confident")

# 8. What the lender does
ch = "How the lender sizes the loan"
sc(ch, "So how does a lender decide the loan size? It works backwards from coverage.", ("point_up",), "confident", {"kind": "title", "text": "Sizing the loan", "sub": "Working backwards from DSCR"})
sc(ch, "There's no single magic number. Examiners say the right coverage depends on things like the loan's paydown period and how steady the income is.", ("present", "think"), "neutral",
   {"kind": "checklist", "items": ["Stable income: lower coverage may be fine", "Volatile income: higher coverage", "Shorter paydown: lower coverage may be fine"]})
sc(ch, "For our example, suppose this lender wants a DSCR of at least one point two five.", ("point",), "neutral",
   {"kind": "gauge", "value": 1.25, "label": "Example requirement: 1.25"})
sc(ch, f"Then the most the building can pay toward the loan is {d(NOI)} divided by 1.25.", ("calculate",), "smile",
   {"kind": "equation", "terms": [d(NOI), "÷", "1.25", "=", d(MAX_ADS)]})
sc(ch, f"That's {d(MAX_ADS)} a year, or about {d(MAX_ADS / 12)} a month.", ("present",), "smile", {"kind": "number", "value": d(MAX_ADS), "label": "maximum yearly payment"})
sc(ch, f"At seven percent over thirty years, that payment supports a loan of about {d(MAXL7)}.", ("calculate", "present"), "smile",
   {"kind": "number", "value": d(MAXL7), "label": "maximum loan at 7%"})
sc(ch, f"There it is: the {d(MAXL7)} the bank offered. That's about {MAXL7 / PRICE * 100:.0f} percent of the price, not seventy five.", ("point",), "confident",
   {"kind": "bars", "items": [{"label": "Loan wanted (75%)", "value": LOAN}, {"label": f"Loan the NOI supports ({MAXL7 / PRICE * 100:.0f}%)", "value": MAXL7}]})
sc(ch, f"The buyer now needs about {d(GAP)} more cash at closing, or a better deal.", ("shrug",), "worried", {"kind": "number", "value": d(GAP), "label": "extra cash needed"})
sc(ch, f"And if rates were eight percent, the same test would support only about {d(MAXL8)}.", ("worried",), "worried",
   {"kind": "bars", "items": [{"label": "Max loan at 7%", "value": MAXL7}, {"label": "Max loan at 8%", "value": MAXL8, "color": [214, 69, 65]}]})
sc(ch, "Higher rates don't just raise your payment. They shrink the loan you can get in the first place.", ("point_up",), "surprised", {"kind": "warning", "text": "Higher rate = smaller loan"})

# 9. Debt yield
ch = "Bonus: Debt yield"
sc(ch, "Some lenders add one more check, called debt yield.", ("point",), "smile", {"kind": "title", "text": "Bonus: Debt yield", "sub": "NOI ÷ loan amount"})
sc(ch, "It's simply NOI divided by the loan amount, shown as a percent, and it ignores the interest rate completely.", ("present",), "smile",
   {"kind": "equation", "terms": ["Debt yield", "=", "NOI", "÷", "Loan amount"]})
sc(ch, f"On the loan the buyer wanted, it's {d(NOI)} over {d(LOAN)}, about {DY * 100:.1f} percent.", ("calculate",), "neutral",
   {"kind": "equation", "terms": [d(NOI), "÷", d(LOAN), "=", f"{DY * 100:.1f}%"]})
sc(ch, f"On the smaller loan, it's about {DY2 * 100:.1f} percent.", ("present",), "smile",
   {"kind": "bars", "items": [{"label": "Debt yield, loan wanted", "value": DY * 100, "text": f"{DY * 100:.1f}%"}, {"label": "Debt yield, smaller loan", "value": DY2 * 100, "text": f"{DY2 * 100:.1f}%"}]})
sc(ch, "Examiners describe lower debt yields as a sign of higher leverage, and riskier properties call for higher ones.", ("think",), "neutral")

# 10. Mistakes
ch = "Four mistakes to avoid"
sc(ch, "Let's put it together as four mistakes to avoid.", ("point_up",), "confident", {"kind": "title", "text": "4 mistakes", "sub": "that sink property deals"})
sc(ch, "Mistake one: judging a deal by gross rent instead of NOI.", ("point",), "neutral", {"kind": "checklist", "mark": "cross", "items": ["Gross rent instead of NOI"]})
sc(ch, "Mistake two: forgetting vacancy and reserves, which makes NOI look bigger than it is.", ("point",), "neutral",
   {"kind": "checklist", "mark": "cross", "items": ["Gross rent instead of NOI", "No vacancy or reserves"]})
sc(ch, "Mistake three: mixing up the cap rate with the interest rate.", ("point",), "neutral",
   {"kind": "checklist", "mark": "cross", "items": ["Gross rent instead of NOI", "No vacancy or reserves", "Cap rate = interest rate"]})
sc(ch, "Mistake four: testing the deal only at today's rate and today's rents.", ("point",), "neutral",
   {"kind": "checklist", "mark": "cross", "items": ["Gross rent instead of NOI", "No vacancy or reserves", "Cap rate = interest rate", "Only testing today"]})
sc(ch, "Each one makes a deal look safer than the bank will see it.", ("shrug",), "worried")

# 11. Recap
ch = "Recap"
sc(ch, "Here's the whole method in four lines.", ("present",), "smile", {"kind": "title", "text": "The method", "sub": "Four lines"})
sc(ch, "One: NOI is income minus vacancy and operating expenses, before any loan.", ("point",), "smile", {"kind": "checklist", "items": ["NOI = income − vacancy − expenses"]})
sc(ch, "Two: cap rate is NOI divided by price, and value moves when market cap rates move.", ("point",), "smile",
   {"kind": "checklist", "items": ["NOI = income − vacancy − expenses", "Cap rate = NOI ÷ price"]})
sc(ch, "Three: DSCR is NOI divided by the yearly loan payments.", ("point",), "smile",
   {"kind": "checklist", "items": ["NOI = income − vacancy − expenses", "Cap rate = NOI ÷ price", "DSCR = NOI ÷ debt service"]})
sc(ch, "Four: the lender's coverage target sets the maximum payment, and the payment sets the maximum loan.", ("point",), "confident",
   {"kind": "checklist", "items": ["NOI = income − vacancy − expenses", "Cap rate = NOI ÷ price", "DSCR = NOI ÷ debt service", "Target DSCR → max loan"]})
sc(ch, f"Which brings us back to the start: the bank never said no to the building.", ("present",), "smile",
   {"kind": "building", "floors": 2, "cols": 4, "label": "Same building"})
sc(ch, f"It said no to a loan the building's own income couldn't safely carry.", ("point",), "confident",
   {"kind": "compare", "left": {"title": "Asked for", "lines": [d(LOAN)]}, "right": {"title": "Income supports", "lines": [d(MAXL7)]}})
sc(ch, "Run these three numbers before you make an offer, and you'll see the deal the way the lender will.", ("celebrate",), "smile")
sc(ch, "On The Money Systems we take one real money system apart at a time, with the math on screen.", ("wave",), "smile",
   {"kind": "title", "text": "The Money Systems", "sub": "One system at a time"})
sc(ch, "If that's useful, subscribe, and tell me in the comments which number surprised you most.", ("wave",), "smile")

STORY = {
    "content_id": "MON-LF-20261208-001",
    "channel_key": C,
    "format": "longform_16x9",
    "pilot": "L1",
    # Owner/Central Command decision 2026-12-08: option A, refined (58 chars). "Would" keeps it hypothetical.
    "title": "Why a Bank Would Lend $104,815 Less | DSCR, Cap Rate & NOI",
    "title_candidates": [
        "DSCR, Cap Rate and NOI: How a Bank Sizes a Property Loan",
        "DSCR, Cap Rate and NOI: Why the Bank Cut This Loan by $104,815 (example)",
        "How Banks Size a Property Loan: NOI, Cap Rate and DSCR (One Deal)",
        "The 3 Numbers Lenders Check on Every Rental Building",
        "DSCR Explained With One 8-Unit Building, Step by Step",
    ],
    "description": (
        "DSCR, cap rate and NOI explained with one hypothetical 8-unit apartment building: why a $806,250 loan request became a "
        f"{d(MAXL7)} offer. Education only, not lending or investment advice; every number in the example is hypothetical and "
        "worked on screen.\n\nWhat you'll learn: net operating income (NOI), cap rate and direct capitalization, annual debt "
        "service, the debt service coverage ratio (DSCR), two stress tests (an 8% rate; higher vacancy and costs), how a lender sizes the "
        "maximum loan, and debt yield.\n\nSources: OCC Comptroller's Handbook, Commercial Real Estate Lending (v2.0, March 2022); "
        "OTS Examination Handbook Section 210, Appendix A, Income Property Lending (2009).\n\n"
        "Question for you: which of the three numbers do you check first?"
    ),
    "hashtags": ["#TheMoneySystems", "#RealEstateInvesting", "#DSCR", "#CapRate"],
    "tags": ["dscr explained", "cap rate", "net operating income", "debt service coverage ratio", "commercial real estate loan",
             "how banks size a loan", "debt yield", "rental property analysis"],
    # Default = option A (pending joint review). The earlier claim "Bank cut the loan" read as a real event.
    "thumbnail": {"claim": "Why the loan shrank", "number": "-$104,815", "pose": "shrug", "expression": "surprised"},
    # Three packaging options for the joint review. Every figure is from the worked example; titles say how/why, never a
    # real bank's decision; no "guaranteed", no "secret". Review picks one pair (or keeps the search title with A's thumbnail).
    "packaging_options": [
        {"id": "A", "aim": "curiosity (SELECTED 2026-12-08)", "title": "Why a Bank Would Lend $104,815 Less | DSCR, Cap Rate & NOI",
         "thumbnail": {"claim": "Why the loan shrank", "number": "-$104,815", "pose": "shrug", "expression": "surprised"}},
        {"id": "B", "aim": "search intent", "title": "DSCR, Cap Rate and NOI Explained: How Banks Size a Property Loan",
         "thumbnail": {"claim": "DSCR explained", "number": "1.25x", "pose": "point", "expression": "confident"}},
        {"id": "C", "aim": "click-through (concrete outcome)", "title": "Asked for $806K, Offered $701K: How Lenders Size Rental Loans",
         "thumbnail": {"claim": "Asked 806K got 701K", "number": "1.09x", "pose": "worried", "expression": "worried"}},
    ],
    "sources": [
        {"url": "https://www.occ.treas.gov/publications-and-resources/publications/comptrollers-handbook/files/commercial-real-estate-lending/pub-ch-commercial-real-estate.pdf",
         "title": "OCC Comptroller's Handbook: Commercial Real Estate Lending, v2.0 (March 2022)",
         "supports": ["DSCR = NOI / annual debt service (p.44)", "debt yield = NOI / loan, lower = higher leverage, riskier properties warrant higher (p.44)",
                      "direct capitalization: value = NOI / cap rate (p.44)", "appropriate DSCR depends on amortization and cash-flow volatility (p.44)",
                      "rate changes can change cap rates and property values; floating-rate debt with fixed rents hurts repayment capacity (p.12)"],
         "fetched": "2026-12-08"},
        {"url": "https://www.comptrollerofthecurrency.gov/static/ots/exam-handbook/ots-exam-handbook-210aa.pdf",
         "title": "OTS Examination Handbook Section 210, Appendix A: Income Property Lending (January 2009)",
         "supports": ["DSCR is NOI divided by total debt service", "NOI is total income net of operating expenses",
                      "total debt service includes principal and interest of all loans on the property"],
         "fetched": "2026-12-08"},
    ],
    "computed": {
        "inputs (hypothetical)": {"units": UNITS, "rent_per_unit_month": RENT, "vacancy": VAC, "operating_expenses": OPEX,
                                   "price": PRICE, "ltv": 0.75, "rate": 0.07, "amortization_years": 30, "example_dscr_target": 1.25},
        "gross": GROSS, "egi": EGI, "noi": NOI, "cap_rate": round(CAP, 5), "loan": LOAN, "monthly_7": round(M7, 2),
        "ads_7": round(ADS7), "dscr_7": round(DSCR7, 3), "monthly_8": round(M8, 2), "ads_8": round(ADS8), "dscr_8": round(DSCR8, 3),
        "noi_stress": NOI_STRESS, "dscr_stress": round(DSCR_STRESS, 3), "value_at_7_5": round(VAL75), "max_ads": MAX_ADS,
        "max_loan_7": round(MAXL7), "max_loan_8": round(MAXL8), "gap": round(GAP), "debt_yield_loan": round(DY, 4),
        "debt_yield_max_loan": round(DY2, 4),
    },
    "rights": "All visuals are original vector drawings generated in-repo (cinema/character.py, cinema/props.py); "
              "music is the in-repo synthesized bed (music_bed.py); narration is Kokoro (Apache-2.0 model). No third-party media.",
    "ai_disclosure": "REQUIRED",
    "scenes": S,
}

if __name__ == "__main__":
    (HERE / "story.json").write_text(json.dumps(STORY, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"scenes {len(S)}; words {sum(len(s['text'].split()) for s in S)}")
