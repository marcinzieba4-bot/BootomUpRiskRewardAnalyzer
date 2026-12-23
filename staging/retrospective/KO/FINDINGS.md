# KO retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 KO weekly dates from 2008-01-04 to 2009-12-31, all The Coca-Cola Company (NYSE: KO).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (`bcab8f2da`), on 2026-12-23.
The tables come from `retro/generators/ko/findings_tables.py`. Weekly dates overlap: 105 rows are about one price cycle, not 105 tests.

## Overall

- Every date is CHEAP with tier BUY, so the class never separated one date from another. The 2-year call held on 105 of 105 dates, on a test
  that a CHEAP call passes by beating SPY or by clearing the hurdle.
- The median 2-year total return is +32.7%. 53 of 105 dates cleared the 15%/yr hurdle (12 of 2008's 52, 41 of 2009's 53), and 83 beat SPY.
- Two years later the stock stood nearest the BASE scenario on 84 dates and BEAR on 21, never BULL.
- Over three years 11 of 2008's dates and 40 of 2009's cleared the hurdle.
- Worst drawdown within two years: -42.3% for early 2008 dates, -17.5% at most for 2009 dates.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +3.6% | -6.8% to +56.1% | 12 | 51 | -0.6% | 52 |
| FY07E $2.37 (FY06's) (2008-01-04 to 2008-02-08) | 6 | -2.7% | -6.8% to -1.5% | 0 | 6 | -16.1% | 6 |
| FY08E $2.70 (FY07's) (2008-02-14 to 2008-12-26) | 46 | +8.3% | -6.5% to +56.1% | 12 | 45 | +1.1% | 46 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -2.7% | -6.8% to -1.5% | 0 | 6 | -16.1% | 6 |
| latest print Q4 2007 (2008-02-14 to 2008-04-11) | 9 | -2.9% | -5.0% to +0.5% | 0 | 9 | -13.8% | 9 |
| latest print Q1 2008 (2008-04-17 to 2008-07-11) | 13 | -0.9% | -6.5% to +10.8% | 0 | 13 | -6.0% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | +12.7% | +7.2% to +51.2% | 1 | 13 | +3.6% | 13 |
| latest print Q3 2008 (2008-10-16 to 2008-12-26) | 11 | +47.7% | +38.2% to +56.1% | 11 | 10 | +25.6% | 11 |

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +45.8% | +18.8% to +75.5% | 41 | 32 | +28.3% | 53 |
| FY08E $2.70 (FY07's) (2009-01-02 to 2009-02-06) | 6 | +51.8% | +48.7% to +56.8% | 6 | 2 | +31.5% | 6 |
| FY09E $3.15 (FY08's) (2009-02-13 to 2009-12-31) | 47 | +42.3% | +18.8% to +75.5% | 35 | 30 | +27.6% | 47 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +51.8% | +48.7% to +56.8% | 6 | 2 | +31.5% | 6 |
| latest print Q4 2008 (2009-02-13 to 2009-04-17) | 10 | +58.6% | +52.3% to +75.5% | 10 | 1 | +34.5% | 10 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +46.5% | +39.5% to +67.0% | 13 | 5 | +28.3% | 13 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | +41.5% | +27.1% to +49.1% | 10 | 13 | +27.4% | 13 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | +27.0% | +18.8% to +36.0% | 2 | 11 | +16.8% | 11 |

## Reading it (hypotheses)

- **CHEAP was too early in the first half of 2008.** The 28 dates to 2008-07-11 returned -6.8% to +10.8% over two years, none clearing the hurdle,
  with drawdowns of over 30%. They still beat a falling SPY on every date. "Cheap against its own decade" meant cheap against a window that still
  held 1998-2001's 27-76x earnings.
- **The distance to the EPP floor ranked the dates, where the class did not.** At or below the floor (60 dates) the median 2-year return was
  +47.5% and 53 cleared the hurdle; above it (45 dates) the median was -0.5% and none did. The rank correlation of the gap with the 2-year return is
  -0.93. This is one price cycle seen many times over: an absolute-return pattern to test elsewhere.
- **Against SPY the ranking turns round.** The deepest gaps were in February to April 2009, when KO returned +52% to +76% but beat SPY on only 1 of
  10 dates: the index rebounded harder. The gap's rank correlation with the excess return is +0.45. In this sample KO was the better holding
  relative to the index before the crash, not from the panic low.
- **BULL never landed.** BULL's price uses the window's 75th percentile (28-50x), against the 12-27x the stock traded at on these dates.
  Ratio B's BUY leans on that upside, so it was lenient in this range.
- **The five-year window** would have moved 44 dates to FAIR or RICH. This is not evidence for changing the rule.
