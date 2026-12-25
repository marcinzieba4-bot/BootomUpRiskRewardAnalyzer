# CVS retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 CVS weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed them back into the method or the
fact sheet, and never into another ticker's. The batch was scored on 2026-12-25, after its build, validation outputs, README section and firewall result were committed and
pushed (6813f2388e). The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY. The year tables come from
`python3 retro/generators/cvs/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 48 | -8.8% | -23.3% to +32.3% | 1 | 17 | -14.1% | 18 |
| class FAIR, legacy tier ACCUMULATE (2008-08-08 to 2008-08-15) | 2 | -21.1% | -24.0% to -21.1% | 0 | 0 | -12.3% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2008-08-22 to 2008-09-12) | 2 | -21.2% | -23.9% to -21.2% | 0 | 0 | -10.6% | 0 |
| FY07E $1.92 (guide figure) (2008-01-04 to 2008-01-25) | 4 | -6.2% | -10.0% to -5.4% | 0 | 4 | -14.2% | 4 |
| FY08E $1.92 (FY07's) (2008-02-01 to 2008-12-26) | 48 | -12.4% | -24.0% to +32.3% | 1 | 13 | -11.9% | 16 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-25) | 4 | -6.2% | -10.0% to -5.4% | 0 | 4 | -14.2% | 4 |
| latest print Q4 FY07 (2008-02-01 to 2008-04-25) | 13 | -8.8% | -16.0% to -5.8% | 0 | 8 | -17.9% | 8 |
| latest print Q1 FY08 (2008-05-02 to 2008-07-25) | 13 | -18.1% | -23.3% to -7.2% | 0 | 5 | -17.4% | 5 |
| latest print Q2 FY08 (2008-08-01 to 2008-10-24) | 13 | -15.6% | -24.0% to +18.5% | 0 | 0 | -7.2% | 2 |
| latest print Q3 FY08 (2008-10-31 to 2008-12-26) | 9 | +18.6% | +0.4% to +32.3% | 1 | 0 | +13.9% | 1 |

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +22.4% | -7.1% to +39.0% | 6 | 9 | +8.2% | 14 |
| FY08E $1.92 (FY07's) (2009-01-02 to 2009-02-13) | 7 | +30.2% | +14.9% to +39.0% | 2 | 0 | +19.1% | 2 |
| FY09E $2.27 (FY08's) (2009-02-20 to 2009-07-31) | 24 | +24.6% | +11.0% to +37.8% | 3 | 0 | +8.0% | 3 |
| FY09E $2.44 (guide figure) (2009-08-05 to 2009-12-31) | 22 | +2.9% | -7.1% to +32.5% | 1 | 9 | -1.8% | 9 |
| latest print Q3 FY08 (2009-01-02 to 2009-02-13) | 7 | +30.2% | +14.9% to +39.0% | 2 | 0 | +19.1% | 2 |
| latest print Q4 FY08 (2009-02-20 to 2009-05-01) | 11 | +24.3% | +14.6% to +37.8% | 1 | 0 | +15.1% | 1 |
| latest print Q1 FY09 (2009-05-06 to 2009-07-31) | 13 | +24.6% | +11.0% to +32.7% | 2 | 0 | +5.3% | 2 |
| latest print Q2 FY09 (2009-08-05 to 2009-10-30) | 13 | -2.0% | -7.1% to +6.8% | 0 | 0 | -5.0% | 0 |
| latest print Q3 FY09 (2009-11-06 to 2009-12-31) | 9 | +27.2% | +20.8% to +32.5% | 1 | 9 | +13.6% | 9 |

Three years: 1 of 2008's 52 dates cleared the hurdle and 7 beat SPY (-16.1% to +57.7%); of 2009's 53, 25 cleared it and 16 beat SPY (+27.2% to +88.2%).

## What the labels suggest (hypotheses only)

- **The class did poorly.** 103 of 105 dates read CHEAP, and the call held on 34 of 105. The median two-year return was +2.9%; 7 dates cleared the hurdle and 26 beat SPY.
- **The CHEAP calls built on merger growth lost money.** On the 30 dates to 2008-07-25, BASE carried Caremark's one-time revenue at +56-82% a year. Every one of them lost over
  two years (median -14.6%), and none cleared the hurdle. 17 beat SPY, which fell more. Point in time, 27 to 29 of these dates change class once that growth is taken out
  (retro/README.md, "CVS"). Whether growth from a merger should drive BASE is a question for other tickers and a new method version, not a change to this archive.
- **The price paid ranked the dates, and the class did not show it.** By price over the EPS in force (groups cut after seeing the outcomes):

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 12x | 4 | +30.8% | 1 | 0 |
  | 12-14x | 28 | +25.2% | 6 | 9 |
  | 14-16x | 32 | +8.3% | 0 | 0 |
  | 16-18.5x | 3 | +1.5% | 0 | 0 |
  | 18.5x and above | 38 | -15.7% | 0 | 17 |

  Rank correlation with the two-year return: P/E -0.89, adjusted gap -0.14, proxy composite -0.56. Neighbouring weeks overlap, so this is one episode, not 105 tests.
- **The EPP floor separated the returns.** At or below it (53 dates) the median was +22.8% and 7 dates cleared the hurdle. Above it (52 dates) the median was -10.9% and none did.
- **The signals pointed the wrong way.** The composite was highest (2.50) on the merger quarters and lowest (1.95) from November 2009, before some of the better returns.
- **Robustness flagged the weakest stretch.** The nine dates with a variant in another class (August and September 2008) had a median return of -21.1%, and none beat SPY.
- **2009 was a rebound the stock missed.** All 44 dates of 2009 before the Q3 FY09 print trailed SPY. The nine after the fall of
  November 5, 2009 ($35.30 on October 30, $29.79 on November 6) beat it, with a median of +27.2%.
- **Landing.** The two-year price fell nearest the BEAR scenario on 58 dates and BASE on 47, never BULL. The decade's median multiple (18-20x) did not come back within two years.
