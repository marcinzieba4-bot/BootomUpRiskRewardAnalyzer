# ORLY retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 ORLY weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into
another ticker's. The batch was scored on 2026-12-24, after its build, validation outputs, README section and firewall result were committed and pushed (cde8a0e3d, b8209773e, 0e0d7b604). The one-line
2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there. The hurdle is 15% a year, about +32% over two years. "Call held" is `call_check_2y`:
CHEAP should clear the hurdle or beat SPY. The year tables come from `retro/generators/orly/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +82.0% | +24.9% to +156.6% | 49 | 52 | +49.8% | 52 |
| FY07E $1.55 (FY06's) (2008-01-04 to 2008-02-22) | 8 | +39.2% | +24.9% to +52.2% | 5 | 8 | +32.0% | 8 |
| FY08E $1.67 (FY07's) (2008-02-26 to 2008-04-18) | 8 | +51.4% | +36.4% to +56.9% | 8 | 8 | +38.3% | 8 |
| FY08E $1.83 (guide midpoint) (2008-04-24 to 2008-07-18) | 13 | +95.1% | +64.1% to +115.7% | 13 | 13 | +56.7% | 13 |
| FY08E $1.59 (guide midpoint) (2008-07-25 to 2008-10-24) | 14 | +89.2% | +58.8% to +156.0% | 14 | 14 | +52.7% | 14 |
| FY08E $1.58 (guide midpoint) (2008-10-31 to 2008-12-26) | 9 | +115.8% | +104.4% to +156.6% | 9 | 9 | +66.0% | 9 |
| latest print Q3 FY07 (2008-01-04 to 2008-02-22) | 8 | +39.2% | +24.9% to +52.2% | 5 | 8 | +32.0% | 8 |
| latest print Q4 FY07 (2008-02-26 to 2008-04-18) | 8 | +51.4% | +36.4% to +56.9% | 8 | 8 | +38.3% | 8 |
| latest print Q1 FY08 (2008-04-24 to 2008-07-18) | 13 | +95.1% | +64.1% to +115.7% | 13 | 13 | +56.7% | 13 |
| latest print Q2 FY08 (2008-07-25 to 2008-10-24) | 14 | +89.2% | +58.8% to +156.0% | 14 | 14 | +52.7% | 14 |
| latest print Q3 FY08 (2008-10-31 to 2008-12-26) | 9 | +115.8% | +104.4% to +156.6% | 9 | 9 | +66.0% | 9 |

Three years: all 52 dates cleared the hurdle and beat SPY (+85.9% to +236.8%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +75.1% | +45.5% to +115.7% | 53 | 43 | +55.2% | 53 |
| FY08E $1.58 (guide midpoint) (2009-01-02 to 2009-02-13) | 7 | +98.1% | +87.4% to +101.4% | 7 | 7 | +72.3% | 7 |
| FY09E $1.85 (guide midpoint) (2009-02-20 to 2009-04-24) | 10 | +60.5% | +45.5% to +75.4% | 10 | 1 | +49.9% | 10 |
| FY09E $1.94 (guide midpoint) (2009-05-01 to 2009-07-24) | 13 | +65.4% | +51.4% to +76.9% | 13 | 12 | +47.9% | 13 |
| FY09E $2.11 (guide midpoint) (2009-07-31 to 2009-10-23) | 13 | +83.8% | +46.3% to +101.1% | 13 | 13 | +57.9% | 13 |
| FY09E $2.23 (guide midpoint) (2009-10-30 to 2009-12-31) | 10 | +104.1% | +93.7% to +115.7% | 10 | 10 | +63.5% | 10 |
| latest print Q3 FY08 (2009-01-02 to 2009-02-13) | 7 | +98.1% | +87.4% to +101.4% | 7 | 7 | +72.3% | 7 |
| latest print Q4 FY08 (2009-02-20 to 2009-04-24) | 10 | +60.5% | +45.5% to +75.4% | 10 | 1 | +49.9% | 10 |
| latest print Q1 FY09 (2009-05-01 to 2009-07-24) | 13 | +65.4% | +51.4% to +76.9% | 13 | 12 | +47.9% | 13 |
| latest print Q2 FY09 (2009-07-31 to 2009-10-23) | 13 | +83.8% | +46.3% to +101.1% | 13 | 13 | +57.9% | 13 |
| latest print Q3 FY09 (2009-10-30 to 2009-12-31) | 10 | +104.1% | +93.7% to +115.7% | 10 | 10 | +63.5% | 10 |

Three years: all 53 dates cleared the hurdle and beat SPY (+111.6% to +190.9%).

## What the labels suggest (hypotheses only)

- **The call held on all 105 dates.** 102 cleared the two-year hurdle and 95 beat SPY; the median two-year return was +75.1%. With one class throughout, the series cannot show whether the class separates good dates
  from bad: buying on any date worked. The evidence is one company in one recovery, and the weekly windows overlap, so it is far fewer than 105 independent tests.
- **The right label came partly from the wrong reason.** From the Q3 FY08 to the Q2 FY09 print, CSK's sales put BASE at +65% to +82%/yr and the two-year BASE price at $84-124. The shares were worth
  $55-67 two years on, on the dates sampled. On 36 of those 52 dates the outcome landed nearest the BEAR scenario although the return cleared the hurdle. The class held; the scenario prices did not.
- **A stricter growth reading would have been wrong here.** Comparable store sales instead of reported growth turns 29 of those dates RICH or FAIR, and every one of the 52 cleared the hurdle. This is no argument
  for the rule: the return came from margins and EPS, which the growth input does not measure.
- **Closes at or below the EPP floor did better:** a median of +98.4% on 21 dates, against +67.8% on the 84 above it. The groups were compared after seeing the outcomes.
- **February to July 2009 was the weakest stretch against SPY:** 14 of 24 dates beat it, because the market itself rebounded from its low.
- **Drawdowns stayed moderate:** at worst -31.8% within two years, from 2008-01-04.
