# FISV 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "FISV"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/FISV.json`, `retro/build_fisv.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/fisv/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should not).

## What happened, in one paragraph

The stock (as traded) went from $53.42 (2008-01-04) to $30.70 (2009-03-06) and $48.48 by the end of 2009. Every one of the 105 dates was
CHEAP and BUY, and the call held on 91. The 52 dates of 2008 all beat SPY over two years (+4.9 to +44.9 points of excess return), but only
the 12 from 2008-10-10 to 2008-12-26, bought near the low, cleared the 15%/yr hurdle; the January to September 2008 dates returned -12.1%
to +6.5% over two years. In 2009, 27 of 53 dates cleared the hurdle (all 17 from January to April 2009 and 10 of 13 after the Q1 2009
print), while the 13 dates after the Q2 2009 print (2009-07-31 to 2009-10-23), bought after the rebound to $46-48, returned +2.5% to
+27.3% and beat SPY on only 2. Over three years 51 of 105 dates cleared the hurdle and 95 beat SPY. Scenario landings: BASE 70, BEAR 35
(the 35 dates from 2008-01-04 to 2008-08-29: every date to the end of August 2008 landed at BEAR).

## Observations (hypotheses)

1. **CHEAP on a GAAP anchor was right relative to the market, not in absolute terms, until the price fell.** At 18-22x FY07's GAAP $2.42
   (the 23rd-35th percentile of a 22-26x decade) the 2008 calls beat SPY on every date, but the stock fell with the market first: the
   absolute hurdle was cleared only where the price had already dropped to 11-15x (the 0-5th percentile). A rule that required the
   multiple's percentile, not only the composite, before calling an absolute BUY would have kept the hurdle-clearing dates and dropped
   most of the losing ones; untested on other tickers.
2. **The class did not see the 2009 rebound.** From the Q2 2009 print the price was back at 22x FY08's $2.12-2.20, near the window's
   median (the 36th-48th percentile), yet the composite kept CHEAP on every date: the class rested on the EPP floor and the
   conservative case, not on the multiple. The 13 dates after the Q2 2009 print were the year's weakest (2 beat SPY, none cleared the hurdle).
3. **The adjusted earnings were the market's anchor.** Fiserv guided and the market quoted adjusted EPS ($3.29 for 2008, $3.66 for
   2009, about 40-55% above GAAP); against them the 2009 low was 8-9x. The GAAP reading (forced by the recurring amortization rule) made
   the stock look less cheap than the market thought it was, which in this case erred on the side of caution; reading the adjusted
   ranges as guides moved no class here, so the call did not depend on it.
4. **The revenue signals were noise from the dispositions.** Revenue growth sat at BEAR from the Q4 2008 print and processing and services
   growth at BEAR through 2009 because the Insurance deconsolidation and the CheckFree anniversary ran through the reported figures, while
   the operating margin change sat at XBULL; the company's internal growth (+1% to -4%) told the truer story of a slow but recurring base.
   The signals at BEAR moved 58 classes to RICH or FAIR, mostly dates that went on to beat SPY.
5. Profile drift: the 2026 profile files Fiserv TURNAROUND (risk 3, the merchant business) against DURABLE (risk 2) here, on the 10-Ks'
   own 2006-2008 words; no theme involved (OFFSHORE stayed a watch-list label).

## Tables

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -0.3% | -12.1% to +87.4% | 12 | 52 | -4.1% | 52 |
| FY07E $2.78 (EPS guide) (2008-01-04 to 2008-02-01) | 5 | -6.0% | -12.1% to -2.9% | 0 | 5 | -15.8% | 5 |
| FY08E $2.42 (last full year, FY07) (2008-02-08 to 2008-12-26) | 47 | +1.5% | -10.9% to +87.4% | 12 | 47 | -3.4% | 47 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -6.0% | -12.1% to -2.9% | 0 | 5 | -15.8% | 5 |
| latest print Q4 2007 (2008-02-08 to 2008-04-25) | 12 | -0.5% | -10.9% to +6.5% | 0 | 12 | -9.7% | 12 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -5.3% | -9.2% to +2.5% | 0 | 13 | -3.2% | 13 |
| latest print Q2 2008 (2008-07-31 to 2008-10-24) | 13 | +4.8% | -5.1% to +86.1% | 3 | 13 | -3.2% | 13 |
| latest print Q3 2008 (2008-10-30 to 2008-12-26) | 9 | +68.4% | +65.2% to +87.4% | 9 | 9 | +51.0% | 9 |
3y (52 dates with one): 12 of 52 cleared, 50 beat SPY; range -4.6% to +97.0%
1y range -39.0 62.5 excess 2y 4.9 44.9
drawdown -46.7 -23.3

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +33.5% | +2.5% to +100.2% | 27 | 31 | +26.2% | 39 |
| FY08E $2.42 (last full year, FY07) (2009-01-02 to 2009-01-30) | 5 | +84.8% | +53.3% to +96.6% | 5 | 5 | +54.2% | 5 |
| FY09E $2.12 (last full year, FY08) (2009-02-05 to 2009-10-23) | 38 | +41.4% | +2.5% to +100.2% | 22 | 16 | +27.9% | 24 |
| FY09E $2.2 (last full year, FY08) (2009-10-29 to 2009-12-31) | 10 | +21.6% | +16.9% to +30.3% | 0 | 10 | +25.7% | 10 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +84.8% | +53.3% to +96.6% | 5 | 5 | +54.2% | 5 |
| latest print Q4 2008 (2009-02-05 to 2009-04-24) | 12 | +76.0% | +69.9% to +100.2% | 12 | 12 | +51.6% | 12 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +41.4% | +26.1% to +55.0% | 10 | 2 | +27.9% | 10 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +10.2% | +2.5% to +27.3% | 0 | 2 | +22.2% | 2 |
| latest print Q3 2009 (2009-10-29 to 2009-12-31) | 10 | +21.6% | +16.9% to +30.3% | 0 | 10 | +25.7% | 10 |
3y (53 dates with one): 39 of 53 cleared, 45 beat SPY; range +40.4% to +115.3%
1y range -4.8 62.0 excess 2y -16.6 36.8
drawdown -24.1 -17.2
landing {'BEAR': 35, 'BASE': 70}
no 2-year horizon yet: 0 [] []
