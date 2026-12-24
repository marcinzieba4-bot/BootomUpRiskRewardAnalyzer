# RTX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 RTX weekly dates from 2008-01-04 to 2009-12-31, all United Technologies Corporation (NYSE: UTX). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs,
README section and firewall result were committed and pushed (ea05da4ec, abdacc752, 744775272, 3ec5be563, fff35f5eb), on 2026-12-24. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1; then CYCLICAL, risk 2) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should do neither, FAIR should land within 15 points of it. The
tables come from `retro/generators/rtx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2008-01-04 to 2008-01-04) | 1 | -0.7% | -0.7% to -0.7% | 0 | 1 | -26.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2008-01-11 to 2008-01-11) | 1 | +4.7% | +4.7% to +4.7% | 0 | 1 | -22.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-18 to 2008-05-16) | 7 | +3.8% | -5.0% to +10.0% | 0 | 7 | -14.0% | 7 |
| class CHEAP, legacy tier BUY (2008-01-24 to 2008-12-26) | 43 | +11.8% | -4.6% to +68.3% | 13 | 43 | +4.1% | 43 |
| FY07E $4.24 (2008-01-04 to 2008-01-18) | 3 | +4.7% | -0.7% to +10.0% | 0 | 3 | -22.5% | 1 |
| FY08E $4.75 (2008-01-24 to 2008-07-11) | 25 | +3.8% | -5.0% to +16.3% | 0 | 25 | -12.7% | 25 |
| FY08E $4.88 (2008-07-18 to 2008-10-10) | 13 | +13.1% | +6.4% to +59.8% | 2 | 13 | +5.9% | 13 |
| FY08E $4.92 (2008-10-17 to 2008-12-26) | 11 | +61.8% | +41.9% to +68.3% | 11 | 11 | +40.0% | 11 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | +4.7% | -0.7% to +10.0% | 0 | 3 | -22.5% | 1 |
| latest print Q4 2007 (2008-01-24 to 2008-04-11) | 12 | +7.5% | -5.0% to +11.8% | 0 | 12 | -14.6% | 12 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +3.8% | -0.9% to +16.3% | 0 | 13 | -7.8% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | +13.1% | +6.4% to +59.8% | 2 | 13 | +5.9% | 13 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +61.8% | +41.9% to +68.3% | 11 | 11 | +40.0% | 11 |

3y (52 dates with one): 13 of 52 cleared, 52 beat SPY; range +10.2% to +72.6%

1-year total returns: -40.8% to +48.9%. 2-year return less SPY: +10.7 to +27.8 points. Deepest fall inside the two years: -50.0% to -31.6%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-22) | 30 | +79.2% | +49.2% to +123.5% | 30 | 30 | +51.1% | 30 |
| class FAIR, legacy tier BUY (2009-07-31 to 2009-07-31) | 1 | +58.3% | +58.3% to +58.3% | 1 | 1 | +46.5% | 0 |
| class RICH, legacy tier BUY (2009-08-07 to 2009-12-31) | 22 | +20.8% | +9.4% to +39.4% | 3 | 18 | +27.7% | 4 |
| FY08E $4.92 (2009-01-02 to 2009-01-16) | 3 | +56.2% | +49.2% to +61.1% | 3 | 3 | +35.8% | 3 |
| FY09E $4.9 (2009-01-22 to 2009-04-17) | 13 | +94.2% | +70.5% to +123.5% | 13 | 13 | +63.0% | 13 |
| FY09E $4.25 (2009-04-22 to 2009-07-17) | 13 | +72.7% | +53.6% to +92.7% | 13 | 13 | +47.9% | 13 |
| FY09E $4.1 (2009-07-22 to 2009-12-31) | 24 | +20.8% | +9.4% to +71.5% | 5 | 20 | +29.1% | 5 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +56.2% | +49.2% to +61.1% | 3 | 3 | +35.8% | 3 |
| latest print Q4 2008 (2009-01-22 to 2009-04-17) | 13 | +94.2% | +70.5% to +123.5% | 13 | 13 | +63.0% | 13 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +72.7% | +53.6% to +92.7% | 13 | 13 | +47.9% | 13 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | +23.8% | +17.6% to +71.5% | 4 | 13 | +34.1% | 1 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | +17.2% | +9.4% to +35.0% | 1 | 7 | +18.2% | 4 |

3y (53 dates with one): 23 of 53 cleared, 19 beat SPY; range +21.1% to +126.2%

1-year total returns: +12.6% to +89.0%. 2-year return less SPY: -6.5 to +33.5 points. Deepest fall inside the two years: -31.6% to -17.8%.

Two-year price nearest to: BASE on 89 dates, BEAR on 8, BULL on 8 (both years).

## What the labels suggest (hypotheses only)

- **The call held on 84 of 105 dates: all 80 CHEAP, 4 of 22 RICH, none of 3 FAIR.** The stock beat SPY over two years on 101 of the 105 dates, so "CHEAP beats SPY" was true almost whatever the model said.
  The fairer test is the hurdle: 43 of 80 CHEAP dates cleared 15% a year, against 3 of 22 RICH ones.
- **CHEAP before the fall was a relative call only.** On the 23 CHEAP dates to 2008-06-20 the median two-year return was +1.8% and none cleared the hurdle; the deepest fall inside each window was 45-50%.
  From 2008-10-03 to 2009-07-22 all 43 cleared it, with a median of +70.5%.
- **The distance to the EPP floor separated these two.** At 20% or more under the floor (26 dates) all cleared, median +69%; from there to the floor 15 of 29; up to 10% above it 5 of 23; further above it 1 of 27.
  The rank correlation with the two-year return is -0.67, and still -0.68 on the return less SPY. Price alone gives -0.94 and -0.48: against the market the gap says more than the price does.
- **RICH was right on size and wrong on sign.** The 22 dates returned a median of +20.8% in two years: under the hurdle, yet 3.5 points ahead of SPY. The four that held are the last four, from 2009-12-11.
- **The class turned RICH on a guide, not on a multiple.** BASE carried the 2009 revenue fall (-9.7%) two years forward, while the multiple was still under its median in August. The two-year price landed
  in the BASE scenario on 89 of 105 dates, and in BULL on 8 around the turn (2009-05-01 to 07-31).
- **The tier ranked badly in 2009.** BUY on all 22 RICH dates, because BULL starts from 1999's earnings after its charges.
- **The signals ran against the return** (rank correlation -0.60 with the two-year return): they scored best early in 2008 and worst in 2009. Against SPY the figure is +0.18, close to nothing.
- **The stale $4.65-5.15 range did no harm.** The five dates from 2009-03-20 to 04-17 returned +83% to +106%.
- **Agreement among the robustness variants helped little beyond the class:** the call held on 75 of the 82 dates where all agree and on 9 of the 23 others, but the 80 CHEAP dates explain most of that.

**What could be used from this, once tested elsewhere:** for a cyclical, diversified company, treat CHEAP above the EPP floor as "should beat the market" and only CHEAP well under it as "should earn 15% a year";
do not act on the legacy BUY tier where the class says RICH; and read a RICH call that rests on a falling revenue guide as "no hurdle return", not as a reason to expect a loss.

**Limits.** One company, one crash and one recovery. Weekly dates share almost all of their two-year windows, so the 105 rows are a handful of independent observations.
