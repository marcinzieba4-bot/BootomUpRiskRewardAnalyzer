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

# AMD 2014-2017 (hindsight; hypotheses, never inputs)

Written after the 2014-2017 build, validation outputs, README section and firewall result were committed and pushed (20c675c8), from
the 208 `outcome.json` files computed on 2026-12-02 (`findings_tables_1013.py 2014,2015,2016,2017`; every date has its 2- and 3-year
horizons; no split or dividend, so total returns are price returns). Nothing here may feed a fact sheet, a builder or a rule; a rule
change needs a new method version and a full re-run (retro/README.md). The 2008-2013 sections above were not opened while this batch was
built.

- **The class followed the price against one fixed anchor, and the stock's recovery made every class look early.** FY11's $0.67 anchored
  all 208 dates. CHEAP on 137 dates (2014 to mid-2016, and the 10 after the Q3 2017 print): median two-year total return +291.5%, call
  held on 115 (the 22 misses are 2014's first five months, two-year returns -51.4% to +24.4% into the 2015-2016 trough). FAIR on 9 and
  RICH on 62 (mid-2016 to October 2017): median +220.8% and +137.2%, the worst +46.2%, so not one of those 71 calls held; 189 of 208
  dates had a positive two-year return (median +206.5%), and all 208 cleared the 15%/yr hurdle over three years (2014's three-year
  range +134.9% to +431.7%).
- **The calls that move classes, read in hindsight (never to reopen them):** FY2014 at the non-GAAP $0.06 would have turned 92 dates of
  2015-2017 RICH, including all of 2015 (median two-year +410.8%); the five-year window would have turned 14 RICH dates of 2016-2017
  CHEAP; the signals at BEAR would have turned 21 CHEAP dates RICH. The decided readings were made by the rules before any outcome.
- **Within the range the price itself ranked returns better than the model:** Spearman of entry price with the two-year return -0.63
  (-0.54 with the m12-24 average), Ratio B -0.34, the proxy composite -0.68 (the wrong sign again: high in 2017, after the run-up). In
  2016-2017 the adjusted gap ranked +0.68 to +0.88 (RICH dates did worse than CHEAP ones, but still rose).
- **Profile drift:** today's profile calls AMD CYCLICAL (the AI and data-center ramp, the semiconductor cycle); every 2014-2017 model
  read DURABLE from the 10-Ks' industry-cycle sentence, label only.
- Hypotheses only, to test elsewhere and never to fold into AMD's method: (1) a loss-making company's last profitable year, held as the
  anchor for six years, turns the class into a pure price threshold ($5-7 here); (2) a turnaround's recovery (new products, debt cut,
  equity raised) is invisible to a method that needs a full profitable year, so RICH calls on a recovering stock can be systematically
  early.

