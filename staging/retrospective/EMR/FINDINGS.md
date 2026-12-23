# EMR retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 EMR weekly dates from 2008-01-04 to 2009-12-31, all Emerson Electric Co. (NYSE: EMR). They are **labels and hypotheses**: never feed them back into the
method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed
(699d9c4d5, 1d46a4cff, 23874c8de), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today CYCLICAL, risk 2, against DURABLE, risk 2, then) was first
seen there and changed nothing. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is about +32% over two years. "Call held" is `call_check_2y`:
CHEAP should clear the hurdle or beat the benchmark (SPY), FAIR should land within 15 points of SPY, RICH should miss the hurdle and lag SPY. The tables come from
`retro/generators/emr/findings_tables.py 2008,2009`.

# 2008-2009

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2008-01-04 to 2008-06-13) | 4 | -13.5% | -14.9% to -13.4% | 0 | 4 | -24.6% | 4 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-26) | 46 | +4.4% | -13.8% to +90.2% | 14 | 46 | -11.0% | 46 |
| class FAIR, legacy tier ACCUMULATE (2008-05-16 to 2008-05-30) | 2 | -10.0% | -15.7% to -10.0% | 0 | 2 | -27.8% | 2 |
| FY08E $2.99 (2008-01-04 to 2008-02-01) | 5 | -12.5% | -14.8% to -4.7% | 0 | 5 | -30.8% | 5 |
| FY08E $3 (2008-02-06 to 2008-05-02) | 13 | +2.2% | -6.6% to +6.4% | 0 | 13 | -24.7% | 13 |
| FY08E $3.05 (2008-05-07 to 2008-08-01) | 13 | -6.9% | -15.7% to +7.8% | 0 | 13 | -21.0% | 13 |
| FY08E $3.08 (2008-08-06 to 2008-10-31) | 13 | +22.9% | +1.9% to +86.6% | 6 | 13 | +4.3% | 13 |
| FY09E $3 (2008-11-05 to 2008-12-26) | 8 | +79.3% | +62.4% to +90.2% | 8 | 8 | +45.2% | 8 |
| latest print Q4 FY07 (2008-01-04 to 2008-02-01) | 5 | -12.5% | -14.8% to -4.7% | 0 | 5 | -30.8% | 5 |
| latest print Q1 FY08 (2008-02-06 to 2008-05-02) | 13 | +2.2% | -6.6% to +6.4% | 0 | 13 | -24.7% | 13 |
| latest print Q2 FY08 (2008-05-07 to 2008-08-01) | 13 | -6.9% | -15.7% to +7.8% | 0 | 13 | -21.0% | 13 |
| latest print Q3 FY08 (2008-08-06 to 2008-10-31) | 13 | +22.9% | +1.9% to +86.6% | 6 | 13 | +4.3% | 13 |
| latest print Q4 FY08 (2008-11-05 to 2008-12-26) | 8 | +79.3% | +62.4% to +90.2% | 8 | 8 | +45.2% | 8 |

3y (52 dates with one): 8 of 52 cleared, 48 beat SPY; range -3.6% to +79.7%

1-year total returns: -46.6% to 38.9%. 2-year return less SPY: 1.3 to 48.8 points.

