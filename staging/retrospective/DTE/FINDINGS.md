# DTE 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "DTE"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/DTE.json`, `retro/build_dte.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/dte/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock went from $43.00 on 2008-01-04 to $24.05 on 2009-03-06 (8.3x the FY2009 operating guide's midpoint) and ended 2009 at $43.59.
Every one of the 105 dates had a positive two-year total return (+7.5% to +116.3%) and 90 of them beat SPY: a regulated Michigan utility
fell less than the market in 2008 and recovered with it. Dates before August 2008 earned +7.5% to +27.5% over two years (none cleared the
15%/yr hurdle); from the Q2 2008 print on, 2-year returns were +17% to +116%, and every date of 2009 but two cleared the hurdle. Calls held on
93 of 105 dates: CHEAP 92 of 92, FAIR 1 of 3, RICH 0 of 10.

## Observations (hypotheses)

1. **The ten RICH and AVOID calls of 2008-01-04 to 2008-03-07 did not hold** (+7.5% to +24.7% over two years: none cleared the hurdle, but
   all ten beat SPY, and the check asks a RICH call to lag the benchmark too). Seven of them rest on FY06's GAAP $2.45 (16.9-18.1x), the year
   that carries synthetic fuel's reserves, impairments and partners' losses, because every 2007 range excluded synthetic fuel while it was
   still in continuing operations; the other three on FY08E $2.90 against a 14.0x median. The display-only 2007 range ($2.50-2.65, then "at
   least $2.70") gave the same class (0 classes in the sensitivity), so the miss is the multiple, not the anchor's basis. As in the AEP
   findings, a utility that "held" a RICH call against the hurdle still beat an index buyer.
2. **Every CHEAP call held, but the class turned CHEAP for a mechanical reason.** From the FY2007 10-K (2008-03-14) the window carries
   2003-2005 at the restated synthetic-fuel-free EPS ($1.53-1.63) against $27-45 prices, so its median rose from 14.0x to 16.3x and the
   stock read CHEAP at 13-15x on the same FY2008 guide that had read RICH a week earlier. Keeping 2003-2005 with synthetic fuel moves 49 of
   those classes to FAIR or RICH (the batch's deciding call, decided before any outcome and pointing the way that held). Hypothesis: a
   restatement that strips a subsidized business out of past years lowers the stock's own past EPS and raises its own past multiples, and
   so manufactures cheapness on the own-history scale; it should be tested where such a restatement did not coincide with a market trough.
3. **CHEAP calls before August 2008 held without clearing the hurdle** (CHEAP and ACCUMULATE or WATCHLIST, 2008-03-14 to 2008-07-25: +11.8%
   to +27.5%, all beat SPY), while **CHEAP and BUY from the Q2 2008 print** (BASE read Q2 2008's +33% reported revenue against the year-ago
   quarter restated without synthetic fuel) earned +17% to +69%, 12 of 22 clearing the hurdle. Revenue-driven BASE was noisy (it swung to
   -25% in Q2 2009) but the tier change came near the start of the drawdown, not at its end.
4. **The 2009 CHEAP calls were the batch's best** (28 BUY dates, 2009-01-02 to 2009-07-10: +37% to +116%, every one cleared the hurdle; 21
   ACCUMULATE dates to 2009-12-04: +33% to +68%). FY09E $2.90 (34 dates) cleared the hurdle on all 34. The guide was raised to $3.20-3.40 in
   October 2009 and the stock still read CHEAP at 11-13x.
5. **The three FAIR dates of December 2009** (13.0-13.5x on FY09E $3.30) earned +28.8% to +32.8%; one held. A 16.3x median inflated by the
   restated 2003-2005 years kept the stock near FAIR as it recovered; on a median without them those dates read RICH (the sensitivity), and
   would have been wrong.
6. **BEAR was never close.** BEAR sat at -55.0%/yr from 2008-03-14 (the 2002-2003 seam: 2002's $3.62 with synthetic fuel, 2003's $1.63
   without it), and no date landed on BEAR at two years (BASE 88, BULL 17); the 2008-2009 drawdowns were -35% to -48% from the 2008 dates.
   A seam that sets the worst year is not a stress case for the business.
7. Profile drift: today's profile reads DTE as DURABLE, risk 1 (a regulated Michigan utility); on these dates the filings gave DURABLE, risk 2
   and no theme. Nothing of it enters a model.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-03-07) | 10 | +12.8% | +7.5% to +24.7% | 0 | 10 | -17.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-03-14 to 2008-07-25) | 12 | +25.1% | +17.2% to +27.5% | 0 | 12 | -7.2% | 12 |