Tables (`findings_tables_1013.py 2014,2015,2016,2017`):

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-10 to 2014-12-26) | 51 | +19.6% | -51.4% to +337.0% | 24 | 29 | -34.1% | 29 |
| FY13E $0.67 (2014-01-10 to 2014-01-17) | 2 | -48.7% | -51.4% to -48.7% | 0 | 0 | -44.2% | 0 |
| FY14E $0.67 (2014-01-23 to 2014-12-26) | 49 | +24.4% | -50.4% to +337.0% | 24 | 29 | -32.8% | 29 |
| latest print Q3 2013 (2014-01-10 to 2014-01-17) | 2 | -48.7% | -51.4% to -48.7% | 0 | 0 | -44.2% | 0 |
| latest print Q4 2013 (2014-01-23 to 2014-04-17) | 13 | -35.9% | -50.4% to -24.4% | 0 | 0 | -40.1% | 0 |
| latest print Q1 2014 (2014-04-22 to 2014-07-11) | 12 | +10.1% | -9.2% to +24.4% | 0 | 5 | -41.0% | 5 |
| latest print Q2 2014 (2014-07-18 to 2014-10-10) | 13 | +75.6% | +43.9% to +151.5% | 13 | 13 | -21.2% | 13 |
| latest print Q3 2014 (2014-10-17 to 2014-12-26) | 11 | +216.5% | +145.2% to +337.0% | 11 | 11 | +62.5% | 11 |
3y (51 dates with one): 51 of 51 cleared, 51 beat SPY; range +134.9% to +431.7%
1y range -58.1 10.2 excess 2y -58.1 324.5
drawdown -65.2 -51.1

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2015-01-02 to 2015-12-31) | 53 | +410.8% | +258.2% to +747.9% | 53 | 53 | +309.4% | 53 |
| FY14E $0.67 (2015-01-02 to 2015-01-16) | 3 | +336.9% | +324.7% to +342.7% | 3 | 3 | +106.5% | 3 |
| FY15E $0.67 (2015-01-22 to 2015-12-31) | 50 | +414.3% | +258.2% to +747.9% | 50 | 50 | +332.5% | 50 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +336.9% | +324.7% to +342.7% | 3 | 3 | +106.5% | 3 |
| latest print Q4 2014 (2015-01-22 to 2015-04-10) | 12 | +374.6% | +294.7% to +440.9% | 12 | 12 | +138.9% | 12 |
| latest print Q1 2015 (2015-04-17 to 2015-07-10) | 13 | +393.3% | +334.6% to +604.6% | 13 | 13 | +291.9% | 13 |
| latest print Q2 2015 (2015-07-17 to 2015-10-09) | 13 | +594.5% | +524.4% to +747.9% | 13 | 13 | +497.8% | 13 |
| latest print Q3 2015 (2015-10-16 to 2015-12-31) | 12 | +410.8% | +258.2% to +635.1% | 12 | 12 | +445.5% | 12 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +254.3% to +1804.7%
1y range -41.9 338.1 excess 2y 222.7 724.9
drawdown -51.1 -37.3

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-06-10) | 22 | +291.5% | +150.4% to +538.3% | 22 | 22 | +346.9% | 22 |
| class CHEAP, legacy tier ACCUMULATE (2016-05-27 to 2016-05-27) | 1 | +194.3% | +194.3% to +194.3% | 1 | 1 | +161.8% | 1 |
| class RICH, legacy tier WATCHLIST (2016-06-17 to 2016-08-12) | 3 | +183.2% | +176.1% to +210.6% | 3 | 3 | +89.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2016-06-24 to 2016-09-09) | 3 | +223.8% | +182.5% to +364.1% | 3 | 3 | +130.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2016-07-01 to 2016-09-23) | 6 | +220.8% | +179.7% to +440.8% | 6 | 6 | +141.7% | 0 |
| class RICH, legacy tier AVOID (2016-08-19 to 2016-12-30) | 17 | +159.4% | +46.2% to +347.0% | 17 | 17 | +86.3% | 0 |
| FY15E $0.67 (2016-01-08 to 2016-01-15) | 2 | +492.1% | +473.8% to +492.1% | 2 | 2 | +512.6% | 2 |
| FY16E $0.67 (2016-01-21 to 2016-12-30) | 50 | +225.6% | +46.2% to +538.3% | 50 | 50 | +141.7% | 21 |
| latest print Q3 2015 (2016-01-08 to 2016-01-15) | 2 | +492.1% | +473.8% to +492.1% | 2 | 2 | +512.6% | 2 |
| latest print Q4 2015 (2016-01-21 to 2016-04-15) | 13 | +398.3% | +250.7% to +538.3% | 13 | 13 | +423.6% | 13 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | +216.5% | +150.4% to +253.0% | 13 | 13 | +181.2% | 8 |
| latest print Q2 2016 (2016-07-22 to 2016-10-14) | 13 | +235.2% | +159.4% to +440.8% | 13 | 13 | +113.0% | 0 |
| latest print Q3 2016 (2016-10-21 to 2016-12-30) | 11 | +137.2% | +46.2% to +262.9% | 11 | 11 | +86.3% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +276.5% to +1153.9%
1y range -9.3 642.1 excess 2y 35.2 491.1
drawdown -49.1 -34.9

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-10-20) | 42 | +125.3% | +58.2% to +179.6% | 42 | 42 | +80.7% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2017-10-26 to 2017-11-24) | 3 | +238.8% | +172.4% to +244.0% | 3 | 3 | +140.6% | 3 |
| class CHEAP, legacy tier BUY (2017-11-03 to 2017-12-29) | 7 | +298.7% | +213.8% to +349.2% | 7 | 7 | +178.1% | 7 |
| FY16E $0.67 (2017-01-06 to 2017-01-27) | 4 | +105.5% | +67.8% to +113.0% | 4 | 4 | +66.5% | 0 |
| FY17E $0.67 (2017-02-02 to 2017-12-29) | 48 | +138.6% | +58.2% to +349.2% | 48 | 48 | +94.4% | 10 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +105.5% | +67.8% to +113.0% | 4 | 4 | +66.5% | 0 |
| latest print Q4 2016 (2017-02-02 to 2017-04-28) | 13 | +81.7% | +58.2% to +126.2% | 13 | 13 | +43.0% | 0 |
| latest print Q1 2017 (2017-05-03 to 2017-07-21) | 12 | +143.3% | +105.4% to +171.6% | 12 | 12 | +94.4% | 0 |
| latest print Q2 2017 (2017-07-27 to 2017-10-20) | 13 | +137.7% | +109.2% to +179.6% | 13 | 13 | +98.1% | 0 |
| latest print Q3 2017 (2017-10-26 to 2017-12-29) | 10 | +264.9% | +172.4% to +349.2% | 10 | 10 | +161.8% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +210.5% to +843.8%
1y range -30.9 161.3 excess 2y 38.6 324.2
drawdown -49.1 -49.1
landing {'BEAR': 37, 'BASE': 39, 'BULL': 16, 'XBULL': 116}