Deepest fall inside the two years: -57.3% to -36.4%.

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-17) | 28 | +83.6% | +53.2% to +148.0% | 28 | 28 | +64.6% | 28 |
| class FAIR, legacy tier BUY (2009-05-06 to 2009-05-06) | 1 | +60.5% | +60.5% to +60.5% | 1 | 1 | +47.4% | 1 |
| class RICH, legacy tier BUY (2009-07-24 to 2009-10-30) | 8 | +38.6% | +25.0% to +57.1% | 5 | 8 | +51.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-09-11 to 2009-10-23) | 6 | +19.5% | +14.9% to +28.4% | 0 | 5 | +39.4% | 0 |
| class RICH, legacy tier WATCHLIST (2009-09-18 to 2009-09-18) | 1 | +17.9% | +17.9% to +17.9% | 0 | 0 | +33.2% | 1 |
| class RICH, legacy tier AVOID (2009-11-04 to 2009-12-31) | 9 | +25.9% | +13.2% to +35.9% | 1 | 7 | +26.8% | 2 |
| FY09E $3 (2009-01-02 to 2009-01-30) | 5 | +80.8% | +57.7% to +83.6% | 5 | 5 | +49.8% | 5 |
| FY09E $2.83 (2009-02-04 to 2009-04-03) | 9 | +120.8% | +93.0% to +148.0% | 9 | 9 | +82.4% | 9 |
| FY09E $2.5 (2009-04-09 to 2009-07-31) | 17 | +71.0% | +42.4% to +93.2% | 17 | 17 | +61.1% | 15 |
| FY09E $2.25 (2009-08-05 to 2009-10-30) | 13 | +25.4% | +14.9% to +39.3% | 3 | 11 | +42.0% | 1 |
| FY10E $2.27 (2009-11-04 to 2009-12-31) | 9 | +25.9% | +13.2% to +35.9% | 1 | 7 | +26.8% | 2 |
| latest print Q4 FY08 (2009-01-02 to 2009-01-30) | 5 | +80.8% | +57.7% to +83.6% | 5 | 5 | +49.8% | 5 |
| latest print Q1 FY09 (2009-02-04 to 2009-05-01) | 13 | +100.7% | +78.4% to +148.0% | 13 | 13 | +66.0% | 13 |
| latest print Q2 FY09 (2009-05-06 to 2009-07-31) | 13 | +67.2% | +42.4% to +93.2% | 13 | 13 | +62.2% | 11 |
| latest print Q3 FY09 (2009-08-05 to 2009-10-30) | 13 | +25.4% | +14.9% to +39.3% | 3 | 11 | +42.0% | 1 |
| latest print Q4 FY09 (2009-11-04 to 2009-12-31) | 9 | +25.9% | +13.2% to +35.9% | 1 | 7 | +26.8% | 2 |

3y (53 dates with one): 23 of 53 cleared, 17 beat SPY; range +26.9% to +110.5%

1-year total returns: 15.7% to 97.9%. 2-year return less SPY: -3.5 to 53.8 points.

Deepest fall inside the two years: -36.4% to -19.3%.

## What the labels suggest (hypotheses only)

- **CHEAP held on all 78 dates, but in two different ways.** All 78 beat SPY; 42 cleared the hurdle, none of them before 2008-09-26. On the 36 to 2008-09-19 the two-year return was between
  -15% and +23%: the call was right only against an index that did worse.
- **RICH held on 3 of 24.** From 2009-07-24 the stock returned +13% to +57% in two years and beat SPY on 20 of the 24 dates. Eighteen of the 24 missed the hurdle, so half of the call was right. The model
  projected guided sales of -12% to -20% for two more years, just as orders and sales were levelling off.
- **Guides at the bottom of a cycle misled BASE.** The next-quarter range used from November 2009 (-20% to -17%) described the quarter, not the two years. The year's range (-7% to -5%) gives the same classes, so the
  fault is not in the choice of range but in carrying any trough guide forward.
- **The distance to the panic floor ordered the dates better than the class did.** At 20% or more under the floor all 25 dates cleared the hurdle (median +84%); from there to the floor 20 of 23 did; up to 10% above it 2 of 25;
  more than 10% above it 2 of 32. The rank correlation of the gap with the two-year return is -0.78 (with the return less SPY -0.87). The price alone gives -0.97 (-0.72), so much of this is one crash and one recovery.
- **The signals pointed the wrong way.** The rank correlation of the proxy composite with the two-year return is -0.43: it was 2.65-3.00 before the fall, 2.00 at the price low of March 2009 and lowest
  (1.30) from August to October 2009, when two-year returns were still +15% to +39%.
- **Current guides against stale EPS.** The EPS range fell from $3.075 to $2.25 between October 2008 and August 2009, and the class stayed CHEAP, but for one FAIR date, until late July 2009 because the price had fallen further.

**What could be used from this, once tested elsewhere:** for an industrial with falling guides, a RICH that rests on BASE extrapolating a trough guide deserves a second look, and the gap to the floor may be worth more than the class.
Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.
