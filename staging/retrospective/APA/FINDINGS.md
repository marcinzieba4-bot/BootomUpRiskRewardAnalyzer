# APA retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 APA weekly dates from 2008-01-04 to 2009-12-31 (Apache Corporation, NYSE: APA). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README
section and firewall result were committed and pushed (`155199d26d`), on 2026-12-25. The tables come from `retro/generators/apa/findings_tables.py`. Weekly
dates overlap: 105 rows are about one price cycle, not 105 tests.

## Overall

- The 2-year call held on 58 of 105 dates: CHEAP on 26 of 37, RICH on 22 of 50, FAIR on 10 of 18.
- Two years later the stock stood nearest the BEAR scenario on 55 dates, BULL on 28 and BASE on 22.
- 42 dates cleared the 15%/yr hurdle over two years, all between 2008-10-10 and 2009-07-31; 51 beat SPY.
- Over three years 1 of 2008's dates and 6 of 2009's cleared it.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2008-01-04 to 2008-05-16) | 5 | -0.2% | -33.5% to +5.3% | 0 | 3 | -23.7% | 2 |
| class RICH, legacy tier BUY (2008-01-18 to 2008-01-25) | 2 | +13.7% | +13.5% to +13.7% | 0 | 2 | -9.7% | 0 |
| class CHEAP, legacy tier BUY (2008-02-08 to 2008-12-26) | 29 | -4.1% | -24.5% to +85.8% | 11 | 19 | -8.9% | 19 |
| class CHEAP, legacy tier ACCUMULATE (2008-03-14 to 2008-03-14) | 1 | -8.0% | -8.0% to -8.0% | 0 | 0 | -24.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2008-03-28 to 2008-07-03) | 11 | -31.5% | -36.9% to -16.4% | 0 | 0 | -29.4% | 5 |
| class RICH, legacy tier WATCHLIST (2008-04-18 to 2008-04-25) | 2 | -19.4% | -25.3% to -19.4% | 0 | 0 | -32.6% | 2 |
| class FAIR, legacy tier BUY (2008-07-11 to 2008-09-19) | 2 | -21.0% | -28.5% to -21.0% | 0 | 0 | -19.4% | 0 |
| FY07E $7.64 (FY06's) (2008-01-04 to 2008-02-01) | 5 | +5.3% | -0.2% to +13.7% | 0 | 5 | -14.6% | 0 |
| FY08E $8.39 (FY07's) (2008-02-08 to 2008-12-26) | 47 | -14.2% | -36.9% to +85.8% | 11 | 19 | -16.0% | 28 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | +5.3% | -0.2% to +13.7% | 0 | 5 | -14.6% | 0 |
| latest print Q4 2007 (2008-02-08 to 2008-04-25) | 12 | -8.0% | -25.3% to -2.1% | 0 | 6 | -24.6% | 11 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -31.5% | -36.9% to -14.2% | 0 | 0 | -29.4% | 4 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | -13.4% | -21.0% to +53.8% | 3 | 5 | -11.1% | 5 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +57.8% | +24.2% to +85.8% | 8 | 8 | +33.8% | 8 |

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-02-13) | 7 | +54.7% | +49.9% to +70.3% | 7 | 4 | +33.4% | 7 |
| class RICH, legacy tier BUY (2009-02-20 to 2009-10-02) | 27 | +65.2% | -9.5% to +131.6% | 23 | 21 | +49.4% | 4 |
| class FAIR, legacy tier BUY (2009-07-31 to 2009-09-04) | 5 | +20.1% | +16.3% to +48.8% | 1 | 2 | +31.9% | 5 |
| class RICH, legacy tier ACCUMULATE (2009-09-18 to 2009-12-31) | 13 | +2.6% | -13.8% to +12.8% | 0 | 0 | +15.9% | 13 |
| class RICH, legacy tier WATCHLIST (2009-12-24 to 2009-12-24) | 1 | -11.9% | -11.9% to -11.9% | 0 | 0 | +6.4% | 1 |
| FY08E $8.39 (FY07's) (2009-01-02 to 2009-02-13) | 7 | +54.7% | +49.9% to +70.3% | 7 | 4 | +33.4% | 7 |
| FY09E $8.39 (FY07's) (2009-02-20 to 2009-12-31) | 46 | +46.7% | -13.8% to +131.6% | 24 | 23 | +31.9% | 23 |
| latest print Q3 2008 (2009-01-02 to 2009-02-13) | 7 | +54.7% | +49.9% to +70.3% | 7 | 4 | +33.4% | 7 |
| latest print Q4 2008 (2009-02-20 to 2009-04-24) | 10 | +92.7% | +78.9% to +131.6% | 10 | 10 | +60.1% | 0 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +62.3% | +41.3% to +85.6% | 13 | 11 | +40.3% | 0 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +5.5% | -13.8% to +48.8% | 1 | 2 | +27.8% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +3.4% | -11.9% to +12.8% | 0 | 0 | +17.8% | 10 |

## Reading it (hypotheses)

- **CHEAP from October 2008 was the useful call.** The 19 CHEAP dates from 2008-10-10 to 2009-02-13, at 7.5x to 9.8x FY07 earnings, returned +24% to +86% over two
  years and 18 of them cleared the hurdle.
- **CHEAP before that was not.** The other 18 CHEAP dates, February to early October 2008, returned -25% to +10% and none cleared the hurdle; those that
  "held" did so by losing less than SPY. BASE growth of about +50%/yr came from one quarter's revenue at rising oil prices.
- **RICH at the 2009 low was the costliest call.** On all 23 dates of the Q4 2008 and Q1 2009 prints (2009-02-20 to 07-24) the class read RICH, at 6.4x to 10.1x,
  because falling revenue set BASE growth at -39% to -52%/yr. They returned +41% to +132%, and none held. The tier, which follows Ratio B, said BUY on all 23.
- **RICH held again from August 2009:** all 18 RICH dates from 2009-08-21 to the end of the year, at 10.6x to 12.5x.
- **The FY2008 exclusion.** On the company's $11.22, 39 of 2009's RICH dates would have read CHEAP or FAIR: right for the first half, wrong from
  September. This is not evidence for changing the rule.
- **The question for other tickers:** whether one quarter's revenue growth, for a producer whose revenue is mostly price, turns the class at the
  wrong end of a cycle. To be tested elsewhere, never tuned here.