# AMD 2018-2021 (hindsight; hypotheses, never inputs)

Computed after the build, validation outputs, README section ("AMD 2018-2021") and firewall result were committed and pushed, from the
209 `outcome.json` files (`retro_tool.py outcome`, run serially; the price caches parse after the runs). Tables from
`retro/generators/amd/findings_tables_1013.py 2018,2019,2020,2021`. Nothing here feeds a fact sheet, a builder or a rule; changing a rule
because of it would need a new method version and a full re-run, with the reason recorded.

What the labels say (hypotheses):
- **RICH on a tiny anchor was wrong for 2018-2019 and the first half of 2020.** The 88 RICH dates of 2018-2019 (FY17's $0.04, then
  FY18's $0.32) returned +138% to +451% over two years, every one clearing the 15%/yr hurdle and beating SPY, and the 30 RICH dates of
  2020 to the Q2 2020 print (FY19's $0.30) +27% to +209% (29 cleared); the RICH call held on none of the 118. The rollover rule prices a
  turnaround on its last full year, and AMD's earnings then rose more than sixfold (FY2020 $2.06): the method has no way to see that
  from a four-cent year, and the window's median (250x on the same four cents, then 31-80x) did not stop the class reading the stock as
  dear.
- **RICH held from the Q2 2020 print** (all 26 dates from 2020-07-30 to 2021-01-22): two-year returns of -33% to +24%, none clearing the
  hurdle, as the price had already run to $75-96.
- **The early-2018 CHEAP dates** (7, on FY11's $0.67 and then on FY17's $0.04 near $10) returned +300% to +470%; the call held on all 7.
- **2021 on FY20's $2.06 (kept with its tax benefit):** CHEAP 22 dates, median two-year return +20.9% (-13.8% to +58.6%), 6 cleared
  the hurdle, 17 beat SPY, the call held on 17; FAIR 27 dates, median -2.3%, none cleared the hurdle. Excluding FY2020 (the batch's
  largest call) would have made these 49 dates RICH; with hindsight that reading would have held on the later 2021 dates but not on the
  spring 2021 CHEAP dates that cleared. Neither reading is supported or refuted strongly by one year of one stock.
- Across the four years the entry price correlates -0.92 (Pearson) with the two-year return: the cheaper the stock in dollars, the
  better, while the method's class barely tracked it (the anchor moved, not the business's run rate).
- Scenario landings at two years: XBULL 141, BEAR 35, BULL 19, BASE 14. The profile label drifted from DURABLE then to CYCLICAL in the
  2026 review (label only).


## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2018-01-05 to 2018-01-12) | 2 | +309.1% | +300.7% to +309.1% | 2 | 2 | +156.1% | 2 |
| class CHEAP, legacy tier WATCHLIST (2018-01-19 to 2018-01-19) | 1 | +304.5% | +304.5% to +304.5% | 1 | 1 | +149.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2018-01-26 to 2018-01-26) | 1 | +288.8% | +288.8% to +288.8% | 1 | 1 | +146.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2018-02-01 to 2018-02-01) | 1 | +254.7% | +254.7% to +254.7% | 1 | 1 | +144.4% | 0 |
| class FAIR, legacy tier BUY (2018-02-09 to 2018-03-23) | 7 | +301.9% | +237.5% to +367.9% | 7 | 7 | +192.4% | 0 |
| class CHEAP, legacy tier BUY (2018-03-29 to 2018-04-20) | 4 | +413.0% | +363.5% to +470.3% | 4 | 4 | +273.8% | 4 |
| class RICH, legacy tier ACCUMULATE (2018-04-27 to 2018-05-04) | 2 | +408.5% | +366.0% to +408.5% | 2 | 2 | +241.1% | 0 |
| class RICH, legacy tier WATCHLIST (2018-05-11 to 2018-05-25) | 3 | +319.9% | +307.5% to +366.4% | 3 | 3 | +203.3% | 0 |
| class RICH, legacy tier AVOID (2018-06-01 to 2018-12-28) | 31 | +248.2% | +138.1% to +450.7% | 31 | 31 | +163.1% | 0 |
| FY17E $0.67 (2018-01-05 to 2018-01-26) | 4 | +304.5% | +288.8% to +309.1% | 4 | 4 | +154.5% | 3 |
| FY18E $0.04 (2018-02-01 to 2018-12-28) | 48 | +301.9% | +138.1% to +470.3% | 48 | 48 | +183.5% | 4 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +304.5% | +288.8% to +309.1% | 4 | 4 | +154.5% | 3 |
| latest print Q4 2017 (2018-02-01 to 2018-04-20) | 12 | +341.4% | +237.5% to +470.3% | 12 | 12 | +208.7% | 4 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +248.2% | +226.4% to +408.5% | 13 | 13 | +180.4% | 0 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | +239.9% | +138.1% to +331.5% | 13 | 13 | +100.0% | 0 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | +366.4% | +269.3% to +450.7% | 10 | 10 | +218.5% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +223.1% to +759.4%
1y range -7.0 201.6 excess 2y 117.9 460.5
drawdown -49.1 -34.3

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 51 | +241.5% | +151.0% to +385.8% | 51 | 51 | +178.9% | 0 |
| class RICH, legacy tier WATCHLIST (2019-10-31 to 2019-10-31) | 1 | +254.3% | +254.3% to +254.3% | 1 | 1 | +169.6% | 0 |
| FY18E $0.04 (2019-01-04 to 2019-01-25) | 4 | +379.8% | +324.7% to +385.8% | 4 | 4 | +229.4% | 0 |
| FY19E $0.32 (2019-01-31 to 2019-12-27) | 48 | +237.9% | +151.0% to +313.8% | 48 | 48 | +177.4% | 0 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +379.8% | +324.7% to +385.8% | 4 | 4 | +229.4% | 0 |
| latest print Q4 2018 (2019-01-31 to 2019-04-26) | 13 | +236.0% | +181.0% to +296.8% | 13 | 13 | +191.8% | 0 |
| latest print Q1 2019 (2019-05-02 to 2019-07-26) | 13 | +173.4% | +151.0% to +200.6% | 13 | 13 | +168.4% | 0 |
| latest print Q2 2019 (2019-08-01 to 2019-10-25) | 13 | +254.0% | +214.7% to +276.6% | 13 | 13 | +185.3% | 0 |
| latest print Q3 2019 (2019-10-31 to 2019-12-27) | 9 | +254.3% | +207.6% to +313.8% | 9 | 9 | +143.8% | 0 |
3y (52 dates with one): 50 of 52 cleared, 52 beat SPY; range +37.0% to +660.1%
1y range 47.0 183.7 excess 2y 100.3 335.2
drawdown -34.3 -34.3

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 53 | +47.4% | -32.7% to +209.1% | 29 | 30 | +96.5% | 23 |
| FY19E $0.32 (2020-01-03 to 2020-01-24) | 4 | +174.0% | +131.4% to +209.1% | 4 | 4 | +108.5% | 0 |
| FY20E $0.3 (2020-01-30 to 2020-12-31) | 49 | +40.8% | -32.7% to +186.4% | 25 | 26 | +90.1% | 23 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +174.0% | +131.4% to +209.1% | 4 | 4 | +108.5% | 0 |
| latest print Q4 2019 (2020-01-30 to 2020-04-24) | 13 | +123.1% | +56.9% to +186.4% | 13 | 13 | +119.8% | 0 |
| latest print Q1 2020 (2020-04-30 to 2020-07-24) | 13 | +69.5% | +26.9% to +100.2% | 12 | 13 | +107.8% | 0 |
| latest print Q2 2020 (2020-07-30 to 2020-10-23) | 13 | +2.1% | -32.7% to +24.0% | 0 | 0 | +32.8% | 13 |
| latest print Q3 2020 (2020-10-28 to 2020-12-31) | 10 | -20.3% | -31.8% to -11.1% | 0 | 0 | +12.6% | 10 |
3y (53 dates with one): 26 of 53 cleared, 38 beat SPY; range +19.9% to +144.4%
1y range 24.9 99.6 excess 2y -41.5 157.4
drawdown -65.4 -34.3

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-01-22) | 3 | -24.5% | -32.4% to -19.5% | 0 | 0 | -5.4% | 3 |
| class CHEAP, legacy tier BUY (2021-01-28 to 2021-07-16) | 22 | +20.9% | -13.8% to +58.6% | 6 | 17 | +0.3% | 17 |
| class FAIR, legacy tier BUY (2021-02-12 to 2021-12-31) | 25 | -2.3% | -20.4% to +24.5% | 0 | 6 | -20.1% | 20 |
| class FAIR, legacy tier ACCUMULATE (2021-11-19 to 2021-11-26) | 2 | -21.0% | -22.4% to -21.0% | 0 | 0 | -37.4% | 0 |
| FY20E $0.3 (2021-01-08 to 2021-01-22) | 3 | -24.5% | -32.4% to -19.5% | 0 | 0 | -5.4% | 3 |
| FY21E $2.06 (2021-01-28 to 2021-12-31) | 49 | +2.0% | -22.4% to +58.6% | 6 | 23 | -9.3% | 37 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | -24.5% | -32.4% to -19.5% | 0 | 0 | -5.4% | 3 |
| latest print Q4 2020 (2021-01-28 to 2021-04-23) | 13 | +3.8% | -13.8% to +26.5% | 0 | 7 | -1.1% | 7 |
| latest print Q1 2021 (2021-04-29 to 2021-07-23) | 13 | +28.5% | +6.5% to +58.6% | 6 | 13 | -0.5% | 11 |
| latest print Q2 2021 (2021-07-29 to 2021-10-22) | 13 | -0.4% | -15.0% to +9.7% | 0 | 3 | -16.7% | 13 |
| latest print Q3 2021 (2021-10-28 to 2021-12-31) | 10 | -15.7% | -22.4% to +2.4% | 0 | 0 | -30.4% | 6 |
3y (52 dates with one): 31 of 52 cleared, 40 beat SPY; range -14.9% to +161.2%
1y range -55.9 55.2 excess 2y -37.3 55.7
drawdown -65.4 -62.8
landing {'XBULL': 141, 'BULL': 19, 'BEAR': 35, 'BASE': 14}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "CYCLICAL", "reviewed": "2026-09-22", "risk": 2, "why": "AMD: AI/data-center GPU ramp; semis cycle an'}

