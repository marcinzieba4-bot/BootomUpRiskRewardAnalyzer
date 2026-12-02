# AMD retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 AMD weekly dates from 2008-01-04 to 2009-12-31, all Advanced Micro Devices, Inc. (NYSE:
AMD). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (3e7bf41); the outcomes were
computed on 2026-12-02 and every date has its 6-month, 1-, 2- and 3-year horizons. No split falls in any horizon and AMD paid no
dividend, so total returns are price returns. Medians of an even count take the upper middle value (`statistics.median_high`). The
15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat
the benchmark (SPY). Tables from `retro/generators/amd/findings_tables.py 2008,2009`.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | +46.2% | -3.3% to +310.4% | 33 | 53 | +22.2% | 53 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | +55.2% | +46.2% to +55.2% | 2 | 2 | -26.6% | 2 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | +25.0% | -0.2% to +54.7% | 6 | 13 | -20.3% | 13 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +26.3% | +8.0% to +61.1% | 6 | 13 | +0.1% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | +32.6% | -3.3% to +85.0% | 7 | 13 | +46.8% | 13 |
| latest print Q3 2008 (2008-10-17 to 2008-12-31) | 12 | +253.9% | +69.1% to +310.4% | 12 | 12 | +250.8% | 12 |

- **CHEAP held on all 53 dates; 33 cleared the hurdle, all 53 beat SPY.** Every 2008 entry sat through a drawdown of 45-78% (the
  low $1.80 on 2008-11-25) and still beat SPY over two years by 9.0 to 253.5 points. The entries of the first nine months ($3.81-8.00)
  returned -3.3% to +85.0% (20 cleared the hurdle); the twelve from the Q3 2008 print ($1.82-4.21) returned +69.1% to +310.4%. Over
  three years 49 beat SPY but only 13 cleared the three-year hurdle (range -1.4% to +197.8%).
- **The anchor was small, old and, as it turned out, near the next year's earnings.** Every model carried FY05's $0.40 (then $0.37);
  FY2006-FY2008 were losses. FY2009, released after the series on 2010-01-21, came in at $0.45 a diluted share, with the Intel
  settlement in its fourth quarter ($1.52 for the quarter). So the 45-55x window median was a multiple of 2004-2005 earnings of about the
  size 2009 delivered, and the floor ($10.80-14.06) was reached by no 2008 date's two-year price ($9.68-9.91 at the end of 2009 was the
  high).
- **The ranks ran through the price.** Across the 53 dates the entry price ranks the two-year return at Spearman -0.79 and the return to
  the m12-24 average price at -0.94 (the EPP gap the same); Ratio B at -0.32 and +0.08, the adjusted gap at -0.08 and +0.32, the proxy
  composite at -0.14 and +0.35: no reading beyond the price.

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +87.0% | -45.4% to +352.2% | 35 | 37 | +101.6% | 37 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +258.1% | +228.3% to +258.1% | 2 | 2 | +245.2% | 2 |
| latest print Q4 2008 (2009-01-23 to 2009-04-17) | 13 | +242.1% | +125.9% to +352.2% | 13 | 13 | +226.8% | 13 |
| latest print Q1 2009 (2009-04-23 to 2009-07-17) | 13 | +90.6% | +60.7% to +146.7% | 13 | 13 | +99.3% | 13 |
| latest print Q2 2009 (2009-07-23 to 2009-10-09) | 12 | +45.2% | -19.6% to +115.9% | 7 | 8 | +72.0% | 8 |
| latest print Q3 2009 (2009-10-16 to 2009-12-31) | 12 | -21.3% | -45.4% to +29.1% | 0 | 1 | +7.8% | 1 |

- **CHEAP held on 37 of 52: every date to 2009-09-04 and 2009-09-18, none of the 15 from 2009-09-11 on but that one.** The 35 entries to
  2009-09-04 ($2.03-4.63) returned +39.5% to +352.2% over two years and all cleared the hurdle; the 15 that missed ($5.04-9.91, 2009-09-11 and 2009-09-25 to
  2009-12-31) returned -45.4% to +14.8% and lagged SPY, their horizons ending in the 2011 fall. Over three years the 2009 dates returned
  -76.4% to +265.5% (19 beat SPY, 20 cleared the hurdle).
- **The class carried no timing; the price did.** CHEAP and BUY at $2.03 and at $9.91, robust 8 of 8 on every date, because the anchor
  and its window barely moved. The entry price ranks the two-year return at -0.95 and the m12-24 average at -1.00, Ratio B at -0.93 and
  -0.98 (right, and strong within one anchor), the adjusted gap at -0.19 and -0.14 and the proxy composite at -0.46 and -0.42 (the wrong
  sign: 1.60 on Q4 2008, the trough quarter, then 2.15-2.45 as the price recovered).

## Across 2008-2009

- **One price state for two years; the outcome followed the entry point.** CHEAP and BUY on all 105 dates, while the two-year return ran
  from -45.4% to +352.2%. The call held on 90 of 105; the 15 misses are 15 of the last 17 dates, after the price had more than quadrupled
  from its low. Across the 105 the entry price ranks the two-year return at Spearman -0.90 and the m12-24 average at -0.98; the
  two-year price landed nearest BEAR on 65 dates and BASE on 40, never BULL.
- **The one call that moves classes moved the right dates in hindsight.** Keeping FY2000's $2.95 (FY2003 a gap only) turns 30 dates of
  2009-04-09 to 2009-12-31 FAIR or RICH, which includes all 15 misses; it was decided against by the MU FY2003 rule before any outcome,
  and this result must not reopen it.
- Hypotheses only, to test on other tickers and periods and never to fold into AMD's method or fact sheet: (1) for a company whose recent
  years are all losses, the rules anchor on the last profitable year, and a window built on those years reads every recovery price as
  cheap; the call then adds nothing to the entry price; (2) the proxy composite pointed the wrong way at the trough (lowest on Q4 2008,
  the best entry window), as for MU in 2009.
