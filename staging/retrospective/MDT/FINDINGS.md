# MDT 2008-2009: hindsight findings (labels, never inputs)

Everything here comes from `outcome.json`, written only after the models, the README section and the firewall result were committed and pushed. These are hypotheses about the method:
no fact sheet, builder, engine or rule may use them. Tables: `python3 retro/generators/mdt/findings_tables.py 2008,2009`. All 105 dates have 6-month, 1-, 2- and 3-year outcomes. Returns
include dividends. The hurdle of 15% a year is +32.2% over two years. "Call held" means that a CHEAP date cleared the hurdle or beat SPY.

**Summary.** Every date was CHEAP and BUY, and 32 of the 105 calls held over two years: 21 by beating SPY and 11 by clearing the hurdle, never both. No date from
2008-05-30 on beat SPY.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -8.5% | -37.5% to +25.7% | 0 | 21 | -21.3% | 21 |
| FY08E $2.41 (2008-01-04 to 2008-05-16) | 20 | -6.4% | -10.6% to +0.2% | 0 | 20 | -22.3% | 20 |
| FY09E $2.6 (2008-05-21 to 2008-12-26) | 32 | -21.4% | -37.5% to +25.7% | 0 | 1 | -20.7% | 1 |
| latest print Q2 FY08 (2008-01-04 to 2008-02-15) | 7 | -6.7% | -10.6% to +0.2% | 0 | 7 | -24.7% | 7 |
| latest print Q3 FY08 (2008-02-20 to 2008-05-16) | 13 | -6.4% | -10.4% to -1.3% | 0 | 13 | -22.1% | 13 |
| latest print Q4 FY08 (2008-05-21 to 2008-08-15) | 13 | -25.8% | -31.2% to -16.9% | 0 | 1 | -21.8% | 1 |
| latest print Q1 FY09 (2008-08-20 to 2008-11-14) | 13 | -29.3% | -37.5% to -1.1% | 0 | 0 | -19.0% | 0 |
| latest print Q2 FY09 (2008-11-19 to 2008-12-26) | 6 | +21.4% | +13.2% to +25.7% | 0 | 0 | +27.4% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -39.6% to +31.3%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +17.0% | -17.8% to +64.3% | 11 | 0 | +8.1% | 11 |
| FY09E $2.6 (2009-01-02 to 2009-05-15) | 20 | +32.4% | +17.0% to +64.3% | 10 | 0 | +18.9% | 10 |
| FY10E $2.92 (2009-05-20 to 2009-11-20) | 27 | -1.8% | -12.6% to +36.5% | 1 | 0 | +1.9% | 1 |
| FY10E $3.195 (2009-11-25 to 2009-12-31) | 6 | -13.3% | -17.8% to -8.9% | 0 | 0 | -14.4% | 0 |
| latest print Q2 FY09 (2009-01-02 to 2009-02-13) | 7 | +18.8% | +17.0% to +26.1% | 0 | 0 | +17.8% | 0 |
| latest print Q3 FY09 (2009-02-18 to 2009-05-15) | 13 | +37.4% | +25.1% to +64.3% | 10 | 0 | +25.6% | 10 |
| latest print Q4 FY09 (2009-05-20 to 2009-08-21) | 14 | +17.5% | -12.6% to +36.5% | 1 | 0 | +8.1% | 1 |
| latest print Q1 FY10 (2009-08-26 to 2009-11-20) | 13 | -6.2% | -9.8% to +4.4% | 0 | 0 | -1.0% | 0 |
| latest print Q2 FY10 (2009-11-25 to 2009-12-31) | 6 | -13.3% | -17.8% to -8.9% | 0 | 0 | -14.4% | 0 |

3y (53 dates with one): 1 of 53 cleared, 0 beat SPY; range -0.4% to +61.1%

## What the labels suggest (hypotheses only)

- **The 2008 calls that held made nothing.** The 21 dates from 2008-01-04 to 2008-05-21 returned -16.9% to +0.2%, and beat SPY by 1.5 to 12.6 points because SPY fell further.
- **CHEAP was early.** On the 40 dates to 2008-10-03 the price was 10-21% under the EPP floor, and none cleared the hurdle; the median was -13.8% over two years. The price fell on
  to 8.3 times earnings in March 2009, from 19-21 times in January 2008.
- **Only the panic weeks cleared the hurdle.** The ten dates from 2009-02-27 to 2009-05-01 returned +32.4% to +64.3%, all above the hurdle and all behind SPY. One more, 2009-05-20, returned +36.5%.
  All 11 were 45% or more under the floor, but so were 39 dates that failed.
- **The model's own confidence pointed the wrong way.** The 39 dates with the widest adjusted gap (1.5 or more, May 2008 to February 2009) held once and returned a median of -16.9%. The 39 with a gap under 1.0 held 18 times
  and returned +6.7%. The wide gaps came from the growth of the Kyphon purchase and a weak dollar in the constant-currency and sales signals and in BASE.
- **The last dates failed although earnings grew.** From 2009-08-26 to the end of 2009, at 12-14 times earnings, the two-year returns were -17.8% to +4.4%. The company raised its EPS range in November 2009 and the
  multiple still fell.
- **Scenario landing:** BEAR on all 105. The ten-year window's multiples of 23-64 times did not come back within two years.
- One stock over two years tests when, not which. "A window full of growth-stock multiples calls a slowing company CHEAP for years" is a hypothesis to test on other tickers, not a rule.