# AMD 2022-2026 (hindsight; hypotheses, never inputs)

Computed after the build, validation outputs, README section ("AMD 2022-2026") and firewall result were committed and pushed, from the
256 `outcome.json` files (`retro_tool.py outcome`, run serially on 2026-12-02; the price caches parse after the runs). Two-year horizons
exist for the 152 dates to 2024-11-29, one-year horizons to 2025-11-28; the 2026 dates have none yet. Tables from
`retro/generators/amd/findings_tables_1013.py 2022,2023,2024`. Nothing here feeds a fact sheet, a builder or a rule; changing a rule
because of it would need a new method version and a full re-run, with the reason recorded.

What the labels say (hypotheses):
- **CHEAP on FY21's $2.57 held through the 2022 drawdown.** The 50 CHEAP dates of 2022 (and the 4 of January 2023) returned a median
  +84% over two years (+27.5% to +195.4%); 53 of 54 cleared the 15%/yr hurdle and beat SPY, though the one-year returns ran from -51.5%
  and the drawdowns within two years reached -59%. The method bought a falling stock on the last full year's earnings, and it worked
  because the earnings power had not gone away, only the GAAP figure had (the Xilinx amortization).
- **RICH on FY22's $0.84 and FY23's $0.53 was mostly wrong.** Of the 48 RICH dates of 2023, 27 cleared the hurdle (median +42.7%); of the
  48 RICH dates of 2024 with a two-year horizon, 39 cleared it (median +205%), and every 2025 RICH date returned +75% to +366% over one
  year. The call held on 21 of the 2023 dates (mostly the first half, before the 2023-2024 rally) and 9 of 2024. This is the batch's
  largest call measured before any outcome: the non-GAAP reading (which also removes the recurring Xilinx amortization) would have
  moved 106 classes, mostly RICH to CHEAP or FAIR, and with hindsight would have been right on most of them. It stays a hypothesis: the
  AVGO/PFE/V rule that keeps recurring amortization in EPS is frozen, and one acquirer's ramp does not justify changing it.
