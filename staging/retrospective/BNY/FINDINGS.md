# BNY retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 BNY weekly dates from 2008-01-04 to 2009-12-31 (The Bank of New York Mellon Corporation, NYSE: BK). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (e69682036, 3bdb90723, b95182b7d), on 2026-12-25. Every date has its
6-month, 1-, 2- and 3-year horizons, dividends included. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the
hurdle or beat the benchmark (SPY). The tables come from `retro/generators/bny/findings_tables.py 2008,2009`.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | -26.5% | -39.0% to +17.9% | 0 | 0 | -25.9% | 0 |
| FY07E $2.14 (2008-01-04 to 2008-01-11) | 2 | -34.4% | -38.2% to -34.4% | 0 | 0 | -41.1% | 0 |
| FY08E $2.62 (2008-01-18 to 2008-02-22) | 6 | -34.6% | -39.0% to -29.4% | 0 | 0 | -39.8% | 0 |
| FY08E $2.64 (2008-02-29 to 2008-12-31) | 45 | -25.5% | -36.3% to +17.9% | 0 | 0 | -23.0% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -34.4% | -38.2% to -34.4% | 0 | 0 | -41.1% | 0 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | -30.8% | -39.0% to -19.9% | 0 | 0 | -37.1% | 0 |
| latest print Q1 2008 (2008-04-18 to 2008-07-18) | 14 | -30.0% | -36.3% to -22.4% | 0 | 0 | -31.1% | 0 |
| latest print Q2 2008 (2008-07-22 to 2008-10-17) | 13 | -25.8% | -33.6% to +4.0% | 0 | 0 | -21.9% | 0 |
| latest print Q3 2008 (2008-10-21 to 2008-12-31) | 11 | -3.5% | -21.4% to +17.9% | 0 | 0 | -8.4% | 0 |

3-year: none of 53 cleared the hurdle, none beat SPY; -46.3% to -18.4%. 1-year total returns: -55.9% to +10.7%. 2-year return less SPY: -50.2 to -9.4 points.
Deepest fall inside the two years: -63.1% to -36.8%.

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-01-16) | 2 | +44.8% | +23.6% to +44.8% | 1 | 0 | +21.3% | 1 |
| class RICH, legacy tier BUY (2009-01-23 to 2009-02-20) | 5 | +30.1% | +11.7% to +42.0% | 2 | 0 | +11.2% | 3 |
| class FAIR, legacy tier BUY (2009-02-27 to 2009-02-27) | 1 | +41.4% | +41.4% to +41.4% | 1 | 0 | +27.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-03-06 to 2009-03-06) | 1 | +68.7% | +68.7% to +68.7% | 1 | 0 | +54.6% | 0 |
| class RICH, legacy tier AVOID (2009-03-13 to 2009-12-31) | 43 | -13.5% | -35.0% to +25.4% | 0 | 0 | -3.0% | 43 |
| FY08E $2.64 (2009-01-09 to 2009-01-16) | 2 | +44.8% | +23.6% to +44.8% | 1 | 0 | +21.3% | 1 |
| FY09E $2.38 (2009-01-23 to 2009-02-27) | 6 | +36.4% | +11.7% to +42.0% | 3 | 0 | +16.8% | 3 |
| FY09E $1.47 (2009-03-06 to 2009-12-31) | 44 | -12.8% | -35.0% to +68.7% | 1 | 0 | -3.0% | 43 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +44.8% | +23.6% to +44.8% | 1 | 0 | +21.3% | 1 |
| latest print Q4 2008 (2009-01-23 to 2009-04-17) | 13 | +24.4% | +0.7% to +68.7% | 4 | 0 | +11.2% | 9 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | -2.6% | -13.5% to +14.7% | 0 | 0 | +0.2% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | -27.4% | -35.0% to -0.8% | 0 | 0 | -4.6% | 13 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -24.6% | -29.5% to -12.8% | 0 | 0 | -4.4% | 11 |

3-year: none of 52 cleared, none beat SPY; -25.9% to +25.4%. 1-year total returns: -14.9% to +64.7%. 2-year return less SPY: -60.5 to -12.5 points.
Deepest fall inside the two years: -45.6% to -25.8%.

## What the labels suggest (hypotheses only)

- **The stock lagged SPY over two and three years from every one of the 105 dates.** No call that expected it to win could hold against the benchmark.
- **CHEAP failed: 1 of 55 held. RICH worked: 46 of 49.** The two halves of the period explain most of it, not weekly judgement: the class changed for good once, in January 2009.
- **The merger's growth made the 2008 calls.** On the 42 dates to 2008-10-17 BASE was +64% to +124% a year, because the year-ago quarter was The Bank of New York
  alone. All were CHEAP and BUY; the median two-year return was -29% and none held. Growth per share was far lower: the merger's shares came with the revenue.
- **The floor was no floor.** It rested on FY07's $2.64, and the price first closed a week under it on 2008-06-27. At 10% or more under it (26 dates) the median was +10%, 5
  cleared the hurdle and 4 calls held.
- **The best entries came with the worst readings.** The proxy composite's rank correlation with the two-year return is -0.75, the price's -0.76. The best date
  was 2009-03-06 ($18.25, +69%, 30 points behind SPY), rated RICH.
- **The switch to $1.47 was right for the wrong reason.** From 2009-03-13 the calls were RICH and AVOID on 43 dates and all held (median -14%), on an EPS that kept charges
  the company had called separate six weeks before. With $2.38 kept, 14 dates from March 2009 would have read CHEAP.
- **RICH beside BUY (5 dates, 2009-01-23 to 2009-02-20) split:** the class held on 3, and 2 cleared the hurdle.

**What could be used from this, once tested elsewhere:** in the four quarters after a merger, do not let as-published revenue growth stand in for growth per share;
check it against the release's pro forma figure and the share count. When a company prints two adjusted EPS figures for one year, read the call on both. These
are one stock's results over two years with overlapping windows, so they are weak evidence.