| class CHEAP, legacy tier WATCHLIST (2008-05-16 to 2008-07-11) | 8 | +16.4% | +11.8% to +22.3% | 0 | 8 | -8.2% | 8 |
| class CHEAP, legacy tier BUY (2008-08-01 to 2008-12-26) | 22 | +34.8% | +17.3% to +69.3% | 12 | 15 | +22.7% | 22 |
| FY07E $2.45 (2008-01-04 to 2008-02-15) | 7 | +10.6% | +7.5% to +13.1% | 0 | 7 | -20.2% | 0 |
| FY08E $2.90 (2008-02-22 to 2008-04-25) | 10 | +24.7% | +17.2% to +27.1% | 0 | 10 | -8.3% | 7 |
| FY08E $3.00 (2008-05-02 to 2008-12-26) | 35 | +24.6% | +11.8% to +69.3% | 12 | 28 | +3.7% | 35 |
| latest print Q3 2007 (2008-01-04 to 2008-02-15) | 7 | +10.6% | +7.5% to +13.1% | 0 | 7 | -20.2% | 0 |
| latest print Q4 2007 (2008-02-22 to 2008-04-25) | 10 | +24.7% | +17.2% to +27.1% | 0 | 10 | -8.3% | 7 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | +17.6% | +11.8% to +27.5% | 0 | 13 | -7.1% | 13 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +24.6% | +17.3% to +69.3% | 3 | 13 | +4.9% | 13 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +41.2% | +32.8% to +46.0% | 9 | 2 | +27.9% | 9 |
3y (52 dates with one): 12 of 52 cleared, 51 beat SPY; range +19.3% to +89.3%
1y range -33.8 32.7 excess 2y -20.9 39.4
drawdown -47.8 -35.5

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-10) | 28 | +79.5% | +37.0% to +116.3% | 28 | 20 | +54.8% | 28 |
| class CHEAP, legacy tier ACCUMULATE (2009-07-17 to 2009-12-04) | 21 | +50.6% | +33.1% to +67.8% | 21 | 21 | +36.6% | 21 |
| class FAIR, legacy tier WATCHLIST (2009-12-11 to 2009-12-24) | 2 | +32.8% | +28.8% to +32.8% | 1 | 2 | +11.7% | 1 |
| class FAIR, legacy tier ACCUMULATE (2009-12-18 to 2009-12-18) | 1 | +30.2% | +30.2% to +30.2% | 0 | 1 | +14.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2009-12-31 to 2009-12-31) | 1 | +35.2% | +35.2% to +35.2% | 1 | 1 | +13.6% | 1 |
| FY08E $3.00 (2009-01-02 to 2009-02-20) | 8 | +47.2% | +37.0% to +75.1% | 8 | 0 | +33.6% | 8 |
| FY09E $2.90 (2009-02-25 to 2009-10-16) | 34 | +73.2% | +46.9% to +116.3% | 34 | 34 | +50.2% | 34 |
| FY09E $3.30 (2009-10-23 to 2009-12-31) | 11 | +35.3% | +28.8% to +53.5% | 9 | 11 | +22.6% | 9 |
| latest print Q3 2008 (2009-01-02 to 2009-02-20) | 8 | +47.2% | +37.0% to +75.1% | 8 | 0 | +33.6% | 8 |
| latest print Q4 2008 (2009-02-25 to 2009-04-24) | 9 | +88.1% | +79.9% to +116.3% | 9 | 9 | +64.8% | 9 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +75.3% | +60.3% to +93.2% | 13 | 13 | +51.6% | 13 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +51.1% | +46.9% to +57.4% | 13 | 13 | +37.2% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +35.3% | +28.8% to +53.5% | 8 | 10 | +22.6% | 8 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +52.2% to +151.5%
1y range 6.9 96.1 excess 2y -13.1 42.5
drawdown -35.5 -9.2
landing {'BASE': 88, 'BULL': 17}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Regulated Michigan utility; data-center docke'}
