# C 2008-2009: hindsight findings

**HINDSIGHT.** Everything here is computed from `outcome.json` (labels: what the stock did after each date). These are hypotheses
for the live model, never inputs: nothing below may feed `retro/facts/C.json`, `retro/build_c.py`, the engine or any rule
(retro/README.md, "The one rule"). The models, validation outputs, README section and firewall result were committed and pushed before
any outcome was computed. Tables: `python3 retro/generators/c/findings_tables.py 2008,2009`. The 2-year hurdle is 15%/yr (+32.2%).
Returns are on Yahoo's split-adjusted series with dividends; every date has its full 2- and 3-year horizon.

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY | Median m12-24 avg price |
|---|---|---|---|---|---|---|
| 2008, CHEAP and BUY on FY06's $4.25 (2008-01-04, 2008-01-11) | 2 | -83.3% | -84.0% to -83.3% | 0 | 0 | -87.1% |
| 2008, RICH and AVOID on FY07's $0.72 and $0.68 (2008-01-16 to 2008-11-14) | 44 | -78.6% | -86.0% to -54.8% | 0 | 0 | -80.7% |
| 2008, CHEAP and BUY (2008-11-21, $3.77) | 1 | +13.5% | | 0 | 0 | |
| 2008-2009, RICH, WATCHLIST or ACCUMULATE (2008-11-28 to 2009-01-09) | 7 | -32.9% | -50.3% to -26.7% | 0 | 0 | -48.9% |
| 2009, CHEAP and BUY on the Q4 2008 print (2009-01-16 to 2009-04-09) | 13 | +56.1% | +23.3% to +340.8% | 12 | 5 | +50.5% |
| 2009, CHEAP and BUY on the Q1 2009 print (2009-04-17 to 2009-07-10) | 13 | +20.9% | +9.3% to +62.3% | 4 | 1 | +24.4% |
| 2009, CHEAP and BUY on the Q2 2009 print (2009-07-17 to 2009-10-09) | 13 | -41.4% | -46.8% to +47.5% | 1 | 1 | -5.1% |
| 2009, CHEAP and BUY on the Q3 2009 print (2009-10-16 to 2009-12-31) | 12 | -27.1% | -41.7% to -16.4% | 0 | 0 | -1.8% |

Over three years 0 of 53 dates of 2008 and 4 of 52 of 2009 cleared the hurdle; 3 beat SPY. Every 2008 date went through an 86-97%
drawdown within two years.

## What stands out (hypotheses)

