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

# AMD 2010-2013 (hindsight; hypotheses, never inputs)

Written after the 2010-2013 build, validation, README section and firewall were committed and pushed, from the 209 `outcome.json`
files (`findings_tables_1013.py 2010,2011,2012,2013`). Nothing here may feed a fact sheet, a builder or a rule; a rule change needs a
new method version and a full re-run (retro/README.md). The 2008-2009 sections above were not opened while this batch was built.

- **Every 2010-2013 date was CHEAP and BUY, and the call failed on almost every one.** The median two-year total return is -36.0%
  (-34.4% for 2010's dates, -46.7% for 2011's, -25.1% for 2012's, -36.0% for 2013's); 30 of 209 dates had a positive two-year return,
  4 cleared the 15%/yr hurdle (2012-11-02 to 2012-11-23, after the Q3 2012 print, at $1.86-2.10), none beat SPY over two
  years, and 204 of 209 landed nearest the BEAR scenario. Three years on, 23 of 2013's 53 dates cleared the hurdle (to +219%).
- **The anchor was the weakness the build already named.** To 2012-01-20 the class rested on FY05's $0.37, six years old, against a
  window of multiples on FY2004-FY2005's earnings; from the Q4 2011 print on FY11's $0.67, a year whose own listed items netted to $150M
  of benefits and which was followed by a $(1.60) loss. The one tested reading that removes FY2004-FY2005 from the window (54 classes
  to RICH, 2012-01-26 to 2013-07-12) would have turned the 2012 calls RICH; those dates returned a median -10.8% (the FY12E dates). A
  hypothesis only: an anchor whose successors are all excluded or losses may say more about the window than about the price.
- **Cheaper entries did better within each year after 2010** (Spearman of entry price with two-year return -0.93 in 2011, -0.97 in
  2012, -0.75 in 2013; -0.54 over the four years); the proxy composite and the adjusted gap carry little across the range (-0.18, -0.20).
- **Revenue guidance did not rescue the calls:** BASE followed the numeric guides from Q2 2011, and the dates after the large
  negative guides of late 2012 (Q4 2012 -35% to -29%, Q1 2013 -36% to -32%) were the best two-year entries of the range; the
  dates after the strong Q3 2013 guide (+29% to +37%) returned -34% median.
- **Profile drift:** today's profile calls AMD CYCLICAL (the AI and data-center ramp, the semiconductor cycle); every 2010-2013 model
  read DURABLE from the 10-Ks' industry-cycle sentence, label only.