- **The April 2025 CHEAP and spring 2025 FAIR dates** (11) returned +89% to +348% over one year, all beating SPY.
- Across 2022-2024 the entry price correlates negatively with the two-year return in 2022 (-0.86, Spearman) and 2024 (-0.61), not in
  2023 (+0.07).
- Scenario landings at two years (152 dates): BULL 96, BASE 41, BEAR 15. The profile label drifted from DURABLE then to CYCLICAL in the
  2026 review (label only).

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2022-01-07 to 2022-01-14) | 2 | +7.1% | +5.0% to +7.1% | 0 | 2 | -21.1% | 2 |
| class CHEAP, legacy tier BUY (2022-01-21 to 2022-12-30) | 50 | +84.0% | +27.5% to +195.4% | 49 | 49 | +60.0% | 49 |
| FY21E $2.06 (2022-01-07 to 2022-01-28) | 4 | +46.6% | +5.0% to +68.4% | 2 | 4 | -9.7% | 4 |
| FY22E $2.57 (2022-02-03 to 2022-12-30) | 48 | +85.1% | +27.5% to +195.4% | 47 | 47 | +60.9% | 47 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +46.6% | +5.0% to +68.4% | 2 | 4 | -9.7% | 4 |
| latest print Q4 2021 (2022-02-03 to 2022-04-29) | 13 | +68.2% | +45.8% to +90.2% | 13 | 13 | +9.4% | 13 |
| latest print Q1 2022 (2022-05-05 to 2022-07-29) | 13 | +76.9% | +47.9% to +125.2% | 13 | 13 | +52.5% | 13 |
| latest print Q2 2022 (2022-08-04 to 2022-10-28) | 13 | +98.8% | +27.5% to +195.4% | 12 | 12 | +94.5% | 12 |
| latest print Q3 2022 (2022-11-03 to 2022-12-30) | 9 | +90.8% | +87.8% to +136.0% | 9 | 9 | +131.3% | 9 |
3y (52 dates with one): 29 of 52 cleared, 27 beat SPY; range -22.6% to +332.0%
1y range -51.5 127.6 excess 2y -4.4 132.3
drawdown -59.3 -39.1

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-01-27) | 4 | +73.3% | +52.5% to +102.5% | 4 | 4 | +123.3% | 4 |
| class RICH, legacy tier AVOID (2023-02-02 to 2023-12-29) | 43 | +46.3% | -13.2% to +169.3% | 24 | 20 | +23.1% | 19 |
| class RICH, legacy tier WATCHLIST (2023-02-10 to 2023-03-10) | 5 | +35.6% | +16.9% to +44.1% | 3 | 0 | +87.9% | 2 |
| FY22E $2.57 (2023-01-06 to 2023-01-27) | 4 | +73.3% | +52.5% to +102.5% | 4 | 4 | +123.3% | 4 |
| FY23E $0.84 (2023-02-02 to 2023-12-29) | 48 | +42.7% | -13.2% to +169.3% | 27 | 20 | +26.5% | 21 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +73.3% | +52.5% to +102.5% | 4 | 4 | +123.3% | 4 |
| latest print Q4 2022 (2023-02-02 to 2023-04-28) | 13 | +16.2% | -7.3% to +44.1% | 3 | 0 | +56.1% | 10 |
| latest print Q1 2023 (2023-05-04 to 2023-07-28) | 13 | +14.1% | -13.2% to +53.7% | 2 | 1 | +13.7% | 11 |
| latest print Q2 2023 (2023-08-03 to 2023-10-27) | 13 | +60.2% | +42.7% to +169.3% | 13 | 11 | +26.6% | 0 |
| latest print Q3 2023 (2023-11-02 to 2023-12-29) | 9 | +75.8% | +46.3% to +137.5% | 9 | 8 | +17.8% | 0 |
3y (48 dates with one): 48 of 52 cleared, 48 beat SPY; range +100.0% to +548.4%
1y range -15.1 150.9 excess 2y -54.3 99.0
drawdown -63.0 -43.8

