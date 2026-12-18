# ETR retrospective findings (hindsight)

Patterns seen in `outcome.json` for the ETR weekly dates: 105 from 2008-01-04 to 2009-12-31, all Entergy Corporation (NYSE: ETR). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (c37064e, 3f3f48a, 3c54bcb), on 2026-12-04. The one-line 2026
profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`, from `data/business_profiles.json`) was first seen there,
after every model had been built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons (the last ends 2012-12-28).
Total returns include the quarterly dividends ($5.25-6.56 a share over two years). Yahoo's 2024-12-13 two-for-one split falls after every
horizon and is undone (x2), so every price is as traded. Medians of an even count take the upper middle value (`statistics.median_high`). The
15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the
benchmark (SPY), FAIR should land within ±15pp of the benchmark, and RICH should miss the hurdle and lag the benchmark. A year's table runs to
the last date of the calendar year.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-07-25) | 30 | -22.0% | -36.3% to -17.9% | 0 | 0 | -30.8% | 30 |
| class FAIR, legacy tier WATCHLIST (2008-07-30 to 2008-08-29) | 4 | -17.0% | -24.1% to -16.6% | 0 | 0 | -23.2% | 4 |
| class CHEAP, legacy tier WATCHLIST (2008-08-15 to 2008-09-12) | 2 | -14.3% | -16.2% to -14.3% | 0 | 0 | -21.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-09-05 to 2008-09-26) | 3 | -9.2% | -11.1% to -8.1% | 0 | 0 | -13.7% | 0 |
| class CHEAP, legacy tier BUY (2008-10-03 to 2008-12-26) | 13 | -3.8% | -7.7% to +20.6% | 0 | 0 | -4.8% | 0 |
| FY07E $5.55 (2008-01-04 to 2008-01-25) | 4 | -21.0% | -30.0% to -20.3% | 0 | 0 | -32.1% | 4 |
| FY08E $6.70 (2008-01-30 to 2008-12-26) | 48 | -19.2% | -36.3% to +20.6% | 0 | 0 | -27.0% | 30 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -21.0% | -30.0% to -20.3% | 0 | 0 | -32.1% | 4 |
| latest print Q4 2007 (2008-01-30 to 2008-04-18) | 12 | -20.2% | -24.3% to -17.9% | 0 | 0 | -27.9% | 12 |
| latest print Q1 2008 (2008-04-25 to 2008-07-25) | 14 | -30.4% | -36.3% to -21.2% | 0 | 0 | -33.0% | 14 |
| latest print Q2 2008 (2008-07-30 to 2008-10-24) | 13 | -11.1% | -24.1% to +20.6% | 0 | 0 | -18.7% | 4 |
| latest print Q3 2008 (2008-10-29 to 2008-12-26) | 9 | -5.4% | -7.7% to +1.2% | 0 | 0 | -5.5% | 0 |
| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-04) | 49 | -1.5% | -16.4% to +32.2% | 1 | 0 | -4.2% | 1 |
| class RICH, legacy tier BUY (2009-12-11 to 2009-12-24) | 3 | -5.8% | -6.3% to -4.5% | 0 | 0 | -17.8% | 3 |
| class FAIR, legacy tier BUY (2009-12-31 to 2009-12-31) | 1 | -2.7% | -2.7% to -2.7% | 0 | 0 | -16.5% | 0 |
| FY08E $6.70 (2009-01-02 to 2009-01-30) | 5 | +1.6% | -9.0% to +2.9% | 0 | 0 | -2.0% | 0 |
| FY09E $6.86 (2009-02-04 to 2009-07-17) | 24 | +6.8% | -5.2% to +32.2% | 1 | 0 | +8.3% | 1 |
| FY09E $6.30 (2009-07-24 to 2009-12-31) | 24 | -6.9% | -16.4% to -1.4% | 0 | 0 | -12.3% | 3 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +1.6% | -9.0% to +2.9% | 0 | 0 | -2.0% | 0 |
| latest print Q4 2008 (2009-02-04 to 2009-05-01) | 13 | +12.1% | +6.8% to +32.2% | 1 | 0 | +12.4% | 1 |
| latest print Q1 2009 (2009-05-05 to 2009-07-31) | 13 | -1.5% | -8.9% to +4.5% | 0 | 0 | -2.7% | 0 |
| latest print Q2 2009 (2009-08-05 to 2009-10-16) | 11 | -10.9% | -16.4% to -6.0% | 0 | 0 | -11.6% | 0 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -4.5% | -6.9% to -1.4% | 0 | 0 | -13.3% | 3 |

- **The RICH and AVOID calls held on all 30 dates** (2008-01-04 to 2008-07-25): -17.9% to -36.3% over two years against SPY's -18.7% to
  -6.8%, 4.7-22.2pp behind it, with a 45-52% drawdown inside the two years. They rested on FY07E's and FY08E's guidance midpoints at 15-22x
  against Entergy's own 1998-2008 median of about 13x; the four FAIR dates of July-August 2008 held as well (-16.6% to -24.1%).
- **The CHEAP calls of 2008 all missed** (18 dates from 2008-08-15): -16.2% to +20.6%, none over the hurdle and none ahead of SPY, as the
  market's 2009-2010 rebound outran the stock.
- No 2008 date cleared the hurdle or beat SPY over three years either (range -36.1% to +11.6%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-04) | 49 | -1.5% | -16.4% to +32.2% | 1 | 0 | -4.2% | 1 |
| class RICH, legacy tier BUY (2009-12-11 to 2009-12-24) | 3 | -5.8% | -6.3% to -4.5% | 0 | 0 | -17.8% | 3 |
| class FAIR, legacy tier BUY (2009-12-31 to 2009-12-31) | 1 | -2.7% | -2.7% to -2.7% | 0 | 0 | -16.5% | 0 |
| FY08E $6.70 (2009-01-02 to 2009-01-30) | 5 | +1.6% | -9.0% to +2.9% | 0 | 0 | -2.0% | 0 |
| FY09E $6.86 (2009-02-04 to 2009-07-17) | 24 | +6.8% | -5.2% to +32.2% | 1 | 0 | +8.3% | 1 |
| FY09E $6.30 (2009-07-24 to 2009-12-31) | 24 | -6.9% | -16.4% to -1.4% | 0 | 0 | -12.3% | 3 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +1.6% | -9.0% to +2.9% | 0 | 0 | -2.0% | 0 |
| latest print Q4 2008 (2009-02-04 to 2009-05-01) | 13 | +12.1% | +6.8% to +32.2% | 1 | 0 | +12.4% | 1 |
| latest print Q1 2009 (2009-05-05 to 2009-07-31) | 13 | -1.5% | -8.9% to +4.5% | 0 | 0 | -2.7% | 0 |
| latest print Q2 2009 (2009-08-05 to 2009-10-16) | 11 | -10.9% | -16.4% to -6.0% | 0 | 0 | -11.6% | 0 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -4.5% | -6.9% to -1.4% | 0 | 0 | -13.3% | 3 |

- **The CHEAP and BUY calls of 2009 missed on 48 of 49 dates**: a median of -1.5% (-16.4% to +32.2%) against SPY's +10.4% to +98.7%; none
  beat SPY. The one date over the hurdle is 2009-03-13 (+32.2%, the low of the two years at $60.53), its call held by the hurdle alone.
- **The two FY2009 guides split the year**: the dates on the as-reported $6.56-7.16 range (FY09E $6.86, to 2009-07-17) returned a median of
  +6.8%; those on the revised $6.00-6.60 (FY09E $6.30, from 2009-07-24) -6.9%, as Q2 and Q3 2009 revenue fell 23-26% with fuel recovery and
  power prices.
- The three RICH dates of December 2009 held (-4.5% to -6.3% against SPY's +14.7% to +17.6%); the last date, FAIR, did not (19.7pp behind).

## Across both years

- **Calls held: 37 of 105.** RICH 33 of 33 and FAIR 4 of 5 held; CHEAP 1 of 67. Scenario landing over two years: BEAR 75, BASE 30, BULL 0.
- **Every CHEAP date lagged SPY** (by 2.9-75.0pp over two years): over 2008-2009 the method's cheapness on Entergy's own multiple history was
  not enough to keep pace with a market recovering from its trough. A hypothesis for later ranges, not a rule: a regulated utility with a
  merchant nuclear arm priced against its own decade can read CHEAP while its merchant earnings are about to fall with power prices.
- **The worst date is 2008-07-03** (-36.3% over two years); the best 2009-03-13 (+32.2%).
- **Profile drift:** the build read DURABLE with risk 2; today's profile reads DURABLE with risk 1 ("Regulated Gulf-coast utility").

# ETR 2010-2013: hindsight findings (labels, never inputs)

HINDSIGHT. These are from `outcome.json`, written by `retro_tool.py outcome` after the build, validation outputs, README section and
firewall result were committed and pushed. They are hypotheses about the method, never inputs to any fact sheet, builder or rule. The
2008-2009 findings above were not opened in the session that built and scored 2010-2013. Tables: `python3
retro/generators/etr/findings_tables.py 2010,2011,2012,2013`.

## Totals (209 dates, every one with a 2-year horizon)

| Class | Dates | Call held (2y) | Cleared 15%/yr | Beat SPY | Median 2-yr total return |
|---|---|---|---|---|---|
| CHEAP | 133 | 6 | 2 | 5 | +1.5% |
| FAIR | 19 | 13 | 6 | 2 | +17.5% |
| RICH | 57 | 48 | 9 | 4 | +21.6% |

Scenario landing at 2 years: BEAR 84, BASE 98, BULL 27.

## What the outcomes say

- **2010-2011: CHEAP and BUY on 103 of 104 dates, and the call failed on every one.** The 2-year total return ran -12.2% to +18.2%
  (median -2.3% in 2010, +7.3% in 2011); none cleared the 15%/yr hurdle and none beat SPY (2-yr excess -57% to -8%). Each date sat at
  9-13x the guide midpoints against Entergy's own 13x median; the merchant nuclear price kept falling (every 2011 print -2% to -10%) and
  the FY2012 guide came in about 20% below FY2011's. The cheapness on Entergy's own 1999-2011 multiple was the earnings about to fall.
- **2012: RICH on 42 dates, and 40 of the RICH calls held** (the stock did not clear the hurdle; median 2-yr return about +20%, no RICH
  date beat SPY). The class turned on revenue and the merchant price falling, not on the multiple (11-12.5x, below the median). The few
  FAIR and CHEAP dates of late 2012 bought near the low and returned +31% to +55%.
- **2013: mixed classes, modest returns.** The January dates (RICH) returned +45% to +50% over two years; the FY13E $5.00 dates +8% to
  +40% (median +17%), the CHEAP dates from the Q1 2013 print +8% to +24%. Five of 53 cleared the hurdle; 13 beat SPY over three years.
- **The drawdowns within two years** were -16% to -33% on every date: no class protected against them.
- **Profile drift:** today's profile (DURABLE, risk 1) against the dates' DURABLE, risk 2: the kind held.

## Hypotheses (not rules)

- For a utility with a merchant arm, the cheapness against its own history in 2010-2011 tracked falling wholesale power prices that the
  guide midpoints did not yet show; the revenue-led signals turned only in 2012, after most of the decline.
- The guide midpoint anchor matters most here (no EPS guide moves 75 classes): the 2012 RICH calls, which held, rest on the cut operational
  range ($5.25) rather than the last full year's $7.62.
- None of this changes a rule: a change would need a new method version and a full re-run (CLAUDE.md, "Outcomes").

# ETR 2014-2017: hindsight findings (labels, never inputs)

Computed after the build, validation outputs, README section ("ETR 2014-2017") and firewall result were committed and pushed, with
`retro_tool.py outcome` run serially on the 208 dates (every one has a 2-year horizon). Built and scored in a session that did not open
the 2008-2013 outcomes or findings above. Nothing here may feed a fact sheet, a builder or a rule; changing a rule means a new method
version and a full re-run.

## Totals (208 dates)

| Class | Dates | Median 2-yr total return | Beat SPY | Cleared 15%/yr hurdle | Call held | Median m12-24 avg price |
|---|---|---|---|---|---|---|
| CHEAP | 43 | +14.7% | 24 | 4 | 24 | -3.0% |
| FAIR | 41 | +32.4% | 30 | 21 | 25 | +14.0% |
| RICH | 124 | +18.7% | 48 | 39 | 75 | +7.0% |

The call held on 124 of 208 dates; ETR beat SPY over two years on 102. Scenario landing at two years: BULL 87, BASE 71, XBULL 37, BEAR 13.

## What the outcomes say

- **2014 (CHEAP 39 of 51):** the CHEAP calls of the FY2014 guides earned +12-14% medians over two years but cleared no hurdle and beat SPY
  about half the time; the dates after the Q3 2014 print (RICH, AVOID) returned -7% to -12%: those RICH calls held.
- **2015 (RICH 45 of 53):** the early-2015 RICH calls on FY14E $6.15 and FY15E $5.50 held on 27 of 39 FY15E dates (+16.3% median, few
  hurdles cleared), while the late-2015 dates on the revised $5.80 returned +27% to +44% (7 of 9 cleared the hurdle): the stock bottomed
  around the Pilgrim and FitzPatrick impairments.
- **2016:** RICH and AVOID on every date of FY16E $5.35 held (24 of 24: +6.7% to +19.2%, none beat SPY); the CHEAP and FAIR dates on the
  tax-inclusive FY16E $7.00 did better (+22.9% median; the four CHEAP dates +33% to +38%).
- **2017:** every date returned +25% to +63% and beat SPY; the 35 RICH and AVOID calls failed on every date (0 held), most on FY17E $5.05
  at 14.4-15.9x and on the tax-inclusive $7.10: the stock re-rated as Entergy exited the merchant business and became a pure utility,
  which the frozen window (its median falling toward 11.5x on the merchant years' earnings) did not price.

## Hypotheses (not rules)

- A utility's own ten-year P/E window can mislead when the business mix changes: the 2017 RICH calls rest on a median set while a merchant
  nuclear business made up a large share of earnings.
- The tax items kept in the guides (2016, 2017) moved the multiple from the top of the window to its middle; the FAIR calls on those guides
  did better than the RICH calls on the guides without them, but that is two years of one stock.
- The CHEAP calls of 2014 held only half the time, with the merchant price swings (+54% in Q1 2014, then -26% a year later) the likely
  reason the BULL case did not arrive.

# ETR 2018-2021: hindsight findings (labels, never inputs)

Computed after the build, validation outputs, README section ("ETR 2018-2021") and firewall result were committed and pushed, with
`retro_tool.py outcome` run serially on the 209 dates (every one has a 2-year horizon; the price caches checked to parse afterwards). Built
in a session that did not open the 2008-2017 outcomes or findings above until this step. Tables from
`retro/generators/etr/findings_tables.py 2018,2019,2020,2021`. Nothing here may feed a fact sheet, a builder or a rule; changing a rule
means a new method version and a full re-run.

## Totals (209 dates)

| Class | Dates | Median 2-yr total return | Beat SPY | Cleared 15%/yr hurdle | Call held | Median m12-24 avg price |
|---|---|---|---|---|---|---|
| RICH | 209 | +15.4% | 90 | 33 | 111 | +7.0% |

Legacy tiers: AVOID 202, WATCHLIST 7. Scenario landing at two years: XBULL 117, BULL 55, BASE 37, BEAR 0.

| Year | Dates | Median 2-yr total return | Range | Beat SPY | Cleared hurdle | Call held |
|---|---|---|---|---|---|---|
| 2018 | 52 | +33.5% (AVOID +31.3%, WATCHLIST +82.6%) | +10.5% to +86.6% | 46 | 27 | 4 |
| 2019 | 52 | +7.3% | -9.0% to +24.3% | 0 | 0 | 52 |
| 2020 | 53 | +20.1% | -16.4% to +53.2% | 13 | 6 | 35 |
| 2021 | 52 | +3.7% | -9.3% to +31.1% | 31 | 0 | 20 |

## What the outcomes say

- **2018 (RICH on all 52, held on 4):** the calls on FY17E $7.10 (January to mid-February, +58% to +87% over two years) and on FY18E $6.55
  (+31.3% median, every one of 36 beating SPY) failed: the stock kept re-rating through 2018-2019 as Entergy moved toward a pure utility,
  the pattern the 2014-2017 findings saw in 2017. Only the last nine dates, on the revised $7.00, held on four.
- **2019 (RICH on all 52, held on all 52):** on FY18's $7.31 the stock at 12-17x returned +7.3% median over two years, none beat SPY or
  cleared the hurdle; the two years include the 2020 crash (a -42% drawdown on every date) and a flat 2021.
- **2020 (held on 35 of 53):** the January-February dates (on FY18's $7.31, then FY19's GAAP $6.30) returned -16% to 0% and held; the
  dates bought in or after the March 2020 crash returned +14% to +53% and the call failed on many of them, though only 13 beat SPY.
- **2021 (held on 20 of 52):** on FY20's GAAP $6.90 the returns faded through the year (+21% for January-February, about +3% median after the
  Q1 2021 print); the dates beat SPY 31 times, as SPY fell in 2022.
- **The deciding call did not decide anything here.** The EWC adjustment read as recurring (2019-2020 at GAAP, the adjusted guides display
  only) moved no class in the sensitivity runs, so these outcomes do not grade that reading.

## Hypotheses (not rules)

- The ten-year window's median (11.2-11.9x), set while merchant nuclear earnings were a large share of Entergy's, kept the stock RICH on every
  date; in 2018 the market priced the move to a regulated utility at a higher multiple (the 2017 hypothesis again), from 2019 the RICH calls
  held as returns slowed. Two regimes of one stock, not evidence for a rule.
- RICH calls held when the two years held a market drawdown (2019 dates) and failed when they started from one (spring 2020): the class
  says little about timing against the market.
- The XBULL landing on 117 dates says the scenario range was set too low for a utility whose multiple was changing; it rests on the frozen
  1997-2006 thresholds and window, carried-over calls the README lists.

# ETR 2022-2026: hindsight findings (labels, never inputs)

Computed after the build, validation outputs, README section ("ETR 2022-2026") and firewall result were committed and pushed, with
`retro_tool.py outcome` run serially on the 256 dates (one process, the index rebuilt once at the end; the price caches checked to parse).
Built in a session that did not open the 2008-2021 outcomes or findings above until this step. Tables from
`retro/generators/etr/findings_tables.py 2022,2023,2024,2025,2026`. 152 dates (2022-01-07 to 2024-11-29) have a 2-year horizon, 52
(2024-12-06 to 2025-11-28) a 1-year one only and 52 none yet. Nothing here may feed a fact sheet, a builder or a rule; changing a rule
means a new method version and a full re-run.

## Totals (152 dates with a 2-year horizon)

| Class | Dates | Median 2-yr total return | Beat SPY | Cleared 15%/yr hurdle | Call held | Median m12-24 avg price |
|---|---|---|---|---|---|---|
| RICH | 140 | +69.2% | 87 | 102 | 38 | +47.4% |
| FAIR | 12 | +65.1% | 12 | 12 | 4 | +23.6% |

Legacy tiers: AVOID 140, WATCHLIST 9, ACCUMULATE 3. Scenario landing at two years: XBULL 101, BULL 44, BASE 7, BEAR 0.

| Year | Dates | Median 2-yr total return | Range | Beat SPY | Cleared hurdle | Call held |
|---|---|---|---|---|---|---|
| 2022 | 52 | +4.9% | -10.2% to +42.9% | 0 | 14 | 38 |
| 2023 | 52 | +77.1% (RICH +92.1%, FAIR +61.9% to +70.8%) | +48.1% to +123.3% | 51 | 52 | 4 |
| 2024 | 48 | +103.0% | +44.7% to +135.7% | 48 | 48 | 0 |
| 2025 (1 year only) | 52 | +25.6% at one year | +8.5% to +48.5% | 47 | | |

## What the outcomes say

- **2022 (RICH on all 52, held on 38):** on FY21's GAAP $5.54 at 15-22x, two-year returns were +4.9% median and none beat SPY (the rate rise
  of 2022-2023 hit utilities); the call failed only on the dates after the Q2 and Q3 2022 prints, whose two years ran into the 2024 re-rating.
- **2023 (RICH 40, FAIR 12; held on 4):** every date cleared the hurdle and 51 beat SPY: the RICH dates returned +92% median, the 12 FAIR
  dates of January-April 2023 +62% to +71%. The FAIR call held on 4 (within 15pp of SPY); the RICH call failed on all 40.
- **2024 (RICH on all 48, held on none):** +103% median over two years, every date beating SPY by 20-100pp, as the market priced Entergy's
  data-center load growth (the FY2024-FY2025 10-Ks' new load, read here as out of scope for GENAI) at 20-27x guided EPS.
- **2025 (one year only):** the RICH calls at 20-25x returned +25.6% median at one year, 47 of 52 beating SPY so far.
- **The deciding call did not decide these results in the class.** GAAP from 2023 (the other reading) would have made 36 dates of 2023-2024
  CHEAP, on the IRS audit benefits' $11.10, and those dates returned strongly; that is an outcome on one stock's re-rating, not a grade of
  the adjusted-EPS reading, which rests on the ACN rule.

## Hypotheses (not rules)

- The ten-year window, still holding the merchant nuclear years' 10-13x multiples, called a pure regulated utility with accelerating load
  growth RICH on 244 of 256 dates; the market re-rated it to 20-27x. The same pattern as 2017-2018: two regimes of one stock in one
  window. A five-year window would have moved 71 classes (59 RICH to FAIR), all before mid-2024.
- RICH calls held in 2022, when the two years held the rate-driven utility drawdown, and failed from 2023, when they started near its
  trough: again the class says little about timing against rates and the market.
- The XBULL landing on 101 of 152 dates repeats the 2018-2021 finding: the scenario range, set by the frozen 1997-2006 thresholds, sits too
  low for a utility whose multiple and growth were changing.
- The GENAI reading (AI as demand for Entergy's power, out of scope) is consistent with the scope as written, but the outcomes say the
  data-center demand was the largest driver of the stock: a registry theme on AI as a source of utility load is a question for the owner,
  not a rule here.
