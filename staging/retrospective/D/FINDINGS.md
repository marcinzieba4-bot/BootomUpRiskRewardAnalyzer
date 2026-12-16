# D retrospective findings (hindsight)

Patterns seen in `outcome.json` for the D weekly dates: 105 from 2008-01-04 to 2009-12-31, all Dominion Resources, Inc. (NYSE: D). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (52e1ffd069, f0e7795274, d1e41b31b6), on 2026-12-16. The
one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`, from `data/business_profiles.json`: today
"SPECIAL", a company being acquired) was first seen there, after every model had been built, validated and committed. Every date has its
6-month, 1-, 2- and 3-year horizons (the last ends 2012-12-31). Total returns include the quarterly dividends ($3.52-3.80 a share over two
years). Yahoo's split factors all precede every built date, so every price is as traded. Medians of an even count take the upper middle
value (`statistics.median_high`). The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP
should clear the hurdle or beat the benchmark (SPY), FAIR should land within ±15pp of the benchmark, and RICH should miss the hurdle and lag
the benchmark. A year's table runs to the last date of the calendar year.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-10-03) | 26 | -1.3% | -10.3% to +16.1% | 0 | 26 | -19.2% | 0 |
| class RICH, legacy tier WATCHLIST (2008-01-25 to 2008-01-25) | 1 | +0.9% | +0.9% to +0.9% | 0 | 1 | -17.6% | 0 |
| class CHEAP, legacy tier BUY (2008-01-31 to 2008-12-26) | 24 | +23.4% | -6.0% to +43.2% | 4 | 15 | +11.1% | 17 |
| class CHEAP, legacy tier ACCUMULATE (2008-04-18 to 2008-04-18) | 1 | +0.9% | +0.9% to +0.9% | 0 | 1 | -19.5% | 1 |
| FY07E $2.58 (2008-01-04 to 2008-01-25) | 4 | -4.7% | -10.2% to +0.9% | 0 | 4 | -23.7% | 0 |
| FY08E $3.10 (2008-01-31 to 2008-04-25) | 13 | +3.7% | -6.0% to +8.9% | 0 | 13 | -17.8% | 13 |
| FY08E $2.56 (2008-05-02 to 2008-12-26) | 35 | +8.7% | -10.3% to +43.2% | 4 | 26 | -10.5% | 5 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -4.7% | -10.2% to +0.9% | 0 | 4 | -23.7% | 0 |
| latest print Q4 2007 (2008-01-31 to 2008-04-25) | 13 | +3.7% | -6.0% to +8.9% | 0 | 13 | -17.8% | 13 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -4.5% | -10.3% to +5.9% | 0 | 13 | -19.7% | 0 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +10.2% | +6.3% to +43.2% | 3 | 12 | -8.9% | 3 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +30.6% | +23.4% to +33.4% | 1 | 1 | +13.8% | 2 |

- **The RICH calls all failed** (27 dates: the 4 of January 2008 on FY06's $2.58, the 23 of 2008-05-02 to 2008-10-03 on FY07's $2.56):
  -10.3% to +16.1% over two years, none over the hurdle, but every one ahead of SPY (+3.8pp to +24.6pp) as the market fell further, and all
  27 ahead of SPY over three years too (+0.4% to +32.0%). The 23 of May-October 2008 rest on the Peoples and Hope reading (the operating
  ranges unused, so FY07's $2.56 stood for FY2008): read as published, the README's sensitivity turns them CHEAP (12) or FAIR (11). That the
  reading's RICH calls lagged nothing is a hypothesis about the reading's cost, never an input: changing it would be a new rule and a full
  re-run, with the reason recorded.
- **The CHEAP calls of February-April 2008 held on all 13 dates** (FY08E $3.10, the operating range): -6.0% to +8.9%, none over the hurdle,
  every one 10.8-17.2pp ahead of SPY; the 12 CHEAP dates of October-December 2008 returned +23.4% to +43.2% (4 over the hurdle), 3 ahead of
  SPY, with a 26-28% drawdown inside the two years.
- Over three years 10 of the 52 dates of 2008 cleared the hurdle (range +0.4% to +68.3%) and 51 beat SPY.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +55.6% | +26.7% to +74.9% | 51 | 38 | +33.3% | 51 |
| FY08E $2.56 (2009-01-02 to 2009-01-23) | 4 | +34.1% | +26.7% to +34.6% | 3 | 0 | +19.1% | 3 |
| FY09E $3.16 (2009-01-30 to 2009-12-31) | 49 | +56.1% | +27.8% to +74.9% | 48 | 38 | +33.7% | 48 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +34.1% | +26.7% to +34.6% | 3 | 0 | +19.1% | 3 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +58.8% | +27.8% to +74.9% | 12 | 2 | +40.0% | 12 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +58.7% | +52.6% to +69.2% | 13 | 13 | +35.5% | 13 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +56.1% | +51.0% to +62.8% | 13 | 13 | +33.3% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +46.2% | +39.2% to +61.7% | 10 | 10 | +28.3% | 10 |

- **The CHEAP calls of 2009 held on 51 of 53 dates** (every 2009 date, FY09E at FY08's $3.16 from 2009-01-30): +26.7% to +74.9% over two
  years, 51 over the hurdle (the two misses, 2009-01-02 and 2009-02-06, at +26.7% and +27.8%), 38 ahead of SPY; the 15 that lagged SPY are
  the dates of January to early April 2009, entered before the market's March 2009 low (-1.0pp to -28.2pp). Over three years 47 of 53 cleared
  the hurdle (+46.4% to +99.7%) and 44 beat SPY.
- The 2009 prices sat under the EPP floor on every date but the last and under the BEAR scenario's price on 15 dates: the hindsight
  returns from those dates (+51.3% to +74.9% for the BEAR-price dates) are the batch's best, a label on the floor's reading, not an input.

Scenario landing over two years (the price against the model's four scenario prices): BASE 61, BULL 36, BEAR 8.

What this batch does not show: one utility over one cycle. The RICH calls failed only against SPY's 2008-2009 fall (none cleared the
hurdle), and the deciding call that made most of them is a basis reading the README records with its size; a test of it needs other
tickers and other years, never this archive.