1. **The RICH/AVOID call of 2008 held on every one of its 44 dates** (-55% to -86% in two years, none beat SPY). It rests on the batch's
   largest judgement call, FY2007 kept at GAAP with its Q4 sub-prime write-downs and credit costs in: FY07's $0.72 made a $20-30 stock look
   like 27-41x. Read the other way (the write-downs as one-offs, FY06's $4.25 as the anchor), 42 of those dates would have been CHEAP and
   wrong. That the call worked here is not evidence for it: it was decided by a builder who knows what followed, and the two CHEAP dates
   before the Q4 2007 print (on FY06's $4.25, 6.6x) lost 83%. Hypothesis for the live model: a bank's trailing year that already carries
   large marks is a better anchor than the cleaner year before it; test on other banks and other cycles before any change, and never by
   re-reading this batch.
2. **CHEAP in 2009 split by how far the price had already fallen.** The 13 dates on the Q4 2008 print (the February-March 2009 trough
   included, $1.03-3.91) returned a median +56% (12 of 13 cleared the hurdle; +341% from 2009-03-06). The 25 dates from the Q2 2009 print on,
   at $2.73-5.23, returned a median of -30.5%, none of the last 12 positive. The model's P/E stayed at 1.7-8.9x throughout: it priced the
   stock against FY07's per-share EPS on the pre-2009 share count, while the 2009 exchange offers more than doubled the diluted shares
   (5,989 million in Q2 2009 to 12,216 million in Q3 2009). Hypothesis: a per-share anchor from before a large conversion of preferred
   into common overstates the current year's EPS for every share after it; the buyback term (the history's share counts to 2008) never
   saw the dilution.
3. **The asset guarantee rally read as RICH.** The 7 dates from 2008-11-28 to 2009-01-09 ($6.71-8.29 after the November rescue,
   9.9-12.2x FY07's $0.68) were RICH and lost 27-50% over two years; the one CHEAP date in between, 2008-11-21 at $3.77, returned +13.5%.
4. **The EPP floor did not bound a bank in a crisis.** On FY07's EPS the floor sat at $7.67-9.36 from 2008; the price went through it in
   November 2008 and fell to $1.03 on 2009-03-06. As with WFC, a trough multiple from a calm decade says little about a bank whose earnings and
   equity are both in question (hypothesis).
5. **Scenario landing:** BASE 65, BEAR 40. The profile drift field shows today's reading as CYCLICAL ("Restructuring money-center bank")
   against DURABLE then (label only).

## Not concluded

One stock over two years mostly tests "buy lower" (retro/README.md, "Scoring a single stock"). Nothing here is evidence for or against the
bank signal set as a whole; testing it needs the other banks on the same dates. The 2008-2009 dates of C, JPM, WFC, BAC and GS together
would be a first such test.

# C 2010-2013: hindsight findings

**HINDSIGHT**, as above: computed from `outcome.json` after the 2010-2013 models, validation outputs, README section and firewall result
were committed and pushed; hypotheses, never inputs. Tables: `python3 retro/generators/c/findings_tables.py 2010,2011,2012,2013`. Every
date has its full 2-year horizon (the 2-year hurdle +32.2%).

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY |
|---|---|---|---|---|---|
| 2010, CHEAP on FY07's $0.53 (BUY 19, ACCUMULATE 15, WATCHLIST 18) | 52 | -18.4% | -36.8% to +4.3% | 0 | 0 |
| 2011, CHEAP and BUY on FY10's $0.35 (2011-01-19 to 2011-04-15) | 13 | -5.2% | -12.3% to +4.3% | 0 | 0 |
| 2011, RICH and AVOID (2011-04-19 to 2011-12-30) | 32 | +58.3% | -0.4% to +97.6% | 20 | 21 |
| 2011, CHEAP (WATCHLIST or AVOID) in September-November | 7 | +95.9% | -17.6% to +125.9% | 5 | 5 |
| 2012, RICH and AVOID on FY10's and FY11's EPS | 52 | +52.8% | +28.0% to +88.8% | 50 | 37 |
| 2013, RICH and AVOID on FY11's and FY12's EPS | 53 | +11.1% | -1.5% to +28.1% | 0 | 0 |

The class held on 0 of 52 dates of 2010, 15 of 52 of 2011, 2 of 52 of 2012 and 53 of 53 of 2013. Scenario landing over two years:
BULL 142, BASE 35, BEAR 32.

## What stands out (hypotheses)

1. **CHEAP on a pre-dilution anchor lost again.** All 52 dates of 2010 were CHEAP on FY07's $0.53, a per-share figure on the 2007 share
   count, while the 2009 exchange offers and issuance had multiplied the diluted shares about five times (4.9 billion in 2007 to 29.7
   billion in 2010, pre-split); none cleared the hurdle or beat SPY. It repeats finding 2 of 2008-2009: an anchor from before a large
   conversion into common overstates per-share earnings for every share after it.
2. **RICH in 2011-2012 was mostly wrong, and it rests on BEAR.** The 84 RICH and AVOID dates of April 2011 to December 2012 returned a
   median +55% over two years (70 cleared the hurdle) at 6-14x the last full year. Their class follows BEAR, which stays 2006-2007's
   -86.9%/yr on every date because FY2008 and FY2009 are gaps; read with FY2007 excluded (the 2008-2009 batch's largest call), 35 of them
   would have been CHEAP. Hypothesis: a bear case taken from the year that opened a crisis keeps a bank's classes pinned for years after
   it has repaired its earnings; a rule bounding how old the worst year can be is worth testing on other tickers, never by re-reading
   this batch.
3. **The 2013 RICH call held on all 53 dates** (median +11.1%, none beat SPY), on FY12's $2.49 and $2.46 at about 16-21x: the one
   stretch where the price had run ahead of the last full year.
4. **The September-November 2011 CHEAP dates** (the 2011 trough, about $23-29) returned a median +96%; the classifier flipped between
   CHEAP and RICH there as the price crossed its own percentiles, not on any new fact.

## Not concluded

One stock over four years mostly tests "buy lower" and the stale-anchor effect (retro/README.md, "Scoring a single stock"). The bank
signal set is not tested by this; the 2010-2013 dates of C, JPM, WFC and BAC together would be a first such test.

# C 2014-2017: hindsight findings

**HINDSIGHT**, as above: computed from `outcome.json` after the 2014-2017 models, validation outputs, README section and firewall result
were committed and pushed; hypotheses, never inputs. Tables: `python3 retro/generators/c/findings_tables.py 2014,2015,2016,2017`. Every
date has its full 2-year horizon (the 2-year hurdle +32.2%).

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY |
|---|---|---|---|---|---|
| 2014, RICH and AVOID on FY12's, FY13's EPS ($46-56, 11-13x after the Q4 2013 print) | 51 | -8.3% | -23.7% to +13.1% | 0 | 1 |
| 2015, RICH and AVOID (on FY14's $2.20 from the Q4 2014 print, 22-27x) | 53 | +19.7% | +10.4% to +51.1% | 18 | 28 |
| 2016, CHEAP (WATCHLIST 8, AVOID 4) on FY15's $5.42 at 6.9-7.9x, 2016-01-15 to 2016-04-08 | 12 | +88.0% | +62.8% to +103.5% | 12 | 12 |
| 2016, RICH and AVOID on FY15's $5.42 (7.4-11.3x) | 40 | +54.7% | -13.5% to +73.5% | 32 | 32 |
| 2017, RICH and AVOID on FY15's and FY16's EPS (11-16x) | 52 | +9.2% | -5.5% to +25.5% | 0 | 0 |

The class held on 50 of 51 dates of 2014, 25 of 53 of 2015, 20 of 52 of 2016 (all 12 CHEAP, 8 of 40 RICH) and 52 of 52 of 2017.
Scenario landing over two years: BULL 202, BASE 6.

## What stands out (hypotheses)

1. **The one CHEAP call won, on a recent anchor.** The 12 CHEAP dates of January-April 2016 ($37.5-43, 6.9-7.9x FY15's $5.42, the 2016
   trough) all cleared the hurdle and beat SPY (median +88%). Unlike the CHEAP calls of 2008-2010, the anchor was the last full year on
   the current share base. Hypothesis: the stale-anchor failures of the earlier findings are about pre-recapitalization anchors, not
   about CHEAP on a bank as such.
2. **RICH at 7-11x in 2016 was wrong, and it rests on the buyback term.** The 40 RICH dates of 2016 returned a median +55% (32 cleared
   the hurdle) at 7.4-11.3x the last full year. BASE was -15% to -29%/yr on those dates, nearly all of it the decade's share-count change
   (-16% to -18%/yr), which reads the 2009-2010 recapitalization as dilution still under way while the count was falling. The
   sensitivity run (before any outcome) gives 22 classes the other way with a flat share history, most of them in 2016. Hypothesis: a
   decade buyback term that spans a recapitalization is a stale input of the same kind as finding 2 of 2008-2009's stale anchor; a rule
   that measures it only after the last large issuance is worth testing on other tickers (BAC, AIG-like cases), never by re-reading this
   batch.
3. **RICH held where the price ran ahead of the last year and the multiple was not low**: all 51 dates of 2014 bar one (11-13x FY13's
   $4.26; median -8.3%) and all 52 of 2017 (11-16x; median +9.2%, none beat SPY). Both stretches end at a later decline (the 2016 trough,
   then 2018-2019), so the result is the price path as much as the call.
4. **The 2015 RICH dates split by date**: the call held on 19 of the 26 dates of the first half (median +15.7%) and on 6 of the 27 of the
   second half (median +37.8%), whose two-year window starts near the 2016 low; the class did not change on any new fact in between
   (BASE stayed -8% to -23%/yr).
5. **This batch's own encodings moved nothing.** The Banamex and Q3 2014 adjustments, the two re-filing vintages and the dividends from
   the 10-Qs change no class; FY2014 kept at GAAP (the mortgage settlement and tax charge in) moved 11 classes in the sensitivity, all in
   the CHEAP window, which the outcome favoured as computed.

## Not concluded

One stock over four years, two thirds of them in one regime (RICH and AVOID with BEAR near nothing), mostly tests "buy lower"
(retro/README.md, "Scoring a single stock"). The bank signal set is not tested by this; the 2014-2017 dates of C, JPM, WFC and BAC
together would be a first such test.

# C 2018-2021: hindsight findings

**HINDSIGHT**, as above: computed from `outcome.json` after the 2018-2021 models, validation outputs, README section and firewall result
were committed and pushed; hypotheses, never inputs. Tables: `python3 retro/generators/c/findings_tables.py 2018,2019,2020,2021`. Every
date has its full 2-year horizon (the 2-year hurdle +32.2%).

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY |
|---|---|---|---|---|---|
| 2018, RICH and AVOID on FY16's $4.74, then FY17's $5.33 and $5.37 (10.9-16.2x) | 49 | -21.5% | -42.5% to +11.8% | 0 | 0 |
| 2018, FAIR and WATCHLIST on FY17's $5.37 (2018-12-14 to 2018-12-28) | 3 | +25.6% | +14.0% to +29.8% | 0 | 0 |
| 2019, FAIR and WATCHLIST on FY17's $5.37, then FY18's $6.65 (9.2-10.3x) | 28 | +16.7% | -1.9% to +33.2% | 1 | 0 |
| 2019, RICH and AVOID on FY17's $5.37, then FY18's $6.65 (10.4-12.0x) | 24 | +2.4% | -20.6% to +24.2% | 0 | 0 |
| 2020, RICH or FAIR on FY18's $6.65, then FY19's $8.04 (2020-01-03 to 2020-02-21) | 8 | -11.2% | -15.7% to -8.3% | 0 | 0 |
| 2020, CHEAP (BUY 42, ACCUMULATE 3) on FY19's $8.04 at 4.7-7.9x (2020-02-28 to 2020-12-31) | 45 | +8.4% | -20.2% to +61.4% | 4 | 2 |
| 2021, FAIR on FY19's $8.04 (2021-01-08) | 1 | -21.4% | | 0 | 0 |
| 2021, RICH and AVOID on FY20's $4.88, then $4.73 (11.9-16.8x) | 51 | -30.0% | -39.5% to -4.4% | 0 | 0 |

The class held on 49 of 52 dates of 2018, 24 of 52 of 2019, 8 of 53 of 2020 and 51 of 52 of 2021 (every RICH date, 6 CHEAP dates and
no FAIR date). Over three years no date of the range cleared the hurdle or beat SPY. Scenario landing over two years: BULL 10, BASE 153,
BEAR 46. The profile drift field shows today's reading as CYCLICAL ("Restructuring money-center bank") against DURABLE then (label only).

## What stands out (hypotheses)

1. **RICH held on all 126 of its dates**, at 10.4-16.8x the last full year against a ten-year median of 10.5-11.8x: 2018 (median -21.5%,
   the late-2018 sell-off and then the 2020 crash inside the two years) and 2021 (median -30.0%, the 2022 decline). The 2021 calls rest on
   the batch's largest judgement call, FY2020 kept at GAAP with its reserve builds in ($4.73): read the other way (the WFC exclusion of its
   own FY2020), 37 of those dates would have been CHEAP and 14 FAIR, and wrong. As finding 1 of 2008-2009 already said, that the call worked
   is not evidence for it: it was decided by a builder who knows what followed. The hypothesis it repeats, a bank's trailing year that
   carries its credit costs as a better anchor than an exclusion, needs other banks and cycles, never a re-reading of this batch.
2. **The COVID-19 CHEAP calls paid in the first year and gave most of it back in the second.** The 45 CHEAP dates (FY19's $8.04, a peak
   year, at 4.7-7.9x) returned a median +46.6% over one year (32 beat SPY) but +8.4% over two (4 cleared the hurdle, 2 beat SPY); the dates
   from the March 2020 trough to May 2020 returned +14% to +61% over two years, those from the summer on a median in the low single digits. Hypothesis: a CHEAP
   call on a peak-year anchor in a credit downturn is a recovery trade with a horizon shorter than the method's two years.
3. **The classes sorted absolute returns, not relative ones.** Over two years RICH returned a median -21.3%, FAIR +14.1% and CHEAP +8.4%,
   while SPY returned a median +22.8% over the same windows: 2 of 209 dates beat it over two years and none over three. Citigroup lagged
   the market through the whole range whatever its class (hypothesis: the stock's own history sets a multiple band, not a relative
   outcome; the 2018-2021 dates of C, JPM, WFC and BAC together would test whether this is the bank group or Citigroup).
4. **This batch's own encodings moved almost nothing.** FY2018 at GAAP, the FY2020 'roughly flat' guide, the revised supplement as a
   vintage, the two 10-K quarter restatements and the dividends from the 10-Qs change no class; FY2017 at GAAP (a loss, excluded) moves 6
   (FAIR to RICH). The signals at their BEAR values move 38 classes (all FAIR to RICH), the input the classes rest on most after the
   anchor year.

## Not concluded

One stock over four years, two regimes (RICH on a last-year anchor the price had run ahead of, CHEAP in the 2020 crash), mostly tests
"buy lower" (retro/README.md, "Scoring a single stock"). The bank signal set is still not tested; that needs the other banks on the same
dates.

# C 2022-2026: hindsight findings

**HINDSIGHT**, as above: computed from `outcome.json` after the 2022-2026 models, validation outputs, README section and firewall result
were committed and pushed; hypotheses, never inputs. Tables: `python3 retro/generators/c/findings_tables.py 2022,2023,2024,2025,2026`.
The price data end on 2026-12-14, so only the 154 dates to 2024-12-13 have their full 2-year horizon (the 2-year hurdle +32.2%); 52 dates
(2024-12-20 to 2025-12-12) have a 1-year horizon only and the 52 from 2025-12-19 none. They are counted on their own lines, never in the
2-year tables.

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| 2022, RICH / AVOID (2022-01-07, FY20's $4.73) | 1 | -11.1% | -11.1% | 0 | 0 | -29.9% | 1 |
| 2022, CHEAP / BUY (2022-01-14 to 2022-12-30, FY21's $10.14) | 51 | +32.6% | -15.2% to +70.8% | 27 | 14 | +3.6% | 32 |
| 2023, CHEAP / BUY or ACCUMULATE (2023-01-06 to 2023-12-29, FY21's $10.14, then FY22's $7.11) | 52 | +100.8% | +36.2% to +175.7% | 52 | 51 | +51.7% | 52 |
| 2024, CHEAP / ACCUMULATE (2024-01-05, FY22's $7.11) | 1 | +135.2% | +135.2% | 1 | 1 | +61.1% | 1 |
| 2024, RICH / AVOID (2024-01-12 to 2024-12-13, FY23's $4.04) | 49 | +111.5% | +58.5% to +149.0% | 49 | 49 | +73.4% | 0 |

By latest print within 2022: the 13 CHEAP dates on the Q4 2021 print (2022-01-14 to 2022-04-08) returned a median -3.1% over two years
(2 beat SPY; the call held on 2), the 38 from the Q1 2022 print to the year's end +32.3% to +60.1% by print (30 of 38 held). Three-year
returns: 2022's 52 dates +19.2% to +184.6% (35 cleared the hurdle, 43 beat SPY), 2023's 49 with a 3-year horizon +124.3% to +253.9% (all
cleared and beat SPY). The 2-year landing: BEAR 45 and BASE 7 in 2022, BASE 28 and BULL 24 in 2023, XBULL 49 and BULL 1 in 2024.

Without a 2-year horizon: the 2 RICH dates of late 2024 returned +69.4% and +72.9% in a year; of 2025's 52 dates (RICH 50, FAIR 2), the 50
with a 1-year horizon returned -1.4% to +112.1% (median +48.8%; the 2 FAIR dates of April 2025 +105.6% median), 49 beat SPY; 2026's 50
dates (all RICH) have no horizon yet.

## What stands out (hypotheses)

- **The CHEAP calls of 2022-2023 held, but the anchor's first months did not.** From the Q4 2021 print the last full year's EPS was FY21's
  $10.14, a year whose provisions were a net release of $3.8 billion (the reserves built in 2020); the stock traded at 5-7x it and kept
  falling into 2022 (the first 13 CHEAP dates: median -3.1% over two years, drawdowns to -44%). The calls made later in 2022 and through
  2023, at 4-7x the same or FY22's $7.11, cleared the hurdle on every 2023 date (2022's 51 CHEAP dates beat SPY on only 14). Hypothesis: for a bank, a last-year anchor that includes a
  reserve release (negative provisions) overstates the earnings the next year can carry; a test would compare banks' CHEAP calls in the
  year after a reserve-release year with those after an ordinary year (JPM, WFC, BAC, C 2022 are candidates).
- **The RICH calls from 2024 were wrong for two years running.** From the Q4 2023 print the anchor was FY23's GAAP $4.04, with the year's
  notable items in (the FDIC special assessment, the restructuring, the Argentine devaluation and a $1.3 billion transfer-risk reserve
  build); against a ten-year median of 9.5-10.2x the stock looked RICH at 8-18x, then doubled (all 49 2-year dates +58% to +149%, every one
  beating SPY; the 2025 RICH dates +48.6% median in one year). The company's $6.44 excluding those items (not used: it also removes a
  provision) moves only 4 classes, so the anchor is not the main cause; the window is: a decade of 7-12x multiples on a bank in
  restructuring sets a median the market left once the exits and the reorganization advanced. Hypothesis: when a company announces and
  executes a multi-year simplification (Citi's 14 exits, the 2023 reorganization), the stock's own ten-year P/E median under-prices the
  re-rating; the five-year window (16 classes, all CHEAP to FAIR in 2022-2023) does not address it either. Not to be folded back: this is
  one stock's one re-rating.
- **No filed guide in five years.** Citi gave its revenue and expense guidance on calls and in unfiled presentations, so BASE rested on
  the latest quarter's revenue growth on every date; whether filed call guidance would have changed a call is not testable from the
  filings (the README's "not read" list includes no transcript, as none was filed in the range).
- **The theme reading moved nothing.** CRYPTO on the watch list from the FY2021 10-K (text only) changed no class; the stock's 2024-2026
  rise is not a crypto or AI story in any filing.

## Not concluded

One stock over five years, two regimes (CHEAP on reserve-release and post-exit anchors while the price fell and then recovered, RICH on a
GAAP year with notable items while the stock re-rated), and the last 104 dates without a 2-year horizon. The bank signal set is still not
tested on its own; that needs the other banks on the same dates.
