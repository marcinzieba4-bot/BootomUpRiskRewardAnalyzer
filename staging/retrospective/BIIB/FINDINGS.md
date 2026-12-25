# BIIB retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 100 BIIB weekly dates from 2008-02-07 to 2009-12-31. They are **labels and hypotheses**: never feed them back into
the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and
pushed (fee40bbc1c), on 2026-12-25. Every date has its 6-month, 1-, 2- and 3-year horizons; the latest ends in December 2012. No split or dividend falls in these
windows. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The five
refused dates (2008-01-04 to 2008-02-01) are not scored. Tables from `retro/generators/biib/findings_tables.py 2008,2009`.

## 2008 (47 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-02-07 to 2008-12-26) | 46 | +1.8% | -24.4% to +63.7% | 11 | 26 | -11.0% | 31 |
| class RICH, legacy tier BUY (2008-07-23 to 2008-07-23) | 1 | -25.1% | -25.1% to -25.1% | 0 | 0 | -28.4% | 1 |
| FY08E $2.31 (2008-02-07 to 2008-04-18) | 11 | -7.7% | -17.5% to +1.8% | 0 | 9 | -18.0% | 9 |
| FY08E $2.38 (2008-04-24 to 2008-12-26) | 36 | +11.9% | -25.1% to +63.7% | 11 | 17 | +3.2% | 23 |
| latest print Q4 2007 (2008-02-07 to 2008-04-18) | 11 | -7.7% | -17.5% to +1.8% | 0 | 9 | -18.0% | 9 |
| latest print Q1 2008 (2008-04-24 to 2008-07-18) | 13 | -18.8% | -24.4% to -13.1% | 0 | 1 | -18.2% | 1 |
| latest print Q2 2008 (2008-07-23 to 2008-10-17) | 13 | +13.4% | -25.1% to +34.6% | 1 | 10 | +3.9% | 12 |
| latest print Q3 2008 (2008-10-22 to 2008-12-26) | 10 | +47.4% | +35.4% to +63.7% | 10 | 6 | +24.6% | 10 |

3y (47 dates with one): 32 of 47 cleared, 47 beat SPY; range +6.0% to +179.0%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +90.5% | +25.6% to +181.8% | 50 | 38 | +49.3% | 50 |
| FY08E $2.38 (2009-01-02 to 2009-01-30) | 5 | +38.3% | +30.4% to +40.8% | 4 | 0 | +17.4% | 4 |
| FY09E $2.65 (2009-02-06 to 2009-12-31) | 48 | +97.1% | +25.6% to +181.8% | 46 | 38 | +53.8% | 46 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +38.3% | +30.4% to +40.8% | 4 | 0 | +17.4% | 4 |
| latest print Q4 2008 (2009-02-06 to 2009-04-09) | 10 | +39.1% | +25.6% to +60.9% | 8 | 0 | +18.0% | 8 |
| latest print Q1 2009 (2009-04-17 to 2009-07-10) | 13 | +96.9% | +65.6% to +141.1% | 13 | 13 | +30.6% | 13 |
| latest print Q2 2009 (2009-07-17 to 2009-10-16) | 14 | +97.1% | +77.5% to +125.7% | 14 | 14 | +56.6% | 14 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | +132.7% | +105.7% to +181.8% | 11 | 11 | +84.1% | 11 |

3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +127.0% to +239.3%

## What the series shows

- **The CHEAP call held on 81 of 99 dates.** 61 cleared the two-year hurdle and 64 beat SPY. But CHEAP on every date would have been right 81 times in 100, so the label itself added nothing here.
- **The year of entry decided the result.** The dates of February to July 2008, at $56 to $71, returned -25% to +2% over two years; those from November 2008 on, at $39.64 to $53.50, returned +26% to +182%. 45 of 2008's 47 dates landed in the BEAR band; in 2009 it was 11 of 53.
- **One date was RICH, and it was right:** 2008-07-23 ($71.38) lost 25.1% in two years, 14.8 points behind SPY, and had the highest price of the series. By the next weekly date, 2008-08-01, the stock was at $50.01: on 2008-07-31 the company had told regulators of two PML cases in patients on TYSABRI. No input could have known that.
- **The first months of 2009 mostly cleared the hurdle (12 of 15 dates to 2009-04-09) but lagged the rebound:** none beat SPY; they trailed it by 2 to 46 points.
- **Three years were good from every date:** all 100 beat SPY; 32 of 2008's 47 dates and all of 2009's cleared the three-year hurdle.
- **Within the CHEAP dates a lower entry price ranked best** (correlation with the two-year return -0.70), then Ratio B (-0.46). The adjusted gap ranked nothing (+0.03), and the proxy composite was the wrong way round (-0.85): it fell in 2009 as growth slowed, just before the best returns.

## Hypotheses to test on other tickers or periods (not rules)

- A CHEAP reading built on one to three years of the stock's own multiples may say little beyond "the price fell".
- Signals set against a decade with a merger in it hardly move; where they do, slowing growth may be a poor guide to the next two years.
- A stock whose growth leans on one new medicine with a known safety risk may need a wider BEAR case than its own P/E range gives.
- Holding to the last numeric guide while the company raises its floor kept the 2008 EPS low ($2.38 against $2.65 reported for the year); it changed one class.

One stock over two years, with overlapping two-year windows: these dates are close to one or two independent observations, not 100.