Tables (`findings_tables_1013.py`):
### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | -34.4% | -75.2% to -3.7% | 0 | 0 | -20.1% | 0 |
| FY09E $0.37 (2010-01-08 to 2010-01-15) | 2 | -36.0% | -42.4% to -36.0% | 0 | 0 | -20.5% | 0 |
| FY10E $0.37 (2010-01-22 to 2010-12-31) | 50 | -33.1% | -75.2% to -3.7% | 0 | 0 | -20.1% | 0 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | -36.0% | -42.4% to -36.0% | 0 | 0 | -20.5% | 0 |
| latest print Q4 2009 (2010-01-22 to 2010-04-09) | 12 | -10.2% | -18.5% to -3.7% | 0 | 0 | -13.1% | 0 |
| latest print Q1 2010 (2010-04-16 to 2010-07-09) | 13 | -24.3% | -33.1% to -14.3% | 0 | 0 | -21.4% | 0 |
| latest print Q2 2010 (2010-07-16 to 2010-10-08) | 13 | -40.3% | -54.8% to -34.4% | 0 | 0 | -13.8% | 0 |
| latest print Q3 2010 (2010-10-15 to 2010-12-31) | 12 | -71.3% | -75.2% to -61.4% | 0 | 0 | -29.0% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -75.1% to -33.4%
1y range -36.7 17.6 excess 2y -98.4 -33.5
drawdown -80.3 -52.0

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | -46.5% | -74.0% to -18.4% | 0 | 0 | -51.0% | 0 |
| FY10E $0.37 (2011-01-07 to 2011-01-14) | 2 | -67.8% | -69.8% to -67.8% | 0 | 0 | -39.5% | 0 |
| FY11E $0.37 (2011-01-21 to 2011-12-30) | 50 | -44.8% | -74.0% to -18.4% | 0 | 0 | -51.5% | 0 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | -67.8% | -69.8% to -67.8% | 0 | 0 | -39.5% | 0 |
| latest print Q4 2010 (2011-01-21 to 2011-04-21) | 14 | -70.1% | -74.0% to -62.3% | 0 | 0 | -51.0% | 0 |
| latest print Q1 2011 (2011-04-26 to 2011-07-15) | 12 | -46.5% | -70.3% to -31.6% | 0 | 0 | -57.0% | 0 |
| latest print Q2 2011 (2011-07-22 to 2011-10-21) | 14 | -41.2% | -49.7% to -18.4% | 0 | 0 | -50.3% | 0 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | -34.5% | -44.1% to -28.7% | 0 | 0 | -40.4% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -60.3% to -28.6%
1y range -66.0 -4.1 excess 2y -94.9 -63.8
drawdown -80.3 -77.5

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | -23.9% | -53.0% to +42.1% | 4 | 0 | -33.4% | 4 |
| FY11E $0.37 (2012-01-06 to 2012-01-20) | 3 | -27.0% | -34.9% to -23.9% | 0 | 0 | -39.5% | 0 |
| FY12E $0.67 (2012-01-26 to 2012-12-28) | 49 | -10.8% | -53.0% to +42.1% | 4 | 0 | -22.1% | 4 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | -27.0% | -34.9% to -23.9% | 0 | 0 | -39.5% | 0 |
| latest print Q4 2011 (2012-01-26 to 2012-04-13) | 12 | -50.3% | -53.0% to -47.9% | 0 | 0 | -52.5% | 0 |
| latest print Q1 2012 (2012-04-20 to 2012-07-13) | 13 | -31.3% | -52.4% to -10.8% | 0 | 0 | -35.7% | 0 |
| latest print Q2 2012 (2012-07-20 to 2012-10-12) | 13 | +1.5% | -9.2% to +20.3% | 0 | 0 | -0.5% | 0 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +26.8% | -0.8% to +42.1% | 4 | 0 | +75.7% | 4 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -68.1% to +31.6%
1y range -70.9 88.2 excess 2y -92.4 -9.2
drawdown -77.5 -41.6

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-31) | 53 | -36.0% | -56.3% to +28.5% | 0 | 0 | -23.8% | 0 |
| FY12E $0.67 (2013-01-04 to 2013-01-18) | 3 | -1.5% | -2.8% to +3.1% | 0 | 0 | +41.1% | 0 |
| FY13E $0.67 (2013-01-24 to 2013-12-31) | 50 | -36.0% | -56.3% to +28.5% | 0 | 0 | -25.2% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | -1.5% | -2.8% to +3.1% | 0 | 0 | +41.1% | 0 |
| latest print Q4 2012 (2013-01-24 to 2013-04-12) | 12 | +14.1% | -12.2% to +28.5% | 0 | 0 | +36.3% | 0 |
| latest print Q1 2013 (2013-04-19 to 2013-07-12) | 13 | -40.4% | -54.6% to +4.5% | 0 | 0 | -21.0% | 0 |
| latest print Q2 2013 (2013-07-19 to 2013-10-11) | 13 | -49.7% | -56.3% to -42.7% | 0 | 0 | -27.3% | 0 |
| latest print Q3 2013 (2013-10-18 to 2013-12-31) | 12 | -34.3% | -45.0% to -22.8% | 0 | 0 | -32.7% | 0 |
3y (53 dates with one): 23 of 53 cleared, 24 beat SPY; range -32.5% to +219.3%
1y range -32.0 75.1 excess 2y -85.7 -14.7
drawdown -65.2 -47.0
landing {'BEAR': 204, 'BASE': 5}
