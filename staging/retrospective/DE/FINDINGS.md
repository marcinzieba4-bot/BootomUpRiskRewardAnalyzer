# DE retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 weekly dates from 2008-01-04 to 2009-12-31, all Deere & Company (NYSE: DE). They are **labels and hypotheses**: never feed them back
into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (ef270d6d2, 9ce743398, 814a0145b), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 1, against
DURABLE, risk 2, then) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`:
CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss both, FAIR should land between. The tables come from `retro/generators/de/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 51 | -13.6% | -39.8% to +162.0% | 14 | 25 | -24.1% | 25 |
| class CHEAP, legacy tier ACCUMULATE (2008-04-18 to 2008-04-18) | 1 | -32.3% | -32.3% to -32.3% | 0 | 0 | -47.7% | 0 |
| FY08E $4.685 (2008-01-04 to 2008-02-08) | 6 | -32.6% | -39.8% to -23.4% | 0 | 0 | -48.1% | 0 |
| FY08E $4.95 (2008-02-14 to 2008-05-09) | 13 | -27.7% | -35.9% to -21.8% | 0 | 0 | -44.5% | 0 |
| FY08E $5 (2008-05-15 to 2008-11-21) | 28 | +0.3% | -27.5% to +162.0% | 9 | 20 | -18.7% | 20 |
| FY09E $4.45 (2008-11-28 to 2008-12-26) | 5 | +124.9% | +112.9% to +151.9% | 5 | 5 | +71.6% | 5 |
| latest print Q4 FY07 (2008-01-04 to 2008-02-08) | 6 | -32.6% | -39.8% to -23.4% | 0 | 0 | -48.1% | 0 |
| latest print Q1 FY08 (2008-02-14 to 2008-05-09) | 13 | -27.7% | -35.9% to -21.8% | 0 | 0 | -44.5% | 0 |
| latest print Q2 FY08 (2008-05-15 to 2008-08-08) | 13 | -17.1% | -27.5% to +1.8% | 0 | 5 | -27.6% | 5 |
| latest print Q3 FY08 (2008-08-14 to 2008-11-21) | 15 | +80.6% | -5.2% to +162.0% | 9 | 15 | +47.2% | 15 |
| latest print Q4 FY08 (2008-11-28 to 2008-12-26) | 5 | +124.9% | +112.9% to +151.9% | 5 | 5 | +71.6% | 5 |
3y (52 dates with one): 13 of 52 cleared, 52 beat SPY; range -3.9% to +158.1%
1-year total returns: -68.0% to 73.1%. 2-year return less SPY: -21.9 to 120.8 points.
Deepest fall inside the two years: -73.8% to -46.0%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-10) | 21 | +151.1% | +88.5% to +271.2% | 21 | 21 | +90.8% | 21 |
| class FAIR, legacy tier BUY (2009-05-21 to 2009-07-17) | 6 | +109.7% | +96.6% to +126.0% | 6 | 6 | +98.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2009-06-05 to 2009-08-14) | 6 | +85.3% | +62.4% to +97.8% | 6 | 6 | +85.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-08-20 to 2009-11-13) | 12 | +68.2% | +59.1% to +91.0% | 12 | 12 | +88.7% | 0 |
| class RICH, legacy tier WATCHLIST (2009-10-23 to 2009-11-20) | 2 | +55.8% | +51.4% to +55.8% | 2 | 2 | +72.5% | 0 |
| class RICH, legacy tier AVOID (2009-11-27 to 2009-12-31) | 6 | +48.2% | +39.2% to +54.5% | 6 | 6 | +52.6% | 0 |
| FY09E $4.45 (2009-01-02 to 2009-02-13) | 7 | +130.4% | +88.5% to +170.8% | 7 | 7 | +65.3% | 7 |
| FY09E $3.54 (2009-02-19 to 2009-05-15) | 13 | +170.8% | +109.2% to +271.2% | 13 | 13 | +97.5% | 13 |
| FY09E $2.6 (2009-05-21 to 2009-08-14) | 13 | +97.8% | +62.4% to +151.1% | 13 | 13 | +88.0% | 1 |
| FY09E $2.59 (2009-08-20 to 2009-11-20) | 14 | +65.5% | +51.4% to +91.0% | 14 | 14 | +87.8% | 0 |
| FY10E $2.13 (2009-11-27 to 2009-12-31) | 6 | +48.2% | +39.2% to +54.5% | 6 | 6 | +52.6% | 0 |
| latest print Q4 FY08 (2009-01-02 to 2009-02-13) | 7 | +130.4% | +88.5% to +170.8% | 7 | 7 | +65.3% | 7 |
| latest print Q1 FY09 (2009-02-19 to 2009-05-15) | 13 | +170.8% | +109.2% to +271.2% | 13 | 13 | +97.5% | 13 |
| latest print Q2 FY09 (2009-05-21 to 2009-08-14) | 13 | +97.8% | +62.4% to +151.1% | 13 | 13 | +88.0% | 1 |
| latest print Q3 FY09 (2009-08-20 to 2009-11-20) | 14 | +65.5% | +51.4% to +91.0% | 14 | 14 | +87.8% | 0 |
| latest print Q4 FY09 (2009-11-27 to 2009-12-31) | 6 | +48.2% | +39.2% to +54.5% | 6 | 6 | +52.6% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +60.8% to +225.9%
1-year total returns: 21.8% to 137.8%. 2-year return less SPY: 24.5 to 172.6 points.
Deepest fall inside the two years: -46.0% to -20.9%.

## What the labels suggest (hypotheses only)

- **The class was wrong at both ends and right in the middle.** The call held on 46 of 105 dates: CHEAP on 46 of 73, FAIR on 0 of 12, RICH on 0 of 20. The first 27 dates (to 2008-07-03), all CHEAP, lost 14-40%
  over two years and trailed SPY; the 46 CHEAP dates from 2008-07-11 beat SPY; every FAIR and RICH date from May 2009 returned 39-126% and cleared the hurdle.
- **Both errors come from the same place, the earnings base.** In early 2008 the outlook put EPS at a record $4.69-5.01 and the price at 16-19 times it, near its median. In 2009 it had fallen to $2.13-2.60 and the price stood at
  14-27 times it. A multiple of the current year's earnings looked cheap near the peak and dear near the trough: the usual trap for a cyclical company, although the 10-Ks' words made the label DURABLE.
- **The rule for current-year EPS decided the 2009 classes.** With the last full year's EPS standing instead, 26 of the 32 FAIR and RICH dates would have been CHEAP. That reading was not chosen, and this result is no reason to
  choose it: the rule was fixed before the build on the precedent of other tickers.
- **The distance to the panic floor separated the dates better than the class did.** On or under the floor all 25 dates held and cleared the hurdle (medians +129% and +160%); up to 40% above it 21 of 24 beat SPY and 10 cleared;
  more than 40% above it the results split by year, 24 losses or lags in 2008 and 32 gains in 2009. The rank correlation of the gap with the two-year return is -0.52, of the price alone -0.97: mostly one crash and one recovery.
- **The signals pointed the wrong way.** The rank correlation of the proxy composite with the two-year return is -0.52. It was highest (2.85) before the fall and lowest (1.50-1.80) in the recovery. The model-against-market gap had none (0.03).

**What could be used from this, once tested elsewhere:** for a company whose earnings swing with an industry, a CHEAP on record guided earnings and a RICH on cut ones both deserve a second look at a mid-cycle EPS, and a price at or
under the panic floor may say more than the class. These are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.
