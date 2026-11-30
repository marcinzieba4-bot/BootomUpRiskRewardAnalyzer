# HON retrospective findings (hindsight)

Patterns seen in `outcome.json` for the HON weekly dates: 105 from 2008-01-04 to 2009-12-31, all Honeywell International Inc. (NYSE: HON).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed, on 2026-11-30. The one-line 2026
profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 2, "Honeywell: diversified
industrial post-spin; ...") was first seen there, after every model had been built, validated and committed. Every date has its 6-month,
1-, 2- and 3-year horizons. Total returns include the dividends ($0.25-$0.3025 a quarter in the range). The 15%/yr hurdle is +32.2% over
two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag
it, FAIR sits between. Tables: `python3 retro/generators/hon/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -15.6% | -32.2% to +105.7% | 12 | 18 | -20.6% | 18 |
| FY07E (the Q3 2007 release's $3.14-3.16) (2008-01-04 to 2008-01-18) | 3 | -20.8% | -26.8% to -18.7% | 0 | 0 | -39.5% | 0 |
| FY08E (no guide: FY07's $3.16) (2008-01-25 to 2008-04-11) | 12 | -21.8% | -32.2% to -15.0% | 0 | 0 | -36.8% | 0 |
| FY08E (the Q1 2008 release's $3.70-3.80) (2008-04-18 to 2008-07-11) | 13 | -19.6% | -24.4% to -10.7% | 0 | 1 | -33.7% | 1 |
| FY08E (the Q2 2008 release's $3.75-3.85) (2008-07-18 to 2008-10-10) | 13 | -9.8% | -16.2% to +57.3% | 1 | 6 | -17.7% | 6 |
| FY08E (the Q3 2008 release's $3.76-3.80) (2008-10-17 to 2008-12-26) | 11 | +82.5% | +62.6% to +105.7% | 11 | 11 | +50.1% | 11 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -20.8% | -26.8% to -18.7% | 0 | 0 | -39.5% | 0 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | -21.8% | -32.2% to -15.0% | 0 | 0 | -36.8% | 0 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | -19.6% | -24.4% to -10.7% | 0 | 1 | -33.7% | 1 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -9.8% | -16.2% to +57.3% | 1 | 6 | -17.7% | 6 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +82.5% | +62.6% to +105.7% | 11 | 11 | +50.1% | 11 |
3y (52 dates with one): 12 of 52 cleared, 49 beat SPY; range -8.4% to +120.4%


## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 50 | +74.4% | +18.9% to +149.8% | 43 | 50 | +46.0% | 50 |
| class RICH, legacy tier BUY (2009-09-18 to 2009-09-18) | 1 | +23.6% | +23.6% to +23.6% | 0 | 1 | +32.8% | 0 |
| class FAIR, legacy tier BUY (2009-12-04 to 2009-12-11) | 2 | +41.3% | +38.4% to +41.3% | 2 | 2 | +34.3% | 0 |
| FY08E (the Q3 2008 release's $3.76-3.80) (2009-01-02 to 2009-01-23) | 4 | +74.4% | +60.4% to +76.7% | 4 | 4 | +35.6% | 4 |
| FY09E (the Q4 2008 release's $3.20-3.55) (2009-01-30 to 2009-04-17) | 12 | +104.6% | +76.0% to +149.8% | 12 | 12 | +60.4% | 12 |
| FY09E (the Q1 2009 release's $2.85-3.20) (2009-04-24 to 2009-07-24) | 14 | +86.0% | +63.8% to +106.5% | 14 | 14 | +54.8% | 14 |
| FY09E (the Q2 2009 release's $2.85) (2009-07-28 to 2009-10-16) | 12 | +29.1% | +18.9% to +62.5% | 4 | 12 | +43.5% | 11 |
| FY09E (the Q3 2009 release's $2.85) (2009-10-23 to 2009-12-31) | 11 | +44.3% | +34.4% to +57.1% | 11 | 11 | +37.8% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +74.4% | +60.4% to +76.7% | 4 | 4 | +35.6% | 4 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | +104.6% | +76.0% to +149.8% | 12 | 12 | +60.4% | 12 |
| latest print Q1 2009 (2009-04-24 to 2009-07-24) | 14 | +86.0% | +63.8% to +106.5% | 14 | 14 | +54.8% | 14 |
| latest print Q2 2009 (2009-07-28 to 2009-10-16) | 12 | +29.1% | +18.9% to +62.5% | 4 | 12 | +43.5% | 11 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +44.3% | +34.4% to +57.1% | 11 | 11 | +37.8% | 9 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +60.2% to +161.2%

## What the labels suggest (hypotheses only)

- **The CHEAP calls held on 68 of 102 dates; the RICH and FAIR calls on none of 3.** By year: 18 of 52 in 2008, 50 of 50 in 2009.
- **CHEAP from January to August 2008 did not hold (34 of 35 dates; 2008-06-27 held by beating SPY by 1 point).** At 13-19x the current-year EPS (FY07's guide or actual, then the
  FY2008 ranges), near a 2003-2007 median of 18x, CHEAP rested on the scenario upside of BASE +6% to +12%/yr (the dollar sales guides
  and Q4 2007's sales growth) and on signals that were still growing. The entries returned -32% to -10% over two years, up to 16 points behind SPY,
  with drawdowns of -54% to -63%. The sales guides and the latest quarters described a cycle at its top; the window (five years of
  2003-2007's rising earnings) had no downturn in it. The hypothesis: for a self-described cyclical, a short window built only of an
  expansion makes the median multiple and BASE both late-cycle readings.
- **The calls held from September 2008 on**, as the price fell under the window's lows: the Q3 2008 print onward (6.7-10x the FY2008
  guide) returned +63% to +106% over two years; every 2009 entry (8-14x) cleared the hurdle or beat SPY, +19% to +150%.
- **The three non-CHEAP dates (RICH 2009-09-18, FAIR 2009-12-04 and 2009-12-11) were wrong:** +24% to +41% over two years, each beating
  SPY. They came from BASE's -14% to -15%/yr on the 2009 sales guides against a recovering price, the same mechanism as OKE's 2009 RICH
  dates (a single-year sales guide carried forward as a two-year growth rate in a trough), and each had low robustness (1-4 of 8).
- **The scenario landing was BEAR for every date from 2008-01-04 to 2009-01-23 (56)** and BASE for the rest: BEAR's 0% cap (the only EPS decline
  in 2003-2007 was 2004's, -4.6%) understated a cyclical's trough.
- **The kind:** CYCLICAL then (the 10-Ks' Aerospace risk factor), DURABLE in today's profile, after the spin-offs. Label only.
- One stock and two years: "a window of only expansion years misprices a cyclical at the top" is a hypothesis to test on other
  cyclicals whose windows were cut short (the loss-year rule), not a rule.
