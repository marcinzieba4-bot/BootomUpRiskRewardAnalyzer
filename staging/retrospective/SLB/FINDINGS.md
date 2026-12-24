# SLB retrospective findings (hindsight)

2008-2009 first, then [2010-2013](#2010-2013-hindsight), [2014-2017](#2014-2017-hindsight), [2018-2021](#2018-2021-hindsight) and [2022-2026](#2022-2026-hindsight).

Patterns seen in `outcome.json` for the SLB weekly dates: 105 from 2008-01-04 to 2009-12-31, all Schlumberger Limited (NYSE: SLB). They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's (the CVX, PSX, COP and DVN batches built at
the same time are separate). The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were
committed and pushed (abcd7506b5, be3891446f, ad739afd5f, 6ab1e39d7f, 81e27cb8b5), on 2026-12-23. The one-line 2026 profile that `retro_tool outcome` copies into each
`outcome.json` (`profile_drift`: today CYCLICAL, risk 2, as then) was first seen there. Every date has its 6-month, 1-, 2- and 3-year horizons, with the
dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the
benchmark (SPY). The tables come from `retro/generators/slb/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -26.6% | -44.4% to +116.0% | 11 | 14 | -32.3% | 14 |
| FY07E $3.04 (2008-01-04 to 2008-01-11) | 2 | -23.1% | -29.8% to -23.1% | 0 | 0 | -42.5% | 0 |
| FY08E $4.18 (2008-01-18 to 2008-12-26) | 50 | -26.6% | -44.4% to +116.0% | 11 | 14 | -31.5% | 14 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -23.1% | -29.8% to -23.1% | 0 | 0 | -42.5% | 0 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | -21.5% | -27.5% to -8.8% | 0 | 3 | -31.4% | 3 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | -38.6% | -44.4% to -26.6% | 0 | 0 | -39.4% | 0 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -33.9% | -42.0% to +7.8% | 0 | 0 | -31.5% | 0 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +55.4% | +32.4% to +116.0% | 11 | 11 | +31.7% | 11 |
3y (52 dates with one): 8 of 52 cleared, 22 beat SPY; range -23.4% to +104.3%
1-year total returns: -56.1% to 67.7%. 2-year return less SPY: -31.6 to 71.1 points.
Deepest fall inside the two years: -68.0% to -29.3%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +51.8% | +2.5% to +162.4% | 36 | 40 | +41.7% | 40 |
| FY08E $4.18 (2009-01-02 to 2009-01-16) | 3 | +93.6% | +86.7% to +122.0% | 3 | 3 | +52.2% | 3 |
| FY09E $4.5 (2009-01-23 to 2009-12-31) | 50 | +51.6% | +2.5% to +162.4% | 33 | 37 | +40.7% | 37 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +93.6% | +86.7% to +122.0% | 3 | 3 | +52.2% | 3 |
| latest print Q4 2008 (2009-01-23 to 2009-04-17) | 13 | +111.7% | +89.8% to +162.4% | 13 | 13 | +62.3% | 13 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +60.2% | +41.7% to +84.0% | 13 | 13 | +39.7% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +32.4% | +2.5% to +72.2% | 7 | 9 | +40.4% | 9 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +15.4% | +6.1% to +25.2% | 0 | 2 | +28.9% | 2 |
3y (53 dates with one): 17 of 53 cleared, 11 beat SPY; range +8.9% to +118.2%
1-year total returns: -5.4% to 79.6%. 2-year return less SPY: -12.9 to 82.9 points.
Deepest fall inside the two years: -39.3% to -29.3%.

## What the labels suggest (hypotheses only)

- **One class, two opposite outcomes.** CHEAP on all 105 dates held on 54. It held on 3 of the first 41 dates (to 2008-10-10), on all 49 from 2008-10-17 to 2009-09-18, and on 2 of
  the last 15. A class that never changes cannot tell these stretches apart.
- **The early calls failed on the earnings base and the multiple together.** From April to September 2008 the price was 20-25 times a record EPS, against a median of about 33 times set in
  1998-2003, when EPS was depressed. The two-year return was -27% to -44%. The only checks that asked for caution were the BEAR price ($22) and the five-year window, which turns
  no more than seven dates.
- **The best dates carried falling signals.** From January to April 2009 the proxy composite was 2.20, under 2008's 2.35, and the two-year return was +90% to +162%. The composite reached its low
  (1.50) in July 2009, when returns had already shrunk. For this cyclical stock the signals trailed the price.
- **The distance to the panic floor ordered the dates better than the class did.** The price was from 7% over to 29% under the floor in the first half of 2008 (3 of 26 held),
  and 53-67% under it from 2008-10-17 to 2009-04-17 (27 of 27 held). Over the 105 dates the rank correlation of the gap with the two-year return is -0.97.
- **The stale EPS anchor did no harm here** ($4.50 through 2009 against $3.14 over the last four quarters), because the price had fallen further than the earnings.

**What could be used from this, once tested elsewhere:** for a cyclical company on record earnings, a CHEAP that rests on a median P/E from a trough decade deserves a second
look at the EPS the multiple is applied to; and the gap to the floor may be worth more than the class. Both are observations on one stock through one crash, with overlapping two-year
windows (effectively two or three independent observations). They are not evidence for a rule.

# 2010-2013 (hindsight)

209 weekly dates, 2010-01-08 to 2013-12-31, scored on 2026-12-23 after their build, validation outputs, README section and firewall result were committed and pushed (cc157284cd, ca76f5dc1d,
5583855420). The same warnings apply: **labels and hypotheses, never inputs**. Every date has its 2- and 3-year horizons. The tables come from `findings_tables.py 2010,2011,2012,2013`.

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-10-29) | 39 | +19.5% | -1.5% to +37.8% | 4 | 3 | +21.5% | 4 |
| class FAIR, legacy tier BUY (2010-04-09 to 2010-04-16) | 2 | +5.4% | +4.5% to +5.4% | 0 | 0 | +16.1% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2010-04-23 to 2010-12-31) | 11 | -4.9% | -16.1% to +6.5% | 0 | 0 | -7.0% | 0 |
| FY09E $4.5 (2010-01-08 to 2010-01-15) | 2 | -1.4% | -1.5% to -1.4% | 0 | 0 | +13.8% | 0 |
| FY10E $2.78 (2010-01-22 to 2010-12-31) | 50 | +15.9% | -16.1% to +37.8% | 4 | 3 | +20.3% | 5 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | -1.4% | -1.5% to -1.4% | 0 | 0 | +13.8% | 0 |
| latest print Q4 2009 (2010-01-22 to 2010-04-16) | 13 | +21.6% | +4.5% to +33.8% | 1 | 1 | +22.8% | 2 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +13.5% | +0.6% to +21.7% | 0 | 0 | +23.8% | 0 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | +25.8% | +15.9% to +37.8% | 3 | 2 | +19.0% | 3 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | -4.9% | -16.1% to +11.0% | 0 | 0 | -7.0% | 0 |
3y (52 dates with one): 1 of 52 cleared, 0 beat SPY; range +3.2% to +56.6%
1-year total returns: -17.0% to 61.1%. 2-year return less SPY: -32.0 to 5.8 points.
Deepest fall inside the two years: -39.3% to -39.3%.

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-01-07) | 1 | -8.9% | -8.9% to -8.9% | 0 | 0 | -12.7% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-01-14 to 2011-01-14) | 1 | -13.9% | -13.9% to -13.9% | 0 | 0 | -18.0% | 0 |
| class CHEAP, legacy tier BUY (2011-01-21 to 2011-12-30) | 50 | -5.2% | -19.7% to +51.8% | 8 | 0 | -12.9% | 8 |
| FY10E $2.78 (2011-01-07 to 2011-01-14) | 2 | -8.9% | -13.9% to -8.9% | 0 | 0 | -12.7% | 0 |
| FY11E $2.86 (2011-01-21 to 2011-12-30) | 50 | -5.2% | -19.7% to +51.8% | 8 | 0 | -12.9% | 8 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | -8.9% | -13.9% to -8.9% | 0 | 0 | -12.7% | 0 |
| latest print Q4 2010 (2011-01-21 to 2011-04-15) | 13 | -12.5% | -18.7% to -5.8% | 0 | 0 | -20.0% | 0 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | -9.7% | -19.7% to -4.2% | 0 | 0 | -14.5% | 0 |
| latest print Q2 2011 (2011-07-22 to 2011-10-14) | 13 | +13.0% | -8.3% to +51.8% | 3 | 0 | +2.0% | 3 |
| latest print Q3 2011 (2011-10-21 to 2011-12-30) | 11 | +29.7% | +19.9% to +42.1% | 5 | 0 | +10.5% | 5 |
3y (52 dates with one): 5 of 52 cleared, 0 beat SPY; range -1.0% to +76.6%
1-year total returns: -26.4% to 24.3%. 2-year return less SPY: -43.4 to -2.2 points.
Deepest fall inside the two years: -39.3% to -25.4%.

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +43.1% | +12.6% to +85.5% | 36 | 26 | +32.9% | 36 |
| FY11E $2.86 (2012-01-06 to 2012-01-13) | 2 | +33.3% | +32.1% to +33.3% | 1 | 0 | +19.6% | 1 |
| FY12E $3.66 (2012-01-20 to 2012-12-28) | 50 | +43.7% | +12.6% to +85.5% | 35 | 26 | +33.2% | 35 |
| latest print Q3 2011 (2012-01-06 to 2012-01-13) | 2 | +33.3% | +32.1% to +33.3% | 1 | 0 | +19.6% | 1 |
| latest print Q4 2011 (2012-01-20 to 2012-04-13) | 13 | +23.7% | +12.6% to +46.9% | 3 | 3 | +8.6% | 3 |
| latest print Q1 2012 (2012-04-20 to 2012-07-13) | 13 | +66.8% | +40.9% to +85.5% | 13 | 13 | +36.7% | 13 |
| latest print Q2 2012 (2012-07-20 to 2012-10-12) | 13 | +47.3% | +32.7% to +65.8% | 13 | 10 | +30.9% | 13 |
| latest print Q3 2012 (2012-10-19 to 2012-12-28) | 11 | +32.4% | +20.2% to +48.4% | 6 | 0 | +41.8% | 6 |
3y (52 dates with one): 1 of 52 cleared, 0 beat SPY; range -0.2% to +53.1%
1-year total returns: -1.2% to 39.0%. 2-year return less SPY: -27.3 to 36.5 points.
Deepest fall inside the two years: -32.3% to -14.2%.

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-07-12) | 28 | +17.7% | +5.1% to +37.1% | 1 | 0 | +28.0% | 1 |
| class FAIR, legacy tier ACCUMULATE (2013-07-19 to 2013-12-20) | 9 | -11.2% | -18.7% to +5.1% | 0 | 0 | -0.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2013-07-26 to 2013-08-30) | 5 | +5.1% | -2.4% to +6.3% | 0 | 0 | +10.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2013-10-04 to 2013-12-31) | 11 | -13.1% | -18.7% to -8.7% | 0 | 0 | -9.1% | 0 |
| FY12E $3.66 (2013-01-04 to 2013-01-11) | 2 | +22.9% | +14.0% to +22.9% | 0 | 0 | +37.1% | 0 |
| FY13E $4.17 (2013-01-18 to 2013-12-31) | 51 | +6.3% | -18.7% to +37.1% | 1 | 0 | +20.7% | 1 |
| latest print Q3 2012 (2013-01-04 to 2013-01-11) | 2 | +22.9% | +14.0% to +22.9% | 0 | 0 | +37.1% | 0 |
| latest print Q4 2012 (2013-01-18 to 2013-04-12) | 13 | +12.6% | +5.1% to +21.8% | 0 | 0 | +26.0% | 0 |
| latest print Q1 2013 (2013-04-19 to 2013-07-12) | 13 | +26.3% | +13.5% to +37.1% | 1 | 0 | +28.7% | 1 |
| latest print Q2 2013 (2013-07-19 to 2013-10-11) | 13 | -2.4% | -18.1% to +6.3% | 0 | 0 | +9.6% | 0 |
| latest print Q3 2013 (2013-10-18 to 2013-12-31) | 12 | -13.1% | -18.7% to -8.7% | 0 | 0 | -8.8% | 0 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -14.3% to +21.1%
1-year total returns: -5.5% to 66.4%. 2-year return less SPY: -38.2 to -1.4 points.
Deepest fall inside the two years: -42.9% to -32.3%.

## What the 2010-2013 labels suggest (hypotheses only)

- **The class held on 50 of 209 dates, 36 of them in 2012.** CHEAP held on 49 of 186 (median two-year return +20.3%), FAIR on 1 of 23 (median -12.3%). FAIR did mark the weaker dates, but most of
  them stand in one stretch, September to December 2013, just before the oil price fell in 2014.
- **The calls resting on acquired growth failed.** On the 41 weekly dates from 2010-11-05 to 2011-08-12, where BASE took +26% to +61% a year from the merger with Smith International, none held and the
  median two-year return was -9.6%. The company's pro forma comparison turns 40 of them to FAIR or RICH.
- **The distance to the panic floor ordered the dates again.** Its rank correlation with the two-year return is -0.67 over the 209 dates, and -0.54 to -0.92 within each year. Within 10% of the floor or
  under it, 23 of 51 dates cleared the 15% hurdle; at 25% or more above it, 2 of 76 did, and at 45% or more none of 36.
- **The signals did not help.** The proxy composite's rank correlation with the two-year return is 0.09 over the range. It was highest in early 2011 (2.85), the merger's quarters, before negative returns.
- **SPY was the harder bar.** 29 of 209 dates beat it over two years, 26 of them in 2012, and none over three.

**What could be used from this, once tested elsewhere:** when a no-guide BASE follows a quarter that holds a large acquisition, read the class beside the pro forma growth as well; and treat a CHEAP that stands
25% or more above the panic floor as weak. Both fit one stock over one cycle, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule, and
neither changed anything here.

# 2014-2017 (hindsight)

209 weekly dates, 2014-01-03 to 2017-12-29, scored on 2026-12-23 after their build, validation outputs, README section and firewall result were committed and pushed (2dc1a64b52, 7366b97faa,
38aee9796c). The same warnings apply: **labels and hypotheses, never inputs**. Every date has its 2- and 3-year horizons. The tables come from `findings_tables.py 2014,2015,2016,2017`.

### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2014-01-03 to 2014-11-21) | 23 | -20.0% | -23.7% to -9.7% | 0 | 0 | -23.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2014-01-17 to 2014-12-26) | 14 | -14.1% | -26.2% to +2.7% | 0 | 0 | -11.6% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2014-01-31 to 2014-01-31) | 1 | -13.4% | -13.4% to -13.4% | 0 | 0 | -7.9% | 0 |
| class RICH, legacy tier AVOID (2014-06-13 to 2014-08-29) | 11 | -24.8% | -33.0% to -20.4% | 0 | 0 | -31.6% | 11 |
| class RICH, legacy tier WATCHLIST (2014-08-15 to 2014-09-05) | 2 | -19.4% | -22.8% to -19.4% | 0 | 0 | -29.7% | 2 |
| class CHEAP, legacy tier BUY (2014-12-12 to 2014-12-12) | 1 | +11.3% | +11.3% to +11.3% | 0 | 0 | -4.6% | 0 |
| FY13E $4.17 (2014-01-03 to 2014-01-10) | 2 | -17.0% | -22.1% to -17.0% | 0 | 0 | -7.4% | 0 |
| FY14E $4.75 (2014-01-17 to 2014-12-26) | 50 | -19.4% | -33.0% to +11.3% | 0 | 0 | -22.8% | 17 |
| latest print Q3 2013 (2014-01-03 to 2014-01-10) | 2 | -17.0% | -22.1% to -17.0% | 0 | 0 | -7.4% | 0 |
| latest print Q4 2013 (2014-01-17 to 2014-04-11) | 13 | -18.2% | -26.2% to -13.4% | 0 | 0 | -11.6% | 0 |
| latest print Q1 2014 (2014-04-17 to 2014-07-11) | 13 | -22.4% | -33.0% to -17.7% | 0 | 0 | -26.7% | 5 |
| latest print Q2 2014 (2014-07-18 to 2014-10-10) | 13 | -22.6% | -25.7% to -7.3% | 0 | 0 | -29.8% | 8 |
| latest print Q3 2014 (2014-10-17 to 2014-12-26) | 11 | -9.7% | -15.8% to +11.3% | 0 | 0 | -19.5% | 4 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -39.6% to +2.3%
1-year total returns: -29.4% to -0.4%. 2-year return less SPY: -41.5 to -5.6 points.
Deepest fall inside the two years: -48.2% to -35.5%.

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2015-01-02 to 2015-05-01) | 3 | -11.4% | -18.0% to +2.7% | 0 | 0 | -13.7% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2015-01-09 to 2015-06-12) | 10 | -17.5% | -18.7% to +10.5% | 0 | 0 | -12.1% | 0 |
| class CHEAP, legacy tier BUY (2015-01-16 to 2015-10-09) | 23 | -1.4% | -19.4% to +9.2% | 0 | 0 | -4.2% | 0 |
| class RICH, legacy tier BUY (2015-07-17 to 2015-12-31) | 14 | -9.3% | -19.0% to +2.4% | 0 | 0 | -3.3% | 14 |
| class FAIR, legacy tier BUY (2015-07-24 to 2015-08-07) | 3 | -14.2% | -15.1% to -12.5% | 0 | 0 | -6.0% | 0 |
| FY14E $4.75 (2015-01-02 to 2015-01-09) | 2 | +10.5% | +2.7% to +10.5% | 0 | 0 | -4.6% | 1 |
| FY15E $5.57 (2015-01-16 to 2015-12-31) | 51 | -10.1% | -19.4% to +9.2% | 0 | 0 | -5.3% | 14 |
| latest print Q3 2014 (2015-01-02 to 2015-01-09) | 2 | +10.5% | +2.7% to +10.5% | 0 | 0 | -4.6% | 1 |
| latest print Q4 2014 (2015-01-16 to 2015-04-10) | 13 | +0.7% | -7.2% to +9.2% | 0 | 0 | -4.6% | 0 |
| latest print Q1 2015 (2015-04-17 to 2015-07-10) | 13 | -17.5% | -19.4% to -11.4% | 0 | 0 | -12.3% | 0 |
| latest print Q2 2015 (2015-07-17 to 2015-10-09) | 13 | -11.3% | -19.0% to +4.3% | 0 | 0 | -1.0% | 2 |
| latest print Q3 2015 (2015-10-16 to 2015-12-31) | 12 | -8.8% | -15.9% to +2.4% | 0 | 0 | -2.9% | 12 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -41.6% to +3.9%
1-year total returns: -20.1% to 29.9%. 2-year return less SPY: -44.0 to -4.6 points.
Deepest fall inside the two years: -35.5% to -27.2%.

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2016-01-08 to 2016-01-08) | 1 | +21.1% | +21.1% to +21.1% | 0 | 0 | +8.9% | 1 |
| class FAIR, legacy tier BUY (2016-01-15 to 2016-01-15) | 1 | +30.1% | +30.1% to +30.1% | 0 | 0 | +12.1% | 0 |
| class RICH, legacy tier AVOID (2016-01-22 to 2016-12-30) | 50 | -9.8% | -53.6% to +28.5% | 0 | 0 | -14.3% | 50 |
| FY15E $5.57 (2016-01-08 to 2016-01-15) | 2 | +30.1% | +21.1% to +30.1% | 0 | 0 | +12.1% | 1 |
| FY16E $3.37 (2016-01-22 to 2016-12-30) | 50 | -9.8% | -53.6% to +28.5% | 0 | 0 | -14.3% | 50 |
| latest print Q3 2015 (2016-01-08 to 2016-01-15) | 2 | +30.1% | +21.1% to +30.1% | 0 | 0 | +12.1% | 1 |
| latest print Q4 2015 (2016-01-22 to 2016-04-15) | 13 | -3.6% | -7.4% to +28.5% | 0 | 0 | -5.6% | 13 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | -7.9% | -10.7% to +4.4% | 0 | 0 | -13.1% | 13 |
| latest print Q2 2016 (2016-07-22 to 2016-10-14) | 13 | -14.5% | -22.1% to -11.8% | 0 | 0 | -16.7% | 13 |
| latest print Q3 2016 (2016-10-21 to 2016-12-30) | 11 | -38.0% | -53.6% to -22.4% | 0 | 0 | -19.7% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -53.5% to -23.4%
1-year total returns: -25.0% to 37.8%. 2-year return less SPY: -72.2 to -22.9 points.
Deepest fall inside the two years: -59.8% to -29.9%.

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | -39.3% | -50.2% to -30.7% | 0 | 0 | -28.1% | 52 |
| FY16E $3.37 (2017-01-06 to 2017-01-13) | 2 | -46.1% | -50.2% to -46.1% | 0 | 0 | -27.0% | 2 |
| FY17E $1.14 (2017-01-20 to 2017-12-29) | 50 | -39.1% | -47.5% to -30.7% | 0 | 0 | -28.1% | 50 |
| latest print Q3 2016 (2017-01-06 to 2017-01-13) | 2 | -46.1% | -50.2% to -46.1% | 0 | 0 | -27.0% | 2 |
| latest print Q4 2016 (2017-01-20 to 2017-04-13) | 13 | -39.7% | -43.7% to -36.5% | 0 | 0 | -27.6% | 13 |
| latest print Q1 2017 (2017-04-21 to 2017-07-14) | 13 | -37.1% | -44.6% to -33.0% | 0 | 0 | -25.0% | 13 |
| latest print Q2 2017 (2017-07-21 to 2017-10-13) | 13 | -41.1% | -47.5% to -35.7% | 0 | 0 | -30.9% | 13 |
| latest print Q3 2017 (2017-10-20 to 2017-12-29) | 11 | -36.5% | -42.5% to -30.7% | 0 | 0 | -37.6% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -75.3% to -45.9%
1-year total returns: -44.1% to 6.6%. 2-year return less SPY: -67.3 to -53.2 points.
Deepest fall inside the two years: -61.5% to -55.9%.

## What the 2014-2017 labels suggest (hypotheses only)

- **No date was a good entry.** None of the 209 cleared the 15%/yr hurdle or beat SPY over two years, and none cleared it over three. The best, 2016-01-15, returned +30.1% against a hurdle of +32.2%.
- **RICH held on all 130 dates, CHEAP on none of 35, FAIR on 5 of 44.** The medians are in the wanted order (-5.3%, -16.4% and -27.0%), but in a falling stretch every RICH holds, so 130 of 130 is no evidence of skill.
- **CHEAP on peak earnings failed again.** 32 of the 35 stand on $5.57, the record EPS of 2014, at 13 to 17 times: the 2nd to 20th percentile of the stock's own range. EPS fell to $3.37 and then $1.14.
  2008's early CHEAP dates failed in the same way.
- **The tier misled more than the class.** BUY stood on 43 dates, among them 15 that were RICH, and no BUY cleared the hurdle. The class turned RICH as the quarter's revenue fell (from July 2015); the tier waited for
  the new full-year EPS in January 2016.
- **The distance to the panic floor ordered the dates again:** rank correlation with the two-year return -0.73 over the range (-0.77, -0.47, -0.87 and -0.12 by year). But being under the floor was not enough: the 21
  such dates (2015-08-21 to 2016-01-15) returned a median -5.3%, because the floor itself rested on $5.57.
- **The signals pointed the wrong way.** The proxy composite's rank correlation with the two-year return is -0.49. The best entries, in January 2016, carried its lowest readings, and 2017's recovering quarters came before
  the worst returns.

**What could be used from this, once tested elsewhere:** for a cyclical company, distrust a CHEAP on record EPS while the latest quarters are falling; the same pattern failed in 2008 and in 2015. And read the floor on the
last four quarters' EPS beside the full year's. Both fit one stock over one cycle, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule, and neither
changed anything here.

# 2018-2021 (hindsight)

209 weekly dates, 2018-01-05 to 2021-12-31, scored on 2026-12-23 after their build, validation outputs, README section and firewall result were committed and pushed (4cc5308460, 55ae4b8aec, 9ac84c1997).
The same warnings apply: **labels and hypotheses, never inputs**. Every date has its 2- and 3-year horizons. The tables come from `findings_tables.py 2018,2019,2020,2021`.

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-23) | 47 | -65.7% | -73.8% to -39.5% | 0 | 0 | -54.3% | 47 |
| class FAIR, legacy tier WATCHLIST (2018-11-30 to 2018-12-14) | 3 | -40.3% | -46.7% to -35.9% | 0 | 0 | -48.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2018-12-21 to 2018-12-28) | 2 | -30.9% | -33.2% to -30.9% | 0 | 0 | -40.1% | 0 |
| FY17E $1.14 (2018-01-05 to 2018-01-12) | 2 | -39.5% | -43.8% to -39.5% | 0 | 0 | -47.1% | 2 |
| FY18E $1.5 (2018-01-19 to 2018-12-28) | 50 | -65.2% | -73.8% to -30.9% | 0 | 0 | -54.1% | 45 |
| latest print Q3 2017 (2018-01-05 to 2018-01-12) | 2 | -39.5% | -43.8% to -39.5% | 0 | 0 | -47.1% | 2 |
| latest print Q4 2017 (2018-01-19 to 2018-04-13) | 13 | -51.4% | -73.8% to -41.8% | 0 | 0 | -45.1% | 13 |
| latest print Q1 2018 (2018-04-20 to 2018-07-13) | 13 | -68.5% | -72.3% to -60.7% | 0 | 0 | -54.7% | 13 |
| latest print Q2 2018 (2018-07-20 to 2018-10-12) | 13 | -65.2% | -69.3% to -62.2% | 0 | 0 | -58.0% | 13 |
| latest print Q3 2018 (2018-10-19 to 2018-12-28) | 11 | -46.7% | -68.8% to -30.9% | 0 | 0 | -51.4% | 6 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -64.4% to -8.1%
1-year total returns: -47.8% to 16.1%. 2-year return less SPY: -99.1 to -61.3 points.
Deepest fall inside the two years: -83.9% to -59.1%.

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2019-01-04 to 2019-12-27) | 26 | -13.7% | -36.5% to +6.6% | 0 | 0 | -34.4% | 0 |
| class RICH, legacy tier AVOID (2019-01-18 to 2019-04-26) | 14 | -33.2% | -43.8% to -25.4% | 0 | 0 | -54.6% | 14 |
| class RICH, legacy tier WATCHLIST (2019-03-08 to 2019-05-03) | 2 | -22.0% | -25.6% to -22.0% | 0 | 0 | -48.5% | 2 |
| class FAIR, legacy tier ACCUMULATE (2019-05-31 to 2019-11-01) | 10 | -2.5% | -12.7% to +11.1% | 0 | 0 | -21.9% | 0 |
| FY18E $1.5 (2019-01-04 to 2019-01-11) | 2 | -33.2% | -36.5% to -33.2% | 0 | 0 | -46.8% | 0 |
| FY19E $1.62 (2019-01-18 to 2019-12-27) | 50 | -14.9% | -43.8% to +11.1% | 0 | 0 | -36.4% | 16 |
| latest print Q3 2018 (2019-01-04 to 2019-01-11) | 2 | -33.2% | -36.5% to -33.2% | 0 | 0 | -46.8% | 0 |
| latest print Q4 2018 (2019-01-18 to 2019-04-12) | 13 | -32.5% | -43.8% to -22.0% | 0 | 0 | -54.9% | 13 |
| latest print Q1 2019 (2019-04-18 to 2019-07-12) | 13 | -11.8% | -36.8% to +6.6% | 0 | 0 | -41.0% | 3 |
| latest print Q2 2019 (2019-07-19 to 2019-10-11) | 13 | -12.7% | -25.7% to +5.3% | 0 | 0 | -25.8% | 0 |
| latest print Q3 2019 (2019-10-18 to 2019-12-27) | 11 | -12.3% | -24.3% to +11.1% | 0 | 0 | -22.1% | 0 |
3y (52 dates with one): 5 of 52 cleared, 12 beat SPY; range -13.2% to +61.3%
1-year total returns: -63.8% to 8.9%. 2-year return less SPY: -89.7 to -42.7 points.
Deepest fall inside the two years: -74.6% to -70.5%.

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2020-01-03 to 2020-02-21) | 8 | +17.1% | -18.4% to +23.4% | 0 | 0 | -11.1% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2020-02-28 to 2020-02-28) | 1 | +48.5% | +48.5% to +48.5% | 1 | 0 | +15.5% | 1 |
| class CHEAP, legacy tier BUY (2020-03-06 to 2020-12-31) | 37 | +150.2% | +67.5% to +256.1% | 37 | 37 | +98.1% | 37 |
| class FAIR, legacy tier BUY (2020-07-24 to 2020-12-11) | 7 | +101.9% | +81.9% to +129.3% | 7 | 7 | +81.9% | 0 |
| FY19E $1.62 (2020-01-03 to 2020-01-10) | 2 | -8.4% | -18.4% to -8.4% | 0 | 0 | -25.8% | 0 |
| FY20E $1.47 (2020-01-17 to 2020-12-31) | 51 | +128.0% | +2.1% to +256.1% | 45 | 44 | +94.0% | 39 |
| latest print Q3 2019 (2020-01-03 to 2020-01-10) | 2 | -8.4% | -18.4% to -8.4% | 0 | 0 | -25.8% | 0 |
| latest print Q4 2019 (2020-01-17 to 2020-04-09) | 13 | +48.5% | +2.1% to +224.7% | 7 | 6 | +15.5% | 8 |
| latest print Q1 2020 (2020-04-17 to 2020-07-17) | 14 | +143.9% | +79.1% to +189.6% | 14 | 14 | +95.8% | 14 |
| latest print Q2 2020 (2020-07-24 to 2020-10-09) | 12 | +109.9% | +81.9% to +169.2% | 12 | 12 | +96.1% | 7 |
| latest print Q3 2020 (2020-10-16 to 2020-12-31) | 12 | +169.9% | +109.8% to +256.1% | 12 | 12 | +94.6% | 10 |
3y (53 dates with one): 51 of 53 cleared, 53 beat SPY; range +32.0% to +310.7%
1-year total returns: -44.0% to 130.5%. 2-year return less SPY: -70.1 to 245.3 points.
Deepest fall inside the two years: -70.5% to -30.4%.

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2021-01-08 to 2021-01-15) | 2 | +138.6% | +124.0% to +138.6% | 2 | 2 | +70.5% | 0 |
| class RICH, legacy tier AVOID (2021-01-22 to 2021-12-31) | 50 | +85.1% | +31.6% to +161.7% | 49 | 50 | +68.7% | 0 |
| FY20E $1.47 (2021-01-08 to 2021-01-15) | 2 | +138.6% | +124.0% to +138.6% | 2 | 2 | +70.5% | 0 |
| FY21E $0.68 (2021-01-22 to 2021-12-31) | 50 | +85.1% | +31.6% to +161.7% | 49 | 50 | +68.7% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-15) | 2 | +138.6% | +124.0% to +138.6% | 2 | 2 | +70.5% | 0 |
| latest print Q4 2020 (2021-01-22 to 2021-04-16) | 13 | +97.8% | +61.9% to +161.7% | 13 | 13 | +66.2% | 0 |
| latest print Q1 2021 (2021-04-23 to 2021-07-16) | 13 | +47.5% | +31.6% to +110.0% | 12 | 13 | +44.5% | 0 |
| latest print Q2 2021 (2021-07-23 to 2021-10-15) | 13 | +107.8% | +77.9% to +130.4% | 13 | 13 | +72.0% | 0 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | +79.3% | +62.8% to +85.8% | 11 | 11 | +77.2% | 0 |
3y (52 dates with one): 36 of 52 cleared, 49 beat SPY; range +25.2% to +149.2%
1-year total returns: 6.8% to 82.2%. 2-year return less SPY: 27.4 to 148.8 points.
Deepest fall inside the two years: -36.8% to -36.8%.

## What the 2018-2021 labels suggest (hypotheses only)

- **CHEAP held on all 38 dates** (2020-02-28 to 2020-12-31; median +150.2%, worst +48.5%), after failing on all 35 of 2014-2017. FAIR held on 1 of 56 and RICH on 63 of 115.
- **RICH split by the cycle, not by its own reading.** It held on all 47 dates of 2018 and all 16 of 2019 (two-year returns -73.8% to -22.0%), and on none of the 52 of 2021 (+31.6% to +161.7%).
- **The two CHEAP episodes differ in the EPS they divide by.** 2015's stood on record EPS ($5.57) with the quarters falling; 2020's stood on $1.47, already 74% below that record, at the lowest multiples of the ten years.
  Both had falling quarters, so the level of EPS against its own record told them apart here, not its direction.
- **RICH on trough EPS was wrong in 2021.** The price was 33 to 54 times 2020's $0.68, while the last four quarters rose to $1.09. Leaving 2020 out would have made 26 of the 52 CHEAP: seen in advance as a sensitivity, not a rule.
- **The panic floor separated the dates again.** The 44 dates under it (2020-03-06 to 2020-12-31) all cleared the hurdle, median +139.6%. Rank correlation of the gap to the floor with the two-year return: -0.66 over the range
  (-0.28, -0.86, -0.82 and -0.82 by year).
- **The signals pointed the wrong way again:** the proxy composite's rank correlation with the two-year return is -0.57. The strongest quarters (2018) came before the worst returns and the weakest (2020) before the best.
- **The tier did better than the class in 2020:** BUY stood on 44 dates and all cleared, 7 of them FAIR because the quarter's falling revenue lowered the composite.

**What could be used from this, once tested elsewhere:** for a cyclical company, set the EPS that the multiple divides by against its own ten-year record. A low multiple on depressed EPS paid here and one on record EPS did not; a high multiple
on trough EPS was no reason to stay away once the quarters had turned. All of it fits one stock over one crash and one recovery, with overlapping windows (two or three independent observations), and the returns of 2020-2022 also
carry a pandemic and an oil price shock. It is no evidence for a rule, and nothing here was changed by it.

# 2022-2026 (hindsight)

259 weekly dates, 2022-01-07 to 2026-12-18, scored on 2026-12-23 after their build, validation outputs, README section and firewall result were committed and pushed (b336c81c66, 1125179856, ab0ddf8679).
The same warnings apply: **labels and hypotheses, never inputs**. 155 dates (to 2024-12-20) have a 2-year horizon and 102 (to 2023-12-15) a 3-year one; the 104 dates from 2024-12-27 have none, and 52 of them (to 2025-12-19)
a 1-year one. The tables come from `findings_tables.py 2022,2023,2024,2025,2026`.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-06-10) | 7 | +24.4% | -3.7% to +52.8% | 2 | 4 | +20.3% | 3 |
| class FAIR, legacy tier WATCHLIST (2022-01-21 to 2022-12-16) | 20 | +25.3% | -15.0% to +41.1% | 4 | 12 | +29.7% | 10 |
| class FAIR, legacy tier ACCUMULATE (2022-06-17 to 2022-07-08) | 4 | +40.3% | +24.3% to +40.8% | 3 | 0 | +50.5% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2022-07-15 to 2022-09-30) | 12 | +27.3% | +7.0% to +54.4% | 3 | 3 | +39.0% | 4 |
| class CHEAP, legacy tier WATCHLIST (2022-10-07 to 2022-12-09) | 3 | +10.8% | -7.9% to +11.7% | 0 | 0 | +15.3% | 0 |
| class RICH, legacy tier WATCHLIST (2022-11-04 to 2022-12-30) | 6 | -15.6% | -25.7% to -13.6% | 0 | 0 | -11.2% | 6 |
| FY21E $0.68 (2022-01-07 to 2022-01-14) | 2 | +52.8% | +36.5% to +52.8% | 2 | 2 | +52.1% | 0 |
| FY22E $1.28 (2022-01-21 to 2022-12-30) | 50 | +23.3% | -25.7% to +54.4% | 10 | 17 | +29.6% | 26 |
| latest print Q3 2021 (2022-01-07 to 2022-01-14) | 2 | +52.8% | +36.5% to +52.8% | 2 | 2 | +52.1% | 0 |
| latest print Q4 2021 (2022-01-21 to 2022-04-14) | 13 | +31.2% | +20.3% to +41.1% | 4 | 12 | +30.6% | 6 |
| latest print Q1 2022 (2022-04-22 to 2022-07-15) | 13 | +24.1% | -3.7% to +54.4% | 4 | 3 | +29.7% | 11 |
| latest print Q2 2022 (2022-07-22 to 2022-10-14) | 13 | +22.4% | +7.0% to +46.4% | 2 | 2 | +37.5% | 3 |
| latest print Q3 2022 (2022-10-21 to 2022-12-30) | 11 | -14.9% | -25.7% to -7.9% | 0 | 0 | -9.8% | 6 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -27.3% to +27.9%
1-year total returns: -6.1% to 79.5%. 2-year return less SPY: -84.6 to 49.6 points.
Deepest fall inside the two years: -40.7% to -30.8%.

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2023-01-06 to 2023-01-06) | 1 | -25.0% | -25.0% to -25.0% | 0 | 0 | -15.5% | 1 |
| class RICH, legacy tier AVOID (2023-01-13 to 2023-01-13) | 1 | -28.0% | -28.0% to -28.0% | 0 | 0 | -21.3% | 1 |
| class CHEAP, legacy tier BUY (2023-01-20 to 2023-12-08) | 30 | -21.6% | -36.2% to -1.6% | 0 | 0 | -13.8% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-07-28 to 2023-12-29) | 13 | -36.9% | -42.1% to -21.2% | 0 | 0 | -34.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2023-10-20 to 2023-12-22) | 7 | -28.1% | -38.8% to -23.6% | 0 | 0 | -31.0% | 0 |
| FY22E $1.28 (2023-01-06 to 2023-01-13) | 2 | -25.0% | -28.0% to -25.0% | 0 | 0 | -15.5% | 2 |
| FY23E $2.18 (2023-01-20 to 2023-12-29) | 50 | -25.9% | -42.1% to -1.6% | 0 | 0 | -24.3% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-13) | 2 | -25.0% | -28.0% to -25.0% | 0 | 0 | -15.5% | 2 |
| latest print Q4 2022 (2023-01-20 to 2023-04-14) | 13 | -19.7% | -31.3% to -1.6% | 0 | 0 | -15.4% | 0 |
| latest print Q1 2023 (2023-04-21 to 2023-07-14) | 13 | -23.6% | -32.8% to -13.8% | 0 | 0 | -13.4% | 0 |
| latest print Q2 2023 (2023-07-21 to 2023-10-13) | 13 | -36.9% | -42.1% to -33.0% | 0 | 0 | -34.3% | 0 |
| latest print Q3 2023 (2023-10-20 to 2023-12-29) | 11 | -26.6% | -38.8% to -17.0% | 0 | 0 | -29.9% | 0 |
3y (50 dates with one): 0 of 52 cleared, 0 beat SPY; range -15.7% to +37.7%
1-year total returns: -32.3% to 23.4%. 2-year return less SPY: -101.6 to -49.5 points.
Deepest fall inside the two years: -48.6% to -40.7%.

### 2024 (51 of its 52 dates have a 2-year horizon)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2024-01-05 to 2024-01-12) | 2 | -5.1% | -11.2% to -5.1% | 0 | 0 | -26.4% | 0 |
| class CHEAP, legacy tier BUY (2024-01-19 to 2024-12-20) | 49 | +15.4% | -11.1% to +47.2% | 6 | 5 | -6.3% | 8 |
| FY23E $2.18 (2024-01-05 to 2024-01-12) | 2 | -5.1% | -11.2% to -5.1% | 0 | 0 | -26.4% | 0 |
| FY24E $2.98 (2024-01-19 to 2024-12-20) | 49 | +15.4% | -11.1% to +47.2% | 6 | 5 | -6.3% | 8 |
| latest print Q3 2023 (2024-01-05 to 2024-01-12) | 2 | -5.1% | -11.2% to -5.1% | 0 | 0 | -26.4% | 0 |
| latest print Q4 2023 (2024-01-19 to 2024-04-12) | 13 | +1.7% | -11.1% to +11.5% | 0 | 0 | -25.2% | 0 |
| latest print Q1 2024 (2024-04-19 to 2024-07-12) | 13 | +18.6% | +2.8% to +36.0% | 1 | 0 | -9.1% | 1 |
| latest print Q2 2024 (2024-07-19 to 2024-10-11) | 13 | +24.4% | -0.8% to +47.2% | 3 | 2 | +4.1% | 3 |
| latest print Q3 2024 (2024-10-18 to 2024-12-20) | 10 | +23.9% | +9.0% to +40.9% | 2 | 3 | +16.3% | 4 |
3y: none yet
1-year total returns: -34.8% to 6.5%. 2-year return less SPY: -61.3 to 7.4 points.
Deepest fall inside the two years: -42.6% to -27.5%.

### 2025 and 2026 (100 dates)

No date has a 2-year horizon. The 51 dates of 2025 to 12-19 have one year: median +45.5%, +7.1% to +73.6%, 46 of 51 ahead of SPY, all of them CHEAP and BUY. That is half a horizon and one recovery: no call is judged on it.

## What the 2022-2026 labels suggest (hypotheses only)

- **CHEAP held on 12 of the 109 dates that can be judged,** after 38 of 38 in 2018-2021: 4 of 15 in 2022, 0 of 43 in 2023 and 8 of 51 in 2024. FAIR held on 13 of 31 and RICH on 11 of 15. The median two-year return was +2.6% for
  CHEAP, +24.1% for FAIR and -13.6% for RICH.
- **The hypothesis of 2018-2021 did not survive.** It set the EPS against its own ten-year record: a low multiple on depressed EPS had paid. In 2023 EPS was $2.18, 61% under the record of $5.57, the class was CHEAP on 43 dates, and all
  43 lost money over two years (-42.1% to -1.6%). EPS then rose to $3.41, so the calls failed on the multiple, from 20-28 times to 9-13 times in 2025, and not on the earnings.
- **The median of the window was the weak point.** It stood at 25x through 2023, set in years when the EPS was depressed. A five-year window, listed beforehand as the second largest sensitivity (85 classes), would have called fewer of these
  dates cheap. It is an observation on one period.
- **The price paid ordered the dates better than any reading.** Under $40, 13 of 28 dates cleared the two-year hurdle; at $40-45, 5 of 35; above $45, none of 92. The rank correlation of price and return is -0.88, inside one trading range of $32 to $61.
- **The panic floor separated the dates within each year, not across them.** Rank correlation of the gap with the two-year return: -0.65, -0.78 and -0.84 for 2022, 2023 and 2024, but -0.17 over the three. The floor moves up with each year's
  EPS, so a price at the floor meant $26 in 2022 and $51 in 2024. CHEAP dates at least 10% under the floor had a median of +24.7% (6 of 24 cleared), the others -10.4% (3 of 85).
- **The signals again pointed the wrong way** (rank correlation of the composite with the return: -0.29). The strongest quarters, Q3 2022 to Q2 2023, came before the worst returns.

**What could be used from this, once tested elsewhere:** for a cyclical company, treat CHEAP as unproven while its median P/E comes from years of depressed EPS, and compare it with a shorter window before acting; within one year's EPS,
prefer the dates furthest under the floor. The last date, 2026-12-18, has both features at once: CHEAP and BUY at $44.82, 10% under the floor, but on a 21x median that still holds 2016-2021. It fits one stock over one
cycle, with overlapping windows (about two independent observations). It is no evidence for a rule, and nothing here was changed by it.

# SLB across 2008-2026 (HINDSIGHT)

Computed on 2026-12-23 by `python3 retro/tools/all_years_summary.py SLB` from the archived models and outcomes; nothing was rebuilt. Labels and
hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would have been right: a label adds
information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 887 scored dates overlap heavily:
they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 473 | 153 (32%) | 26% | +15.4% | -15.5 | 27% |
| FAIR | 154 | 20 (13%) | 20% | -12.5% | -34.0 | 12% |
| RICH | 260 | 204 (78%) | 74% | -25.4% | -58.0 | 22% |
| All | 887 | 377 (43%) |  | -1.9% | -28.4 | 23% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 39.08-105.90 | 52/0/0 | -27.0% | -18.1 | 11 | 14 of 52 |
| 2009 | 36.73-69.08 | 53/0/0 | +51.8% | +15.5 | 36 | 40 of 53 |
| 2010 | 54.96-83.50 | 50/2/0 | +15.9% | -11.8 | 4 | 5 of 52 |
| 2011 | 59.73-95.04 | 51/1/0 | -5.9% | -31.4 | 8 | 8 of 52 |
| 2012 | 61.56-79.85 | 52/0/0 | +43.0% | +0.7 | 36 | 36 of 52 |
| 2013 | 69.95-93.99 | 33/20/0 | +6.7% | -28.4 | 1 | 1 of 53 |
| 2014 | 80.00-117.80 | 2/37/13 | -19.7% | -32.8 | 0 | 17 of 52 |
| 2015 | 67.34-93.00 | 33/6/14 | -9.3% | -35.1 | 0 | 15 of 53 |
| 2016 | 63.01-85.51 | 0/1/51 | -9.5% | -47.3 | 0 | 51 of 52 |
| 2017 | 61.93-86.49 | 0/0/52 | -39.4% | -62.6 | 0 | 52 of 52 |
| 2018 | 35.70-77.97 | 0/5/47 | -65.2% | -83.0 | 0 | 47 of 52 |
| 2019 | 31.88-45.65 | 0/36/16 | -18.2% | -68.5 | 0 | 16 of 52 |
| 2020 | 13.76-40.56 | 38/15/0 | +126.8% | +99.4 | 45 | 39 of 53 |
| 2021 | 22.21-36.42 | 0/0/52 | +85.4% | +83.3 | 51 | 0 of 52 |
| 2022 | 32.30-54.82 | 15/24/13 | +23.7% | -9.8 | 12 | 26 of 52 |
| 2023 | 44.07-60.58 | 43/7/2 | -26.0% | -73.9 | 0 | 2 of 52 |
| 2024 | 36.83-55.03 | 51/0/0 | +14.5% | -24.6 | 6 | 8 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 442 | +18.9% | -13.8 | 30% |
| tier ACCUMULATE | 107 | -9.1% | -31.2 | 5% |
| tier WATCHLIST | 106 | -13.9% | -36.7 | 11% |
| tier AVOID | 232 | -31.6% | -59.7 | 23% |
| price below the EPP floor | 213 | +25.2% | -0.3 | 49% |
| price above the EPP floor | 674 | -9.2% | -35.2 | 15% |
| CHEAP on the highest EPS of the history | 142 | +2.6% | -9.3 | 38% |
| CHEAP on a lower EPS | 331 | +19.5% | -18.6 | 22% |
| label holds in every robustness variant | 500 | +2.5% | -24.3 | 29% |
| label changes in some variant | 387 | -5.1% | -31.1 | 15% |

- **The labels beat their base rates by a little, and the base rates are the story.** CHEAP was right on 32% of its dates against 26% for calling
  every date CHEAP, RICH on 78% against 74%; FAIR (13% against 20%) did worse. The stock beat SPY on 23% of all dates, so RICH was the easy call.
- **CHEAP worked in three years.** 2009, 2012 and 2020 hold 114 of its 153 right calls.
- **RICH was right through the long fall and wrong at the turn:** it held on 150 of 150 dates in 2016, 2017 and 2018 and on 0 of 52 in 2021.
- **The entry price and the P/E percentile ranked the returns best (Spearman -0.51 each), then the EPP gap (-0.49), Ratio B (-0.43) and the adjusted
  gap (+0.29).** The first three are right inside all seventeen years. The proxy composite (-0.13) has the wrong sign. Read the year counts with care:
  the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test.
- **Below the EPP floor 105 of 213 dates beat SPY, above it 98 of 674.** The floor worked at the lows of 2009 (40 of 53) and 2020 (44 of 44), and
  failed in 2008 (14 of 50), 2015 (0 of 17) and 2024 (5 of 43).
- **Record earnings were not the problem across the whole history:** CHEAP was right on 54 of 142 dates on the highest EPS of the history and on 99 of
  331 on a lower one. The 35 CHEAP dates of 2014 and 2015 on peak earnings all failed, but CHEAP failed even more often on lower earnings.
- **The kind** is CYCLICAL throughout.
- **Not scored yet:** 52 CHEAP dates from late December 2024 returned a median of +45.0% in one year and 46 beat SPY.
- **Hypotheses, to test elsewhere and never to fold into SLB's method:** (1) in a long decline of an industry's spending, CHEAP needs a market-wide
  low to work; (2) a high hit rate for RICH says little when the stock lags most of the time, so compare it with the base rate first.
