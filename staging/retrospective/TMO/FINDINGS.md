# TMO retrospective findings (hindsight)

Patterns seen in `outcome.json` for the TMO weekly dates: 105 from 2008-01-04 to 2009-12-31, all Thermo Fisher Scientific Inc. (NYSE:
TMO). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (3aa9904b8, 46d01929a, 80542e522,
3f71aa825, 9748f0fc1), on 2026-12-01. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1, "Thermo Fisher: life-science tools leader") was first seen there, after every model had been
built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons. No dividend was paid in the range or the two years
after it. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark
(SPY), RICH should miss the hurdle and lag it, FAIR sits between.
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-02-01) | 5 | -10.0% | -15.1% to -8.2% | 0 | 5 | -19.9% | 0 |
| class FAIR, legacy tier BUY (2008-02-07 to 2008-09-26) | 29 | -13.8% | -29.3% to -4.0% | 0 | 13 | -19.0% | 25 |
| class RICH, legacy tier BUY (2008-05-02 to 2008-06-13) | 5 | -11.5% | -12.2% to -5.7% | 0 | 5 | -19.8% | 0 |
| class CHEAP, legacy tier BUY (2008-10-03 to 2008-12-26) | 13 | +44.3% | -5.4% to +74.1% | 9 | 8 | +38.2% | 9 |
| FY07E $0.82 (FY06's GAAP; adjusted-only guides) (2008-01-04 to 2008-02-01) | 5 | -10.0% | -15.1% to -8.2% | 0 | 5 | -19.9% | 0 |
| FY08E $1.76 (FY07's GAAP; adjusted-only guides) (2008-02-07 to 2008-12-26) | 47 | -9.4% | -29.3% to +74.1% | 9 | 26 | -18.0% | 34 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -10.0% | -15.1% to -8.2% | 0 | 5 | -19.9% | 0 |
| latest print Q4 2007 (2008-02-07 to 2008-04-18) | 11 | -10.7% | -17.4% to -4.0% | 0 | 8 | -21.9% | 11 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | -11.5% | -16.2% to -4.1% | 0 | 10 | -18.5% | 8 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | -19.8% | -29.3% to +15.7% | 0 | 0 | -17.2% | 6 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +55.6% | +26.7% to +74.1% | 9 | 8 | +45.4% | 9 |
3y (52 dates with one): 0 of 52 cleared, 18 beat SPY; range -18.2% to +51.6%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +46.3% | -9.3% to +79.8% | 31 | 19 | +27.6% | 33 |
| FY08E $1.76 (FY07's GAAP; adjusted-only guides) (2009-01-02 to 2009-01-30) | 5 | +58.7% | +45.6% to +66.8% | 5 | 3 | +41.0% | 5 |
| FY09E $2.27 (FY08's GAAP; adjusted-only guides) (2009-02-05 to 2009-07-02) | 22 | +57.6% | +43.8% to +79.8% | 22 | 11 | +40.8% | 22 |
| FY09E $2.24 (FY08's GAAP; adjusted-only guides) (2009-07-10 to 2009-12-31) | 26 | +12.4% | -9.3% to +68.8% | 4 | 5 | +22.2% | 6 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +58.7% | +45.6% to +66.8% | 5 | 3 | +41.0% | 5 |
| latest print Q4 2008 (2009-02-05 to 2009-04-17) | 11 | +53.2% | +43.8% to +66.9% | 11 | 0 | +40.8% | 11 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +64.5% | +49.2% to +79.8% | 13 | 13 | +37.9% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +17.1% | +7.1% to +46.3% | 2 | 3 | +22.5% | 4 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | -3.8% | -9.3% to +14.2% | 0 | 0 | +18.2% | 0 |
3y (53 dates with one): 9 of 53 cleared, 3 beat SPY; range +12.7% to +72.3%

## What the labels suggest (hypotheses only)

- **The calls held on 67 of 105 dates:** FAIR on 25 of 29, CHEAP on 42 of 66 (9 of 13 in 2008, 33 of 53 in 2009), RICH on none of 10.
  Every RICH date (the 5 of January 2008 on FY06's $0.82, 63-68x; the 5 of May-June 2008 at the 63rd-64th percentile) lost money over two
  years (-6% to -15%) but beat a falling SPY, so the call fails on the benchmark leg, not on the hurdle.
- **The GAAP anchor overstated the multiple, but not the direction in 2008:** the FAIR dates on FY07's $1.76 (26-35x GAAP, about 18-20x
  the company's adjusted $3.05-3.17 guides) returned -4% to -29% over two years, near SPY (13 of 29 beat it). The sensitivity that reads
  the adjusted midpoints would have made 39 of those dates CHEAP; the labels do not support that reading for February-September 2008.
- **The best entries were late October 2008 to mid-July 2009** (the Q3 2008 to Q1 2009 prints' dates, 2008-10-24 to 2009-07-17, 15-23x
  the last full year's GAAP EPS, under or near the EPP floor): +27% to +80% over two years, every date from the Q4 2008 print to the Q1
  2009 print clearing the hurdle.
- **The late-2009 CHEAP calls failed:** the Q2 and Q3 2009 prints' dates (2009-07-24 to 2009-12-31, 20-22x, BASE -15.5% to -16.5%/yr)
  returned -9% to +46% and lagged SPY on 21 of 24, as in the other industrial series of the period: the class stayed CHEAP after the
  recovery had been priced. Of the tested encodings, FY2001's exclusion (history from 2002) and the signals at BEAR are the ones whose
  moves reach the last date (README, "TMO"); which of these dates they move is not broken out here.
- **Scenario landing:** BASE 103, BULL 2 of 105: the two-year price landed in the band of BASE's negative growth (the merger dilution) at
  the window's median multiple, which held up better than the falling revenue guides of 2009 suggested.
- **The kind held:** DURABLE then (no 10-K of the period called the business cyclical), DURABLE in today's profile, at a lower risk (1).
  Label only.
- One stock and two years: "a GAAP anchor that carries heavy acquisition amortization makes a serial acquirer look expensive against its
  own history" is a hypothesis to test on other acquisitive companies over the same dates, not a rule.
