# Batch 24 — script and source review package (2026-12-01)

State: **PREPARED_UNREVIEWED**. Scripts only; nothing has been rendered, delivered or scheduled. `publish_authorized: false` on every job.

Origin: the 24 ChatGPT drafts in `ops/daas_42_script_drafts.json` that batch 18 did not use, expanded to the 130–150 word gate with sources retrieved 2026-12-01. Two drafts were replaced after the duplicate check flagged them:

- `Break-even units` (Business) repeats the break-even calculation inside BIZ-20261120-001 → replaced by **Working capital**.
- `Nominal versus effective interest` (Finance) uses the same 12% → 12.68% example as the Money Systems `APR versus APY` draft → replaced by **The Rule of 72**.

Scripts target ≤138 words (≤134 for The Money Systems' slower af_heart voice) so narration lands near 55 s, inside the 50–60 s gate, based on batch-18 measurements (≈0.41 s per word).

## How to approve

Review each script against its sources. Approval is per content ID and binds to the script hash below: if a script changes, its hash changes and the approval no longer applies. Finance and Money Systems scripts are educational and carry no personal advice; please check those wording choices with extra care.

| # | Content ID | Channel | Title | Words | Script hash (first 12) |
|---|---|---|---|---|---|
| 1 | LUX-20261201-001 | DAAS-Luxury | Mechanical watch power reserve | 135 | `43c751d7125b` |
| 2 | TEC-20261201-001 | DAAS-Tech | OLED pixel aging | 138 | `edfdfce91874` |
| 3 | FIN-20261201-001 | DAAS-Finance | Expense ratios over time | 135 | `39060b9f2137` |
| 4 | BIZ-20261201-001 | DAAS-Business | Working capital | 136 | `2c1b1f2a8f76` |
| 5 | MON-20261201-001 | The Money Systems | Sinking funds | 132 | `87335b81a1d1` |
| 6 | FAC-20261201-001 | DAAS-Facts | How echoes work | 135 | `6d0489d8a390` |
| 7 | LUX-20261201-002 | DAAS-Luxury | Luxury hotel service design | 136 | `acf15bf774ea` |
| 8 | TEC-20261201-002 | DAAS-Tech | How error correction works | 135 | `69fad5180d52` |
| 9 | FIN-20261201-002 | DAAS-Finance | Liquidity risk | 136 | `104ff8b9438a` |
| 10 | BIZ-20261201-002 | DAAS-Business | Customer acquisition payback | 132 | `f2b5b3207369` |
| 11 | MON-20261201-002 | The Money Systems | APR versus APY | 131 | `553f9a4dd9b5` |
| 12 | FAC-20261201-002 | DAAS-Facts | Why soap removes grease | 136 | `cb73cf50345b` |
| 13 | LUX-20261201-003 | DAAS-Luxury | Pearl grading fundamentals | 134 | `e0696a8dfadc` |
| 14 | TEC-20261201-003 | DAAS-Tech | Why USB-C speeds differ | 133 | `66e86d133c7c` |
| 15 | FIN-20261201-003 | DAAS-Finance | Dollar cost averaging limitations | 134 | `9925e606dc96` |
| 16 | BIZ-20261201-003 | DAAS-Business | Capacity bottlenecks | 137 | `fae37e26a84a` |
| 17 | MON-20261201-003 | The Money Systems | Subscription cost audit | 134 | `2a7e8a722400` |
| 18 | FAC-20261201-003 | DAAS-Facts | Why mirrors fog | 134 | `78adcb177b8f` |
| 19 | LUX-20261201-004 | DAAS-Luxury | Sapphire versus mineral watch crystals | 136 | `a27d1ff709cf` |
| 20 | TEC-20261201-004 | DAAS-Tech | How public key encryption works | 138 | `ce146780b25b` |
| 21 | FIN-20261201-004 | DAAS-Finance | The Rule of 72 | 132 | `f9425a1ebd3f` |
| 22 | BIZ-20261201-004 | DAAS-Business | Accounts receivable aging | 133 | `1d45facf13c0` |
| 23 | MON-20261201-004 | The Money Systems | Insurance deductible tradeoffs | 134 | `7908e38e5a5d` |
| 24 | FAC-20261201-004 | DAAS-Facts | How capillary action works | 135 | `4f491e0663a8` |

## LUX-20261201-001 — Mechanical watch power reserve

Channel: DAAS-Luxury · 135 words · script hash `43c751d7125b993e69b0ef838180cdbc651766c7e6bb27666f9533673cce1b32`

> What keeps a mechanical watch running after you take it off? A coiled mainspring, wound inside a barrel, stores the energy that drives the movement. Power reserve is how long the watch keeps running after a full wind. Many modern movements offer around forty-two hours or more, and some use two barrels to go further. A longer spring generally means a longer reserve. An automatic watch winds itself through a rotor that swings as you move, but a desk-bound day may not wind it fully, so the crown still matters. Running a chronograph can also draw on that stored energy. Remember that reserve describes running time, not precision: accuracy can drift as spring tension falls. If you rotate several watches, a longer reserve means fewer stopped watches on Monday morning. Follow DAAS Luxury for more.

Sources:
- [Longines: What is power reserve on a watch?](https://www.longines.com/en-us/universe/blog/what-is-power-reserve-on-a-watch) — supports: power reserve = how long a mechanical watch runs after being fully wound; spring in a barrel stores energy; longer mainspring means longer reserve; some watches use two barrels; modern reserves from about 42 hours; automatic oscillating weight; desk wearers may need to wind
- [IWC Schaffhausen: The watch mainspring, all wound up](https://www.iwc.com/en/journal/the-watch-mainspring-all-wound-up.html) — supports: mainspring is the energy source; bigger barrel and longer spring extend the reserve; complications such as a chronograph consume energy when active; automatic rotor winds the spring
- [WatchTime: Watch movements explained](https://www.watchtime.com/lang/en-us/bltac1f25f53dbc4243/bks_article) — supports: mechanical accuracy can be affected by position, magnetism, shocks and the tension remaining in the mainspring

Origin: ChatGPT draft daas-luxury-20261120-04 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## TEC-20261201-001 — OLED pixel aging

Channel: DAAS-Tech · 138 words · script hash `edfdfce91874106f6ce71a24f31a6db01506f125fd4dd0f9d76d538cbab39ef3`

> Why do OLED makers warn you about static images? Each OLED pixel makes its own light from organic materials, and those materials gradually degrade as they are driven. If one area shows the same bright logo, taskbar or game HUD for hours, those pixels can age faster than their neighbors. The uneven wear can leave a faint ghost called burn-in. Not every ghost is permanent. Temporary image retention usually fades after varied content or a panel refresh cycle. Manufacturers fight uneven wear with pixel shifting, which nudges the image by a few pixels, and with compensation routines that measure and correct aging. Blue emitters have historically degraded faster than red or green. You can help: enable the panel's care features, use dark modes and auto-hiding taskbars, and avoid maximum brightness on static content. Follow DAAS Tech for more.

Sources:
- [Sony: Notes on using OLED TVs (about image retention)](https://www.sony.co.in/electronics/support/televisions-projectors-lcd-tvs-android-/k-75s30b/articles/00173479) — supports: OLED displays may experience permanent image retention when an image is displayed continuously or repeatedly; panel refresh and settings help prevent it
- [How-To Geek: OLED screen burn-in](https://www.howtogeek.com/687180/oled-screen-burn-in-how-worried-should-you-be/) — supports: organic materials degrade over time; permanent image retention is caused by uneven degradation of pixels
- [Acer: OLED burn-in in 2026](https://blog.acer.com/en/discussion/4509/oled-burn-in-in-2026-still-a-problem) — supports: temporary retention fades after varied content or a refresh cycle; burn-in is the permanent version; pixel shifting, panel refresh and compensation cycles correct uneven wear
- [Digit: OLED burn-in mitigation](https://www.digit.in/features/general/oled-burn-in-mitigation-the-hidden-technologies-protecting-your-display.html) — supports: blue OLED materials tend to degrade more quickly than red or green; pixel shifting moves the image by a few pixels

Origin: ChatGPT draft daas-tech-20261120-04 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## FIN-20261201-001 — Expense ratios over time

Channel: DAAS-Finance · 135 words · script hash `39060b9f2137ea87df49fdacb86560b2c83853758e5002130667c144e6deab87`

> Can a fee of half a percent really matter? Over decades, yes. The SEC illustrates this with a hypothetical one hundred thousand dollar portfolio earning four percent a year for twenty years. With a quarter-percent annual fee, it grows to roughly two hundred eight thousand dollars. With a half-percent fee, roughly one hundred ninety-nine thousand. With a one percent fee, about one hundred eighty-one thousand. The quarter-point difference alone costs around ten thousand dollars, because every dollar paid in fees also stops earning a return. Ongoing fees include fund expense ratios and advisory fees. This is a hypothetical illustration, not a forecast. A low fee does not make an investment suitable, but you should know exactly what you pay and what you receive for it. This is education, not advice. Follow DAAS Finance for more.

Sources:
- [SEC Investor.gov: How fees and expenses affect your investment portfolio](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/updated) — supports: $100,000 portfolio, 4% annual return over 20 years, ongoing fees of 0.25%, 0.50% or 1%; a 0.50% fee reduces the portfolio by about $10,000 versus 0.25%; fees reduce money earning a return
- [SEC Investor Bulletin (PDF): How fees and expenses affect your investment portfolio](https://www.sec.gov/investor/alerts/ib_fees_expenses.pdf) — supports: ongoing fees reduce portfolio value over time; chart of portfolio value from investing $100,000 over 20 years
- [SEC Investor.gov: Mutual fund and ETF fees and expenses](https://investor.gov/additional-resources/news-alerts/alerts-bulletins/investor-bulletin-mutual-fund-fees-expenses) — supports: prospectus fee table lists annual fund operating expenses

Origin: ChatGPT draft daas-finance-20261120-04 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## BIZ-20261201-001 — Working capital

Channel: DAAS-Business · 136 words · script hash `2c1b1f2a8f76e7c3014e2bad2d37541864f28ee12e0da89b8d040c9ba76e3f90`

> Can a profitable business still struggle to pay next month's bills? Yes, and working capital shows why. Working capital is current assets minus current liabilities. Current assets, such as cash, receivables and inventory, are expected to turn into cash within a year. Current liabilities are due within a year. Suppose a company has three hundred forty thousand dollars in current assets and two hundred thousand in current liabilities. Its working capital is one hundred forty thousand dollars. The current ratio expresses the same comparison as a ratio, here about one point seven to one. When current liabilities exceed current assets, it can signal a liquidity problem. But composition matters. A business holding mostly slow-moving inventory may look healthy on paper and still lack cash to pay bills when they come due. Follow DAAS Business for more.

Sources:
- [OpenStax Principles of Finance 19.1: What is working capital?](https://openstax.org/books/principles-finance/pages/19-1-what-is-working-capital) — supports: net working capital = current assets minus current liabilities; current liabilities greater than current assets could indicate a liquidity problem
- [OpenStax Principles of Finance 6.3: Liquidity ratios](https://openstax.org/books/principles-finance/pages/6-3-liquidity-ratios) — supports: the current ratio uses the same amounts as working capital, expressed as current assets divided by current liabilities
- [AccountingCoach: Working capital](https://www.accountingcoach.com/cheat-sheet/working-capital) — supports: working capital $140,000 from $340,000 current assets and $200,000 current liabilities, current ratio 1.7 to 1; mostly-inventory current assets may lack liquidity to pay liabilities when due

Origin: Claude Opus 5.5 original script on 2026-12-01, replacing ChatGPT draft daas-business-20261120-04 'Break-even units' (duplicate of the break-even example inside BIZ-20261120-001)

## MON-20261201-001 — Sinking funds

Channel: The Money Systems · 132 words · script hash `87335b81a1d1175e3db2432a3fe7dc8af2815982fe30170ac979dfc93ff9cc20`

> Why does a bill you knew was coming still feel like an emergency? Because the money was never set aside. A sinking fund fixes that. It is money you save a little at a time for a specific, expected expense, such as an annual insurance premium, or car registration. The math is simple: divide the expected cost by the months until it is due. A six hundred dollar bill in six months means saving one hundred dollars a month. Keep sinking funds separate from your emergency fund. Your emergency fund covers unknown, unplanned costs; sinking funds cover known, planned ones. If the bill changes, simply recalculate and adjust the monthly amount. Start with the next predictable expense on your calendar, and set up an automatic transfer. Follow The Money Systems for more.

Sources:
- [Experian: How to use sinking funds to save toward your goals](https://experian.com/blogs/ask-experian/how-to-use-sinking-funds-to-meet-goals) — supports: a sinking fund is money set aside regularly every month to cover a future expense; can be tracked within a single account using a budgeting app or spreadsheet
- [Empower: What is a sinking fund?](https://www.empower.com/the-currency/money/what-is-a-sinking-fund) — supports: sinking funds are for known expenses and should be separate from emergency savings for unexpected costs
- [Thrivent: What is a sinking fund?](https://www.thrivent.com/insights/budgeting-saving/what-is-a-sinking-fund-how-it-works-how-to-start-one) — supports: start with a predictable expense such as an annual insurance premium or holiday gifts; estimate the total cost

Origin: ChatGPT draft the-money-systems-20261120-04 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## FAC-20261201-001 — How echoes work

Channel: DAAS-Facts · 135 words · script hash `6d0489d8a3901fc9a4e7ce3874d21c1a49589a6097f911345f05aa6a83c32ba1`

> Why can you hear your own voice come back from a canyon wall? An echo is sound reflecting off a surface and returning to you with a delay. Sound travels through air at roughly three hundred forty-three meters per second near room temperature. Your ears and brain can only separate two sounds if they arrive about a tenth of a second apart. In that tenth of a second, sound covers about thirty-four meters, and it has to go out and come back. So the reflecting surface needs to be at least about seventeen meters away for a distinct echo. Closer walls still reflect sound, but the return blends with the original. When sound bounces between many surfaces, the reflections smear into reverberation instead. Sonar and bats use the same principle. Follow DAAS Facts for more.

Sources:
- [JoVE: What is an echo?](https://coach.jove.com/physics/sound-explained/what-is-echo) — supports: sound travels about 343 m/s at room temperature; humans cannot distinguish sounds arriving less than 0.1 s apart; minimum reflector distance about 17.15 m
- [University of Iowa (OpenStax College Physics): Speed of sound](https://pressbooks.uiowa.edu/clonedbook/chapter/speed-of-sound-frequency-and-wavelength/) — supports: speed of sound in air 331 m/s at 0 C; speed of sound varies with temperature
- [Wikipedia: Echo](https://en.wikipedia.org/wiki/Echo) — supports: an echo is a reflection of sound arriving with a delay; multiple reflections are characterized as reverberation; echoes are the basis of sonar

Origin: ChatGPT draft daas-facts-20261120-04 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## LUX-20261201-002 — Luxury hotel service design

Channel: DAAS-Luxury · 136 words · script hash `acf15bf774ea33da65b634e7357314221a1fc8ebf6e609c8e331a438ee7640a0`

> What separates a luxury hotel from an expensive one? Often, it is service you never have to ask for. Forbes Travel Guide sends anonymous inspectors who test properties against up to nine hundred standards. Those standards cover every touchpoint, from making a reservation through departure, including cleanliness, efficiency, staff knowledge and gracious service. The highest ratings expect anticipatory service: noticing a need before the guest has to explain it. That only works when information moves between teams, so a preference recorded at the front desk reaches housekeeping and the restaurant. Consistency matters more than one dramatic gesture. When comparing hotels, look past the lobby and the furniture. Look for reliable housekeeping, responsive staff and clear policies. True luxury is many small interactions working together, without making the guest manage the process. Follow DAAS Luxury for more.

Sources:
- [Forbes Travel Guide: Who we are](https://forbestravelguide.com/media-center) — supports: inspectors visit every rated property and evaluate up to 900 standards covering every touchpoint from reservation through departure, including cleanliness, efficiency, staff knowledge and gracious service
- [Hospitality Net (Forbes Travel Guide): What makes a Forbes Travel Guide Five-Star?](https://www.hospitalitynet.org/news/4110232.html) — supports: Five-Star staff must demonstrate intuitive, thoughtful and anticipatory service; inspectors test anonymously

Origin: ChatGPT draft daas-luxury-20261120-05 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## TEC-20261201-002 — How error correction works

Channel: DAAS-Tech · 135 words · script hash `69fad5180d528946f204691d4a105e0f5509cecca85eb268f56a189854a727f5`

> How can a scratched QR code still scan? Error correction. Instead of storing data once, the code adds structured redundancy, extra check information calculated from the data itself. QR codes use Reed-Solomon codes, and when the reader finds damaged or missing pieces, that structure lets it work out what the original data must have been. QR codes offer four levels. Level L can restore about seven percent of the codewords. Level M, about fifteen percent. Level Q, twenty-five percent. Level H, about thirty percent. The trade-off: more protection means more modules, so the same message produces a larger code. That is why codes with a logo printed over the middle often use a high level. The same idea protects data in storage and communications. But no code repairs unlimited damage. Follow DAAS Tech for more.

Sources:
- [KEYENCE: What is a QR code?](https://www.keyence.com/ss/products/auto_id/barcode_lecture/basic_2d/qr/) — supports: QR code developed by DENSO WAVE in 1994; Reed-Solomon code restores data when part of the code is damaged; four levels L 7%, M 15%, Q 25%, H 30%
- [Deloitte QR: QR code error correction](https://qr.deloitte.com/help/en/article/qr-code-error-correction) — supports: error correction keeps a code readable when pixels are missing; the same URL produces a bigger code at a higher level
- [Deloitte myQR: QR code error correction](https://myqr.deloitte.com/help/en/article/qr-code-error-correction) — supports: level H up to 30% damage, recommended for QR codes with an embedded logo

Origin: ChatGPT draft daas-tech-20261120-05 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## FIN-20261201-002 — Liquidity risk

Channel: DAAS-Finance · 136 words · script hash `104ff8b9438a9b2b3ef6fe5c386f6760a6735dd8a88c236d8064dc084fac4371`

> Can an investment be worth a lot on paper and still be hard to sell? Yes. That is liquidity risk. FINRA describes market liquidity as how easily you can buy or sell at a fair market price when you want to. With an illiquid security, finding a buyer can be difficult, and you may have to accept a lower price to sell quickly. Illiquid investments also tend to have wide bid-ask spreads, the gap between what buyers will pay and what sellers will accept, which quietly reduces returns. Under market stress, investors often rush toward the most liquid assets, and illiquid ones can become even harder to trade. Before investing, consider when you might need the cash and whether the asset can be sold in time. This is education, not advice. Follow DAAS Finance for more.

Sources:
- [FINRA: Understanding market liquidity and your investments](https://www.finra.org/investors/insights/market-liquidity-risk) — supports: market liquidity is how easily you can buy or sell at a fair market price; illiquid securities may require accepting a lower price to sell quickly; wide bid-ask spreads
- [FINRA (syndication): Understanding market liquidity and your investments](https://syndication.finra.org/node/1171) — supports: large spreads reduce returns; illiquid investments can be hard to value; during market stress illiquid investments may become even less liquid
- [FINRA: Bond liquidity, factors to consider and questions to ask](https://www.finra.org/investors/insights/bond-liquidity-factors-questions) — supports: potential for decreased liquidity and losses for investors who sell before maturity during market stress

Origin: ChatGPT draft daas-finance-20261120-05 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## BIZ-20261201-002 — Customer acquisition payback

Channel: DAAS-Business · 132 words · script hash `f2b5b32073690716c9ba39b2e81fad6dbfb75ef14c0c24b8d6580cd85d608948`

> How long does it take a new customer to pay back what you spent to win them? That is customer acquisition cost payback. First, customer acquisition cost, or CAC, is your sales and marketing spend divided by the number of new customers you acquired. Then divide CAC by the monthly gross profit each customer generates. Suppose you spend five thousand dollars and win one hundred customers. CAC is fifty dollars. If each customer produces twenty-five dollars of gross profit a month, payback takes two months. Use gross profit, not revenue, because only the margin you keep can repay acquisition spending. If they cancel before the payback month, you never recover the cost. A short payback frees cash sooner, but it is not the same as lifetime profitability. Follow DAAS Business for more.

Sources:
- [Shopify: CAC payback period](https://www.shopify.com/ie/blog/cac-payback-period) — supports: CAC = sales and marketing spend divided by customers acquired ($5,000 / 100 = $50); payback = CAC / average monthly gross profit per customer
- [Stripe: What is the CAC payback period?](https://stripe.com/en-cn/resources/more/what-is-the-cac-payback-period) — supports: time to recover the cost of acquiring a new customer; CAC divided by monthly profit per customer
- [Rework: CAC payback optimization](https://resources.rework.com/fr/libraries/growth-frameworks/cac-payback-optimization) — supports: gross-margin-adjusted payback matches cash; compare customer lifetime against payback period

Origin: ChatGPT draft daas-business-20261120-05 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## MON-20261201-002 — APR versus APY

Channel: The Money Systems · 131 words · script hash `553f9a4dd9b5f8c443c73a623bc0ab790413ba66c7238472b1726d104fd360b0`

> APR and APY sound alike, but they measure different things. APR, annual percentage rate, describes the yearly cost of borrowing on loans and credit cards, and depending on the product it can include certain fees. APY, annual percentage yield, describes what a deposit account earns in a year, and it always includes the effect of compounding. Compounding means you earn interest on your interest. Here is an example. A savings account paying five percent, compounded monthly, has an APY of about five point one two percent. Always use the right measure for the right job. Compare loans by APR and read the fees. Compare savings accounts by APY. And remember: on debt, compounding works against you, so the headline rate is rarely the whole story. Follow The Money Systems for more.

Sources:
- [CFPB: How does compound interest work?](https://consumerfinance.gov/ask-cfpb/how-does-compound-interest-work-en-1683) — supports: compound interest is earning interest on money saved and on the interest earned along the way
- [Experian: APR vs. APY](https://www.experian.com/blogs/ask-experian/apr-vs-apy/) — supports: APR is what you pay each year to borrow; APY is what you earn on savings; APY includes compounding; APR may include fees depending on the product
- [Bankrate: Differences between APR and APY](https://www.bankrate.com/credit-cards/zero-interest/differences-apr-apy) — supports: APR refers to interest owed while APY shows interest earned; compounding is considered with APYs but not with APRs

Origin: ChatGPT draft the-money-systems-20261120-05 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## FAC-20261201-002 — Why soap removes grease

Channel: DAAS-Facts · 136 words · script hash `cb73cf50345b5915ed1f607486e045bf9c15630242e56bf1ce5b874fa89afc21`

> Why can't water alone wash grease off a pan? Because oil and water do not mix. Soap solves that with a molecule that has two very different ends. One end is ionic and hydrophilic, meaning it is attracted to water. The other end is a long hydrocarbon tail that is hydrophobic, repelled by water but drawn to oils and grease. When you wash, the tails push into the grease while the heads stay in the water. The soap molecules then surround tiny bits of oil, forming clusters called micelles, with the oily centers hidden inside and the water-loving heads facing out. Those clusters can be rinsed away instead of sticking back to the surface. Soap has been used for about five thousand years, and the chemistry still works the same way. Follow DAAS Facts for more.

Sources:
- [OpenStax Organic Chemistry 27.2: Soap](https://openstax.org/books/organic-chemistry/pages/27-2-soap) — supports: soap used for nearly 5000 years; carboxylate end is ionic and hydrophilic; long hydrocarbon portion is nonpolar and hydrophobic; molecules form spherical clusters called micelles
- [Britannica: How does soap work?](https://www.britannica.com/story/how-does-soap-work) — supports: hydrophilic polar end and hydrophobic end attracted to grease; soap molecules surround oily dirt forming micelles that wash down the drain
- [University of Illinois Physics Van: How does soap work?](https://van.physics.illinois.edu/qa/listing.php?id=465) — supports: grease will not mix with water; soap molecules have a hydrophilic part and a hydrophobic part; scrubbing helps

Origin: ChatGPT draft daas-facts-20261120-05 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## LUX-20261201-003 — Pearl grading fundamentals

Channel: DAAS-Luxury · 134 words · script hash `e0696a8dfadcc46857b83f63d3e1634b074b05b85c89ef0d137d3437a6f67e60`

> Two pearls of the same size can differ dramatically in value. Why? The Gemological Institute of America evaluates pearls using seven value factors: size, shape, color, luster, surface, nacre and matching. Luster, the sharpness and brightness of reflections on the surface, may be the most important. In cultured pearls, round is the hardest shape to grow, so it is generally the most valuable when other factors are equal. Surface blemishes matter most when they are numerous or visible. Nacre thickness affects durability as well as beauty. For a strand or a pair of earrings, the pearls should match across all of these factors. Ask what type of pearl you are buying, how it was evaluated and whether it has been treated. A clear description beats a mysterious letter grade. Follow DAAS Luxury for more.

Sources:
- [GIA: Pearl quality factors](https://www.gia.edu/pearl-quality-factor) — supports: seven value factors size, shape, color, luster, surface quality, nacre quality and matching; luster might be the most important; round is the rarest cultured shape and generally most valuable when other factors are equal; multiple-pearl jewelry should match
- [GIA: Pearl description](https://gia.edu/pearl) — supports: luster = sharp bright reflections; spherical most valued but symmetrical drops also sought; nacre thickness evaluated for durability
- [GIA: Pearl buyer's guide](https://www.gia.edu/pearl/buyers-guide) — supports: numerous or severe surface characteristics can affect durability and depress value

Origin: ChatGPT draft daas-luxury-20261120-06 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## TEC-20261201-003 — Why USB-C speeds differ

Channel: DAAS-Tech · 133 words · script hash `66e86d133c7c419928e545ecedbb808a1149fdfa95e1db845804237f536daa8d`

> Two USB-C cables can look identical and perform completely differently. Why? USB-C describes the shape of the connector, not a guaranteed speed, charging power or video capability. A basic USB 2 cable tops out at four hundred eighty megabits per second, while certified USB4 cables can carry forty or even eighty gigabits. Power differs too. The USB Implementers Forum now requires certified USB-C to USB-C cables to be labeled with a sixty-watt or two-hundred-forty-watt power rating, and speed logos show the data rate. The slowest part of the chain sets the result, so a fast laptop port paired with a slow cable runs at the cable's speed. Before buying, check the data rate, wattage and any display support you need. The plug shape is only where compatibility begins. Follow DAAS Tech for more.

Sources:
- [USB-IF: USB Type-C cable certification](https://usb.org/node/596) — supports: all USB-C to USB-C cables in the compliance program must be labelled with a 60W or 240W power capability
- [USB-IF press release: Certified USB Type-C cable power rating logos](https://www.businesswire.com/news/home/20210930005098/en) — supports: certified cables feature logos for 60W or 240W; USB4 Version 2.0 enables 80Gbps over USB Type-C
- [Acroname: Why are USB-C cable names so confusing?](https://acroname.com/blog/cable-shopping-guide-why-are-usb-c-cable-names-so-confusing) — supports: USB 2 cables are limited to 480 Mbps; confirm resolution and frame rate support; data rate depends on cable type and length
- [Tom's Hardware: New USB logos show charging capabilities](https://www.tomshardware.com/news/usb-if-reveals-new-usb-type-c-power-rating-logos) — supports: cable logos show 60W or 240W and supported data rates such as 40Gbps

Origin: ChatGPT draft daas-tech-20261120-06 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## FIN-20261201-003 — Dollar cost averaging limitations

Channel: DAAS-Finance · 134 words · script hash `9925e606dc960c59e76a5f0495f1d933edbd2eb6d0a2c7b0f7ac0175ec10b469`

> Is investing a fixed amount every month a guaranteed winning strategy? No. That routine is called dollar-cost averaging. Because the amount stays fixed, it buys more shares when prices are low and fewer when prices are high. It can build discipline. But it does not assure a profit or protect against loss in declining markets. There is also a trade-off. If you already hold a lump sum, spreading it out leaves part of the money uninvested, which can cost you if markets rise in the meantime. FINRA notes that this opportunity-cost argument does not apply when you invest from each paycheck through a workplace plan, because that money arrives over time anyway. Choose based on your goals and risk tolerance, not on a promise. This is education, not advice. Follow DAAS Finance for more.

Sources:
- [FINRA: The benefits and limitations of dollar-cost averaging](https://www.finra.org/investors/insights/dollar-cost-averaging) — supports: benefits and limitations of investing a fixed amount at regular intervals
- [FINRA: Three things to know about dollar-cost averaging](https://www.finra.org/investors/insights/three-things-know-about-dollar-cost-averaging) — supports: the opportunity cost argument does not apply to defined contribution plans because money is invested as it is earned
- [Fidelity: Guide to dollar-cost averaging](https://www.fidelity.com/learning-center/personal-finance/guide-to-dollar-cost-averaging) — supports: dollar-cost averaging does not ensure a profit or protect against loss in declining markets

Origin: ChatGPT draft daas-finance-20261120-06 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## BIZ-20261201-003 — Capacity bottlenecks

Channel: DAAS-Business · 137 words · script hash `fae37e26a84a8687e3def9c177c97df123cc5bbe170ab9b66df2a7292fa533cf`

> Why can a busy factory still ship slowly? Picture a line where one station handles ten units an hour and the next handles six. In steady conditions, the whole line produces about six. The slower station is the constraint, or bottleneck. Speeding up the faster station does not raise output; it just piles up work waiting in front of the bottleneck. The theory of constraints, developed by Eliyahu Goldratt, turns this into five focusing steps: identify the constraint, exploit it by keeping it productive, subordinate everything else to it, elevate its capacity, then repeat. That last step matters, because when one bottleneck is fixed, another usually becomes the limit. Downtime, quality problems and even demand can be constraints too. Measure finished output through the whole system, not how busy each station looks. Follow DAAS Business for more.

Sources:
- [SAGE Encyclopedia of Management Theory: Theory of constraints](https://sk.sagepub.com/ency/edvol/embed/encyclopedia-of-management-theory/chpt/theory-constraints) — supports: TOC developed by Eliyahu M. Goldratt; a system performs only as well as its weakest link; five iterative focusing steps address constraints (bottlenecks) to increase throughput
- [Wikipedia: Theory of constraints in streamline manufacturing](https://en.wikipedia.org/wiki/Theory_of_Constraints_in_streamline_manufacturing) — supports: time spent maximising non-bottleneck processes provides no benefit; steps include identify, exploit, subordinate, elevate and repeat; attention turns to the next bottleneck

Origin: ChatGPT draft daas-business-20261120-06 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## MON-20261201-003 — Subscription cost audit

Channel: The Money Systems · 134 words · script hash `2a7e8a7224008e96e0b29381b5297d9ec29a98bbe545182f60a2f4e6fa7c16f6`

> A twelve dollar monthly subscription costs one hundred forty-four dollars a year. How many of those are you paying for? Start by listing every recurring charge, including annual renewals. Your bank and card statements are the most complete record, because forgotten subscriptions rarely live in one app. For each one, ask: do I use it, does it overlap with another service, and what happens if I cancel? Watch free trials closely. The FTC warns that if you miss the cancellation deadline, you will probably be charged, so put the end date on your calendar. When you cancel, keep a record and check later statements for charges that continue. The goal is not to cancel everything you enjoy. It is to stop paying for what no longer delivers value. Follow The Money Systems for more.

Sources:
- [FTC Consumer Advice: Getting out of free trials, auto-renewals and negative option subscriptions](https://consumer.ftc.gov/getting-out-free-trials-auto-renewals-negative-option-subscriptions) — supports: if you do not cancel on time you will probably be charged; mark your calendar before the trial ends
- [FTC Consumer Advice: Canceling subscriptions](https://consumer.ftc.gov/node/81042) — supports: keep a copy of your cancellation request and notes; watch bank or credit card statements for charges after cancelling
- [AARP: Manage unwanted subscriptions](https://www.aarp.org/personal-technology/manage-unwanted-subscriptions/) — supports: monitor credit and debit card statements for charges you may not be aware of

Origin: ChatGPT draft the-money-systems-20261120-06 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## FAC-20261201-003 — Why mirrors fog

Channel: DAAS-Facts · 134 words · script hash `78adcb177b8f9790c794da1b6e48b73cbb4064c289600ac38aa9bfe62b00a4f0`

> Why does the bathroom mirror fog up after a hot shower? The steam fills the air with water vapor. Every parcel of air has a dew point, the temperature at which its water vapor condenses into liquid. Warm, humid air has a high dew point. The mirror is cooler than that air. When the humid air touches it, the air right at the surface cools below its dew point, and water vapor condenses into countless tiny droplets on the glass. Those droplets break up the smooth reflection, so the mirror looks cloudy. To prevent fog, lower the humidity with a fan or an open window, or keep the mirror's surface warmer than the dew point. The mirror is not damaged. It is simply wearing a thin coat of water. Follow DAAS Facts for more.

Sources:
- [NOAA: Fast facts on condensation](https://www.noaa.gov/node/8545) — supports: when water vapor cools to the dew point it changes to liquid (condensation); air in contact with a cold glass is cooled below the dew point and vapor condenses on the glass
- [National Weather Service: What is dewpoint?](https://www.weather.gov/ilx/swop-springtopics3) — supports: dewpoint measures how much moisture the air contains; warm air holds more water vapor; at saturation vapor condenses into droplets
- [National Geographic Education: Condensation](https://education.nationalgeographic.org/resource/condensation) — supports: dew point is the temperature at which condensation happens; warm air hitting a cold surface condenses into droplets on cans or glasses

Origin: ChatGPT draft daas-facts-20261120-06 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## LUX-20261201-004 — Sapphire versus mineral watch crystals

Channel: DAAS-Luxury · 136 words · script hash `a27d1ff709cf18d03b8c3e3c3e45460154f64f5214dbdca6898cbec03c9db866`

> Why do so many luxury watches advertise a sapphire crystal? The crystal is the clear cover protecting the dial. Watch sapphire is synthetic, made from crystallized aluminium oxide, and it rates nine on the Mohs hardness scale, second only to diamond. That makes it extremely difficult to scratch. Mineral glass usually rates around five to six, harder when heat or chemically treated, so it is more affordable but scratches more easily. Acrylic is softer still, yet it is flexible and shatter-resistant, and light scratches can often be polished out. Here is the trade-off: hardness is not toughness. Sapphire's rigidity can make it more vulnerable to cracking from a sharp impact. Choose for how you live. The best crystal is the one that suits your use, not just the most prestigious name. Follow DAAS Luxury for more.

Sources:
- [Timex: What is a watch crystal and why does it matter?](https://timex.com/blogs/the-timex-blog/watch-care-basics-what-is-a-watch-crystal-and-why-does-it-matter) — supports: acrylic Mohs about 3, flexible and shatter-resistant; mineral glass about 5-6 and harder when treated; sapphire about 9, scratch-resistant but its rigidity makes it more vulnerable to cracks
- [Longines: Sapphire crystal](https://www.longines.com/en-ca/universe/blog/sapphire) — supports: synthetic sapphire protects the dial; durable and scratch resistant; ranks 9 on the Mohs scale, second only to diamond
- [Monochrome Watches: Comprehensive guide to watch crystals](https://monochrome-watches.com/technical-perspective-comprehensive-guide-to-watch-crystals-plexiglass-mineral-hesalite-sapphire-crystal-history-pros-and-cons) — supports: acrylic scratches are easier to polish out and acrylic is less likely to shatter; mineral glass is heat-tempered or chemically treated

Origin: ChatGPT draft daas-luxury-20261120-07 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## TEC-20261201-004 — How public key encryption works

Channel: DAAS-Tech · 138 words · script hash `ce146780b25bf6d5000516c72629f4d40f032fad2ed77149f9ab7d4a865dcb4b`

> How can a stranger send you a secret without first agreeing on a secret key? Public-key cryptography uses two mathematically related keys. You publish the public key; the private key never leaves your control. Anyone can use your public key to encrypt a message, but only your private key can decrypt it. Knowing the public key gives no practical way to work out the private one. In reverse, the private key can create a digital signature that anyone holding the public key can verify. In practice, public-key methods are slow for bulk data, so systems typically use them to establish a shared symmetric key, then encrypt everything else with that faster key. The weak point is trust: you must be sure the public key really belongs to the person you think it does. Follow DAAS Tech for more.

Sources:
- [NIST CSRC Glossary: Public and private key](https://csrc.nist.gov/glossary/term/public_and_private_key) — supports: keys have a unique relationship; information encrypted with one key can only be decrypted with the other; the private key is kept secret and the public key shared; a public key can be used to send a confidential message to the private key holder
- [NIST CSRC Glossary: Public key cryptography](https://csrc.nist.gov/glossary/term/public_key_cryptography) — supports: two separate keys, one to encrypt or sign and one to decrypt or verify the signature
- [NIST CSRC: Key management](https://csrc.nist.gov/projects/key-management) — supports: hybrid techniques commonly use public-key techniques to establish symmetric key encryption keys
- [IEEE Technology Navigator: Public key](https://technav.ieee.org/topic/public-key/) — supports: knowing the public key provides no practical means of deriving the private key

Origin: ChatGPT draft daas-tech-20261120-07 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## FIN-20261201-004 — The Rule of 72

Channel: DAAS-Finance · 132 words · script hash `f9425a1ebd3f0eb8c7f096ef3ae599523b604656bee0fad74dd0f455012f06e9`

> How long does it take money to double? There is a quick shortcut called the Rule of 72. Divide seventy-two by the annual rate of return, written as a whole number. At six percent, seventy-two divided by six is twelve, so money doubles in roughly twelve years. At nine percent, about eight years. The exact answer at six percent is closer to eleven point nine years, so the rule is an approximation that works best for rates around six to ten percent. It also assumes a steady, compounded rate, which real investments rarely deliver. The same shortcut works in reverse for costs. At three percent inflation, prices roughly double in twenty-four years. Use it for quick intuition, then run the full calculation. This is education, not advice. Follow DAAS Finance for more.

Sources:
- [AccountingCoach: Double your money, the Rule of 72](https://www.accountingcoach.com/future-value-of-a-single-amount/explanation/8) — supports: divide 72 by the annual interest rate; at 6% money doubles in about 12 years; 9% needed to double every 8 years
- [Bankrate: Rule of 72, what it is and how to use it](https://www.bankrate.com/investing/what-is-the-rule-of-72/) — supports: divide 72 by the rate as a percentage to estimate doubling time; the rule can also be applied to inflation to estimate when buying power halves
- [Investing.com Academy: What is the Rule of 72?](https://investing.com/academy/analysis/rule-of-72) — supports: works on compounded rates of return; most accurate for rates from about 6% to 10%

Origin: Claude Opus 5.5 original script on 2026-12-01, replacing ChatGPT draft daas-finance-20261120-07 'Nominal versus effective interest' (near-duplicate of the Money Systems APR versus APY example)

## BIZ-20261201-004 — Accounts receivable aging

Channel: DAAS-Business · 133 words · script hash `1d45facf13c03581161b9c59177d42eb59408a4960593694b09cb66299e1891e`

> An unpaid invoice is not cash in the bank. How do you know which ones need attention? An accounts receivable aging report. It groups unpaid invoices by how long they have been outstanding. A common layout uses buckets for current, one to thirty days past due, thirty-one to sixty, sixty-one to ninety, and over ninety days. Each customer's balances sit in a row, so slow payers stand out. The older an invoice gets, the lower the chance of collecting it, and many businesses apply a higher estimated uncollectible percentage to older buckets when estimating bad debts. Use the report to prioritize follow-up, and spot customers who need a conversation about terms. Older balances are not automatically lost, but they deserve faster action. Review it on a regular schedule. Follow DAAS Business for more.

Sources:
- [NetSuite: Accounts receivable aging](https://www.netsuite.com/portal/resource/articles/accounting/accounts-receivable-aging.shtml) — supports: AR aging categorizes unpaid receivables by length of time past due; buckets such as current, 1-30, 31-60, 61-90 and over 90 days
- [OpenStax Principles of Finance 19.4: Receivables management](https://openstax.org/books/principles-finance/pages/19-4-receivables-management) — supports: aging categories are assigned uncollectible percentages that rise with age; categories are summed to estimate uncollectible balances
- [Lumen Learning: Accounts receivable aging analysis](https://courses.lumenlearning.com/suny-clinton-financialaccounting/chapter/accounts-receivable-aging-analysis/) — supports: probability of collecting falls as receivables age

Origin: ChatGPT draft daas-business-20261120-07 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## MON-20261201-004 — Insurance deductible tradeoffs

Channel: The Money Systems · 134 words · script hash `7908e38e5a5daed108b4b665fd300f7f2c7bab7019da272bdd829e1056ad696d`

> Should you raise your insurance deductible to cut your premium? Maybe, but understand the trade. A deductible is the amount you pay before your insurer starts paying its share of a covered claim. Choosing a higher deductible usually lowers your premium, because you are taking on more of the risk yourself. Here is simple arithmetic. Say raising a deductible by five hundred dollars saves one hundred dollars a year. You would need five claim-free years just to bank that five hundred dollars, and a claim could arrive in year one. The National Association of Insurance Commissioners gives a clear rule: if you raise your deductible, make sure you have the money to pay it out of pocket. The cheapest policy can become expensive the day you need it. Follow The Money Systems for more.

Sources:
- [NAIC: Why are my insurance premiums increasing?](https://content.naic.org/article/why-are-my-insurance-premiums-increasing) — supports: a deductible is the amount you pay before the insurer pays its share of claim costs; choosing a higher deductible reduces the premium
- [NAIC: Consumer guidance on lowering costs](https://content.naic.org/es/node/12084) — supports: increase your deductible, but make sure you have the money to pay out of pocket if you file a claim
- [FinanceBuzz: Why a higher deductible lowers premiums](https://financebuzz.com/why-higher-deductible-lowers-insurance-premiums) — supports: a higher deductible means the insurer takes on less financial risk, resulting in lower premiums

Origin: ChatGPT draft the-money-systems-20261120-07 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01

## FAC-20261201-004 — How capillary action works

Channel: DAAS-Facts · 135 words · script hash `4f491e0663a8c9f1bff82ef73d8eed64bc3d21d1b39e6baead1d8751d02717a9`

> Dip the corner of a paper towel in water and the water climbs up, seemingly defying gravity. How? Capillary action. It depends on two attractions. Cohesion is water molecules sticking to each other. Adhesion is water molecules sticking to other materials, such as the fibers of the towel. When adhesion to the surrounding surfaces is stronger than the cohesion inside the liquid, water creeps up through narrow spaces, dragging neighboring molecules along. Surface tension and gravity set the limit. The water keeps rising until its weight balances the pull. Narrower tubes lift water higher than wider ones. Paper towels work because they are full of tiny gaps between fibers. Capillary action also helps move water into plant roots and through soil. Next time you wipe a spill, watch it happen. Follow DAAS Facts for more.

Sources:
- [USGS Water Science School: Capillary action and water](https://www.usgs.gov/water-science-school/science/capillary-action-and-water) — supports: paper towel demonstration; adhesion and cohesion help water move into roots and plants; height limited by surface tension and gravity
- [USGS Water Science School (archived): Capillary action](https://webarchive.library.unt.edu/web/20130216102408/http:/ga.water.usgs.gov/edu/capillaryaction.html) — supports: movement of water within spaces of a porous material due to adhesion, cohesion and surface tension; occurs when adhesion to the walls is stronger than cohesion; water keeps rising until gravity is too much
- [USGS: Narrower tube openings allow capillary action to pull water higher](https://www.usgs.gov/media/images/narrower-tube-openings-allow-capillary-action-pull-water-higher) — supports: narrower tubes pull water higher; cohesion and adhesion explained

Origin: ChatGPT draft daas-facts-20261120-07 (2026-11-20), expanded to the 130-150 word gate with sourced detail by Claude Opus 5.5 on 2026-12-01