## 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-11-29) | 48 | +205.4% | -7.2% to +295.9% | 39 | 35 | +46.9% | 9 |
| FY23E $0.84 (2024-01-05 to 2024-01-26) | 4 | +41.8% | +33.1% to +59.5% | 4 | 1 | +5.7% | 0 |
| FY24E $0.53 (2024-02-01 to 2024-11-29) | 44 | +207.2% | -7.2% to +295.9% | 35 | 34 | +49.4% | 9 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +41.8% | +33.1% to +59.5% | 4 | 1 | +5.7% | 0 |
| latest print Q4 2023 (2024-02-01 to 2024-04-26) | 13 | +19.2% | -7.2% to +121.0% | 4 | 3 | -4.8% | 9 |
| latest print Q1 2024 (2024-05-02 to 2024-07-26) | 13 | +207.2% | +146.7% to +272.8% | 13 | 13 | +44.9% | 0 |
| latest print Q2 2024 (2024-08-01 to 2024-10-25) | 13 | +255.5% | +205.4% to +283.7% | 13 | 13 | +110.4% | 0 |
| latest print Q3 2024 (2024-10-31 to 2024-11-29) | 5 | +209.5% | +203.5% to +295.9% | 5 | 5 | +180.6% | 0 |
3y: none yet
1y range -51.6 83.0 excess 2y -41.4 264.6
drawdown -63.0 -45.7

## 2025-2026 (one-year horizons only)

| Group | Dates | Median 1-yr total return | Range | Beat SPY |
|---|---|---|---|---|
| 2025 class CHEAP (2025-04-04 to 2025-04-17) | 3 | +162.4% | +153.6% to +218.2% | 3 |
| 2025 class FAIR (2025-02-28 to 2025-05-08) | 8 | +98.1% | +89.1% to +347.6% | 8 |
| 2025 class RICH (2025-01-03 to 2025-11-28) | 37 | +183.0% | +75.1% to +366.1% | 37 |

The 4 RICH dates of December 2025 and all 48 dates of 2026 have no one-year horizon yet.
