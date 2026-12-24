# ORCL retrospective findings (hindsight)

The ranges 2010-2013, 2014-2017, 2018-2021 and 2022-2026 have their own parts below, and a last part covers all years. Patterns seen in `outcome.json` for the 105 ORCL weekly dates from 2008-01-04 to 2009-12-31 (Oracle Corporation, NASDAQ: ORCL). They are **labels and hypotheses**: never feed them back into the method or
the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed
(403dec9b97, 2362462ed6, 14b433828a, 3cf4b9123b), on 2026-12-24. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 3) was first seen there. Every date has its 6-month,
1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The
tables come from `retro/generators/orcl/findings_tables.py 2008,2009`.


## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 42 | +29.4% | -0.4% to +83.0% | 20 | 42 | +11.8% | 42 |
| class CHEAP, legacy tier ACCUMULATE (2008-04-18 to 2008-06-20) | 7 | +12.7% | +2.0% to +23.8% | 0 | 7 | +4.4% | 7 |
| class FAIR, legacy tier WATCHLIST (2008-05-30 to 2008-05-30) | 1 | -0.1% | -0.1% to -0.1% | 0 | 1 | +0.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2008-06-06 to 2008-06-13) | 2 | +1.4% | -0.4% to +1.4% | 0 | 2 | +2.4% | 2 |
| FY08E $0.81 (2008-01-04 to 2008-06-20) | 25 | +20.2% | -0.4% to +33.7% | 5 | 25 | +5.0% | 24 |
| FY09E $1.06 (2008-06-27 to 2008-12-26) | 27 | +38.4% | -0.4% to +83.0% | 15 | 27 | +19.6% | 27 |
| latest print Q2 FY08 (2008-01-04 to 2008-03-20) | 12 | +23.7% | +13.2% to +32.4% | 3 | 12 | +8.5% | 12 |
| latest print Q3 FY08 (2008-03-28 to 2008-06-20) | 13 | +12.7% | -0.4% to +33.7% | 2 | 13 | +4.4% | 12 |
| latest print Q4 FY08 (2008-06-27 to 2008-09-12) | 12 | +11.3% | -0.4% to +29.3% | 0 | 12 | +9.6% | 12 |
| latest print Q1 FY09 (2008-09-19 to 2008-12-12) | 13 | +70.0% | +32.2% to +81.1% | 13 | 13 | +43.4% | 13 |
| latest print Q2 FY09 (2008-12-19 to 2008-12-26) | 2 | +83.0% | +78.9% to +83.0% | 2 | 2 | +45.3% | 2 |
3y (52 dates with one): 33 of 52 cleared, 51 beat SPY; range +12.7% to +106.5%
1-year total returns: -23.8% to 44.0%. 2-year return less SPY: 12.8 to 46.8 points.
Deepest fall inside the two years: -41.1% to -24.8%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +54.0% | +6.2% to +129.2% | 44 | 51 | +42.5% | 51 |
| FY09E $1.06 (2009-01-02 to 2009-06-19) | 25 | +83.8% | +51.5% to +129.2% | 25 | 25 | +48.9% | 25 |
| FY10E $1.09 (2009-06-25 to 2009-12-31) | 28 | +40.6% | +6.2% to +67.6% | 19 | 26 | +40.4% | 26 |
| latest print Q2 FY09 (2009-01-02 to 2009-03-13) | 11 | +92.5% | +71.9% to +129.2% | 11 | 11 | +53.9% | 11 |
| latest print Q3 FY09 (2009-03-20 to 2009-06-19) | 14 | +81.5% | +51.5% to +93.3% | 14 | 14 | +45.1% | 14 |
| latest print Q4 FY09 (2009-06-25 to 2009-09-11) | 12 | +40.1% | +14.0% to +67.6% | 7 | 12 | +38.7% | 12 |
| latest print Q1 FY10 (2009-09-18 to 2009-12-11) | 13 | +43.4% | +32.1% to +61.7% | 12 | 13 | +42.5% | 13 |
| latest print Q2 FY10 (2009-12-18 to 2009-12-31) | 3 | +6.3% | +6.2% to +21.8% | 0 | 1 | +27.9% | 1 |
3y (53 dates with one): 20 of 53 cleared, 28 beat SPY; range +30.7% to +111.3%
1-year total returns: 2.5% to 73.8%. 2-year return less SPY: -10.6 to 43.5 points.
Deepest fall inside the two years: -31.9% to -19.0%.

## What the labels of 2008-2009 suggest (hypotheses only)

- **CHEAP held on 102 of 104 dates, but mostly against the market.** 64 of the 105 dates cleared the hurdle (20 of 52 in 2008, 44 of 53 in 2009). Of the 40 dates to 2008-10-03 only 8 cleared it, yet every one
  beat SPY. The two CHEAP misses are the last two dates, 2009-12-24 and 12-31 (+6% over two years). The one FAIR date (2008-05-30, -0.1%) did not hold either: it beat SPY by 18.6 points.
- **The distance to the panic floor ordered the dates, the class did not.** Below the floor all 23 dates cleared the hurdle (median +82%); up to 15% above it 22 of 24 (+62%); 15-25% above it 19 of 36 (+32%); more than
  25% above it none of 22 (+12%). The rank correlation of the gap with the two-year return is -0.86, against -0.75 for the price alone. Against SPY it is only -0.29: most of the order is the market's own fall and recovery.
- **The signals pointed the wrong way in time.** The proxy composite was highest (3.05) before the fall and lowest (1.85-2.0) before good returns; its rank correlation with the two-year return is -0.44. With the return
  over SPY it is +0.45. The adjusted gap shows +0.02 and +0.54. Strong growth went with a better result than the market's, not with a better absolute one.
- **The earnings base was sound.** The $1.06 used through the recession was followed by $1.09, so the multiple, not the EPS, carried the outcome. Two-year prices landed at BASE on 74 dates, BULL on 19 and BEAR on 12.
- **The one large encoding call was the exclusion of fiscal 2000.** Keeping its $1.05 would have turned 37 dates between 2008-04-18 and 2009-12-31 to FAIR or RICH.

**What could be used from this, once tested elsewhere:** the gap to the floor may say more about size and timing than a class that hardly changes, and a high signal score may be better read as "should beat the market" than as "will clear
15% a year". Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.


# 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31 (NASDAQ, NYSE from 2013-07-15), scored on 2026-12-24 after the facts, models, README part and firewall result were committed and pushed (40bde988dc, 3c83df090a, b0f4ad15f4). Every date
has its 6-month, 1-, 2- and 3-year horizons with dividends, the $0.18 paid at once in December 2012 included. Same columns and rules as above; the tables come from
`retro/generators/orcl/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 41 | +20.4% | +4.8% to +43.4% | 5 | 6 | +24.2% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2010-01-15 to 2010-04-01) | 6 | +20.4% | +10.1% to +23.0% | 0 | 0 | +23.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-03-26 to 2010-04-30) | 5 | +12.9% | +9.3% to +15.4% | 0 | 0 | +16.4% | 5 |
| FY10E $1.09 (2010-01-08 to 2010-06-18) | 24 | +20.1% | +9.3% to +25.5% | 0 | 0 | +26.0% | 5 |
| FY11E $1.21 (2010-06-25 to 2010-12-31) | 28 | +21.2% | +4.8% to +43.4% | 5 | 6 | +8.6% | 7 |
| latest print Q2 FY10 (2010-01-08 to 2010-03-19) | 11 | +20.4% | +10.1% to +25.5% | 0 | 0 | +26.7% | 0 |
| latest print Q3 FY10 (2010-03-26 to 2010-06-18) | 13 | +16.3% | +9.3% to +21.2% | 0 | 0 | +25.4% | 5 |
| latest print Q4 FY10 (2010-06-25 to 2010-09-10) | 12 | +31.3% | +22.9% to +43.4% | 5 | 6 | +26.4% | 7 |
| latest print Q1 FY11 (2010-09-17 to 2010-12-10) | 13 | +9.9% | +7.1% to +22.1% | 0 | 0 | +4.1% | 0 |
| latest print Q2 FY11 (2010-12-17 to 2010-12-31) | 3 | +7.6% | +4.8% to +9.1% | 0 | 0 | -5.9% | 0 |
3y (52 dates with one): 6 of 52 cleared, 11 beat SPY; range +9.7% to +61.8%
1-year total returns: -17.3% to 55.6%. 2-year return less SPY: -17.8 to 8.2 points.
Deepest fall inside the two years: -31.9% to -31.9%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 44 | +12.0% | -7.3% to +50.7% | 2 | 0 | +3.7% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2011-04-01 to 2011-05-27) | 8 | -2.5% | -8.8% to +3.4% | 0 | 0 | -8.1% | 0 |
| FY11E $1.21 (2011-01-07 to 2011-06-17) | 24 | +6.2% | -8.8% to +19.1% | 0 | 0 | -6.5% | 0 |
| FY12E $1.67 (2011-06-24 to 2011-12-30) | 28 | +14.8% | -7.3% to +50.7% | 2 | 0 | +10.3% | 2 |
| latest print Q2 FY11 (2011-01-07 to 2011-03-18) | 11 | +9.8% | +5.1% to +19.1% | 0 | 0 | -5.7% | 0 |
| latest print Q3 FY11 (2011-03-25 to 2011-06-17) | 13 | -2.4% | -8.8% to +11.6% | 0 | 0 | -6.8% | 0 |
| latest print Q4 FY11 (2011-06-24 to 2011-09-16) | 13 | +14.8% | -7.3% to +31.8% | 0 | 0 | +12.6% | 0 |
| latest print Q1 FY12 (2011-09-22 to 2011-12-16) | 13 | +14.4% | +0.3% to +23.3% | 0 | 0 | +7.2% | 0 |
| latest print Q2 FY12 (2011-12-22 to 2011-12-30) | 2 | +50.7% | +44.1% to +50.7% | 2 | 0 | +31.2% | 2 |
3y (52 dates with one): 6 of 52 cleared, 2 beat SPY; range +13.2% to +82.1%
1-year total returns: -24.6% to 33.0%. 2-year return less SPY: -41.6 to -0.9 points.
Deepest fall inside the two years: -31.9% to -17.6%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +34.6% | +25.2% to +65.8% | 35 | 11 | +22.4% | 35 |
| FY12E $1.67 (2012-01-06 to 2012-06-15) | 24 | +38.2% | +25.6% to +65.8% | 20 | 11 | +19.9% | 20 |
| FY13E $1.96 (2012-06-20 to 2012-12-28) | 28 | +33.8% | +25.2% to +46.0% | 15 | 0 | +22.7% | 15 |
| latest print Q2 FY12 (2012-01-06 to 2012-03-16) | 11 | +32.9% | +25.6% to +42.0% | 7 | 0 | +17.8% | 7 |
| latest print Q3 FY12 (2012-03-22 to 2012-06-15) | 13 | +46.4% | +33.5% to +65.8% | 13 | 11 | +23.8% | 13 |
| latest print Q4 FY12 (2012-06-20 to 2012-09-14) | 13 | +33.8% | +25.5% to +46.0% | 8 | 0 | +20.6% | 8 |
| latest print Q1 FY13 (2012-09-21 to 2012-12-14) | 13 | +27.9% | +25.2% to +39.1% | 5 | 0 | +24.9% | 5 |
| latest print Q2 FY13 (2012-12-20 to 2012-12-28) | 2 | +41.8% | +37.7% to +41.8% | 2 | 0 | +21.3% | 2 |
3y (52 dates with one): 19 of 52 cleared, 5 beat SPY; range +10.9% to +77.8%
1-year total returns: -0.4% to 38.0%. 2-year return less SPY: -19.4 to 15.8 points.
Deepest fall inside the two years: -17.6% to -17.6%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-31) | 53 | +25.6% | -0.8% to +41.5% | 14 | 8 | +23.9% | 14 |
| FY13E $1.96 (2013-01-04 to 2013-06-14) | 24 | +31.7% | +18.0% to +41.5% | 10 | 4 | +22.7% | 10 |
| FY14E $2.26 (2013-06-21 to 2013-12-31) | 29 | +18.0% | -0.8% to +41.3% | 4 | 4 | +24.8% | 4 |
| latest print Q2 FY13 (2013-01-04 to 2013-03-15) | 11 | +26.9% | +18.0% to +30.2% | 0 | 0 | +15.5% | 0 |
| latest print Q3 FY13 (2013-03-22 to 2013-06-14) | 13 | +34.2% | +28.9% to +41.5% | 10 | 4 | +24.1% | 10 |
| latest print Q4 FY13 (2013-06-21 to 2013-09-13) | 13 | +24.7% | +15.8% to +41.3% | 4 | 4 | +31.0% | 4 |
| latest print Q1 FY14 (2013-09-20 to 2013-12-13) | 13 | +15.1% | +9.7% to +21.3% | 0 | 0 | +22.8% | 0 |
| latest print Q2 FY14 (2013-12-20 to 2013-12-31) | 3 | +0.2% | -0.8% to +2.8% | 0 | 0 | +7.7% | 0 |
3y (53 dates with one): 0 of 53 cleared, 1 beat SPY; range +1.1% to +38.0%
1-year total returns: 2.9% to 37.0%. 2-year return less SPY: -18.6 to 4.0 points.
Deepest fall inside the two years: -23.3% to -12.3%.

## What the labels of 2010-2013 suggest (hypotheses only)

- **CHEAP mostly failed.** It held on 58 of 204 dates; the 5 FAIR dates all held. 56 of the 209 dates cleared the hurdle and only 25 beat SPY, in a strong market. In 2008-2009 the same label held on 102 of 104. The class
  was the same on almost every date of both ranges, so it told good entry points from poor ones in neither.
- **The Sun dates were the weakest.** On the 52 dates from 2010-06-25 to 2011-06-17, where BASE carried the bought growth forward at 37-51% a year, CHEAP held on 7; the median two-year return was +9.9%, against +25.8% on the
  other 157. Taking the hardware out of BASE would have turned 36 dates between 2010-04-01 and 2011-06-17 to FAIR or RICH.
- **The distance to the panic floor ordered the dates again.** At or below the floor 18 of 30 cleared the hurdle (median +35%), up to 15% above it 37 of 102 (+28%), 15-25% above it 1 of 17 (+20%), more than 25% above it none of 60
  (+11%). Its rank correlation with the two-year return is -0.67 (price alone: -0.31). Against SPY it is only -0.15.
- **High signal scores again came before low returns.** The proxy composite has a rank correlation of -0.52 with the two-year return and -0.35 with the return over SPY; in 2008-2009 the second was +0.45. The adjusted gap shows
  -0.10 on both.
- **The earnings base was too low every year, and it did not help.** EPS went from $1.21 to $2.26 while the multiple fell: two-year prices landed at BASE on 129 dates and at BEAR on 80, never at BULL.

**What could be used from this, once tested elsewhere:** growth that comes from a large purchase should probably not be compounded in BASE, and the gap to the floor again said more about the absolute return than the class did. Both are
observations on one stock with overlapping two-year windows (about four or five independent ones). They are not evidence for a rule, and neither was used in these models.


# 2014-2017 (hindsight)

The 209 weekly dates from 2014-01-03 to 2017-12-29 (NYSE), scored on 2026-12-24 after the facts, models, README part and firewall result were committed and pushed (0f97931786, 6c6d253463, eb68432c40, bc2e563991). Every date
has its 6-month, 1-, 2- and 3-year horizons with dividends. Same columns and rules as above; the tables come from `retro/generators/orcl/findings_tables.py 2014,2015,2016,2017`.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-03 to 2014-10-31) | 21 | +3.1% | -7.9% to +10.9% | 0 | 0 | +2.5% | 0 |
| class RICH, legacy tier BUY (2014-02-28 to 2014-12-26) | 24 | -0.9% | -13.3% to +5.6% | 0 | 0 | -6.0% | 24 |
| class FAIR, legacy tier BUY (2014-05-02 to 2014-09-19) | 7 | +4.5% | -1.4% to +6.9% | 0 | 0 | -3.9% | 6 |
| FY14E $2.26 (2014-01-03 to 2014-06-13) | 24 | -0.6% | -7.9% to +10.9% | 0 | 0 | +1.2% | 8 |
| FY15E $2.38 (2014-06-20 to 2014-12-26) | 28 | +2.2% | -13.3% to +6.9% | 0 | 0 | -4.3% | 22 |
| latest print Q2 FY14 (2014-01-03 to 2014-03-14) | 11 | -1.1% | -7.9% to +5.8% | 0 | 0 | +5.9% | 2 |
| latest print Q3 FY14 (2014-03-20 to 2014-06-13) | 13 | +1.5% | -5.7% to +10.9% | 0 | 0 | -4.4% | 6 |
| latest print Q4 FY14 (2014-06-20 to 2014-09-12) | 13 | +3.3% | -2.3% to +6.9% | 0 | 0 | -4.6% | 13 |
| latest print Q1 FY15 (2014-09-19 to 2014-12-12) | 13 | +1.4% | -4.3% to +4.4% | 0 | 0 | -2.1% | 7 |
| latest print Q2 FY15 (2014-12-19 to 2014-12-26) | 2 | -12.9% | -13.3% to -12.9% | 0 | 0 | -14.9% | 2 |
3y (52 dates with one): 0 of 52 cleared, 2 beat SPY; range +5.9% to +34.9%
1-year total returns: -19.7% to 20.4%. 2-year return less SPY: -26.3 to -2.8 points.
Deepest fall inside the two years: -26.6% to -23.3%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2015-01-02 to 2015-12-31) | 39 | +6.9% | -10.6% to +43.1% | 8 | 10 | -5.6% | 27 |
| class RICH, legacy tier ACCUMULATE (2015-06-19 to 2015-11-06) | 6 | +27.3% | +12.9% to +28.0% | 0 | 4 | +3.9% | 2 |
| class CHEAP, legacy tier BUY (2015-09-18 to 2015-12-11) | 6 | +36.4% | +34.3% to +39.2% | 6 | 6 | +21.6% | 6 |
| class FAIR, legacy tier BUY (2015-10-09 to 2015-10-23) | 2 | +33.0% | +29.9% to +33.0% | 1 | 1 | +17.3% | 2 |
| FY15E $2.38 (2015-01-02 to 2015-06-12) | 24 | +4.0% | -10.6% to +8.0% | 0 | 0 | -7.1% | 24 |
| FY16E $2.21 (2015-06-19 to 2015-12-31) | 29 | +33.0% | +12.9% to +43.1% | 15 | 21 | +15.8% | 13 |
| latest print Q2 FY15 (2015-01-02 to 2015-03-13) | 11 | -3.7% | -10.6% to +3.3% | 0 | 0 | -9.0% | 11 |
| latest print Q3 FY15 (2015-03-19 to 2015-06-12) | 13 | +6.1% | +3.9% to +8.0% | 0 | 0 | -6.7% | 13 |
| latest print Q4 FY15 (2015-06-19 to 2015-09-11) | 13 | +28.7% | +12.9% to +43.1% | 5 | 12 | +7.9% | 1 |
| latest print Q1 FY16 (2015-09-18 to 2015-12-11) | 13 | +33.9% | +27.0% to +39.2% | 8 | 9 | +17.3% | 11 |
| latest print Q2 FY16 (2015-12-18 to 2015-12-31) | 3 | +33.0% | +31.5% to +34.9% | 2 | 0 | +27.1% | 1 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range +8.1% to +49.1%
1-year total returns: -20.2% to 15.4%. 2-year return less SPY: -24.0 to 10.6 points.
Deepest fall inside the two years: -24.4% to -9.6%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-01-15) | 2 | +49.1% | +44.7% to +49.1% | 2 | 0 | +37.4% | 2 |
| class FAIR, legacy tier BUY (2016-01-22 to 2016-01-22) | 1 | +49.6% | +49.6% to +49.6% | 1 | 0 | +35.2% | 1 |
| class RICH, legacy tier BUY (2016-01-29 to 2016-06-10) | 9 | +39.3% | +24.7% to +46.8% | 7 | 0 | +29.7% | 2 |
| class RICH, legacy tier ACCUMULATE (2016-03-17 to 2016-10-21) | 12 | +19.5% | +12.6% to +32.1% | 0 | 0 | +21.6% | 12 |
| class RICH, legacy tier WATCHLIST (2016-06-17 to 2016-12-30) | 20 | +26.7% | +10.9% to +34.9% | 2 | 6 | +23.1% | 12 |
| class RICH, legacy tier AVOID (2016-07-15 to 2016-09-02) | 8 | +21.3% | +19.4% to +22.9% | 0 | 0 | +17.6% | 8 |
| FY16E $2.21 (2016-01-08 to 2016-06-10) | 23 | +28.0% | +12.6% to +49.6% | 10 | 0 | +23.9% | 16 |
| FY17E $2.07 (2016-06-17 to 2016-12-30) | 29 | +22.9% | +10.9% to +34.9% | 2 | 6 | +22.3% | 21 |
| latest print Q2 FY16 (2016-01-08 to 2016-03-11) | 10 | +42.1% | +36.4% to +49.6% | 10 | 0 | +33.0% | 3 |
| latest print Q3 FY16 (2016-03-17 to 2016-06-10) | 13 | +19.5% | +12.6% to +32.1% | 0 | 0 | +21.6% | 13 |
| latest print Q4 FY16 (2016-06-17 to 2016-09-09) | 13 | +21.1% | +10.9% to +23.0% | 0 | 0 | +18.0% | 13 |
| latest print Q1 FY17 (2016-09-16 to 2016-12-09) | 13 | +30.5% | +17.2% to +34.9% | 2 | 3 | +23.9% | 8 |
| latest print Q2 FY17 (2016-12-16 to 2016-12-30) | 3 | +20.4% | +17.3% to +23.0% | 0 | 3 | +24.1% | 0 |
3y (52 dates with one): 1 of 52 cleared, 13 beat SPY; range +31.8% to +53.2%
1-year total returns: 8.8% to 35.2%. 2-year return less SPY: -23.9 to 6.2 points.
Deepest fall inside the two years: -19.4% to -11.7%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2017-01-06 to 2017-01-27) | 4 | +27.4% | +24.9% to +27.6% | 0 | 4 | +22.3% | 0 |
| class RICH, legacy tier AVOID (2017-02-03 to 2017-12-29) | 48 | +18.7% | +6.0% to +29.4% | 0 | 8 | +8.0% | 40 |
| FY17E $2.07 (2017-01-06 to 2017-06-16) | 24 | +26.2% | +14.3% to +29.4% | 0 | 11 | +10.7% | 13 |
| FY18E $2.21 (2017-06-23 to 2017-12-29) | 28 | +16.3% | +6.0% to +23.3% | 0 | 1 | +6.6% | 27 |
| latest print Q2 FY17 (2017-01-06 to 2017-03-10) | 10 | +27.2% | +24.9% to +29.4% | 0 | 10 | +18.5% | 0 |
| latest print Q3 FY17 (2017-03-17 to 2017-06-16) | 14 | +23.8% | +14.3% to +27.4% | 0 | 1 | +9.6% | 13 |
| latest print Q4 FY17 (2017-06-23 to 2017-09-08) | 12 | +15.1% | +6.0% to +23.3% | 0 | 0 | +2.3% | 12 |
| latest print Q1 FY18 (2017-09-15 to 2017-12-08) | 13 | +15.2% | +9.7% to +20.5% | 0 | 1 | +7.6% | 12 |
| latest print Q2 FY18 (2017-12-15 to 2017-12-29) | 3 | +16.6% | +16.3% to +16.7% | 0 | 0 | +13.4% | 3 |
3y (52 dates with one): 0 of 52 cleared, 4 beat SPY; range +8.1% to +46.4%
1-year total returns: -12.0% to 33.0%. 2-year return less SPY: -18.9 to 9.5 points.
Deepest fall inside the two years: -19.4% to -19.4%.

## What the labels of 2014-2017 suggest (hypotheses only)

- **RICH held on 127 of 170 dates, but so would most calls against the shares.** Only 27 of the 209 dates cleared the hurdle and 39 beat SPY; the median two-year return was +16.8%, 8.6 points behind SPY. CHEAP held on 8 of 29 dates and returned less
  (median +5.1%) than RICH (+19.3%). Against SPY the three classes are the same (-9.4, -8.8 and -8.4 points). The class did not tell good entry points from poor ones, for the third range in a row.
- **One stretch holds most of the good entries.** 25 of the 27 dates that cleared the hurdle lie between 2015-06-19 and 2016-03-11, when the shares were at $34-42; the class was RICH on 28 of those 39 dates. On the other 170 dates 2 cleared it.
- **The distance to the panic floor ordered the dates inside a year, not across the range.** Its rank correlation with the two-year return is -0.35, -0.76, -0.52 and -0.78 in 2014 to 2017, but +0.05 over all four; the price alone shows -0.37. At 15% or less above the floor 4 of 6 dates
  cleared the hurdle, 15-25% above it 17 of 55, 25-40% above it 6 of 90 and beyond that none of 58.
- **The signals said nothing about the return.** The proxy composite has a rank correlation of +0.12 with the two-year return and -0.01 with the return over SPY, the adjusted gap -0.24 and -0.15.
- **RICH and AVOID did not mean a fall.** From June 2016 EPS of $2.07 and $2.21 stood under multiples of 18-23x, and two-year prices landed at BULL on all 56 AVOID dates (median return +20.1%, none cleared the hurdle). RICH landed at BEAR on 19 of 170 dates, CHEAP on 14 of 29.

**What could be used from this, once tested elsewhere:** the floor distance is worth reading against the last year of the same stock rather than against a fixed line, and a tier of AVOID here meant "below the hurdle", not "will fall". Both are
observations on one stock with overlapping two-year windows (about four or five independent ones). They are not evidence for a rule, and neither was used in these models.

# 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31 (NYSE): labels and hypotheses, never inputs. The batch was scored only after its point-in-time build, validation outputs, firewall result and README section were committed and pushed (7cb905a6e3, bea19da0b0), on 2026-12-24. Every date has its
6-month, 1-, 2- and 3-year horizons. The tables come from `retro/generators/orcl/findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +18.7% | -15.0% to +48.9% | 5 | 22 | +11.9% | 26 |
| FY18E $2.21 (2018-01-05 to 2018-06-15) | 24 | +15.7% | -15.0% to +21.1% | 0 | 12 | +14.0% | 12 |
| FY19E $2.21 (2018-06-21 to 2018-12-28) | 28 | +22.9% | +15.3% to +48.9% | 5 | 10 | +11.7% | 14 |
| latest print Q2 FY18 (2018-01-05 to 2018-03-16) | 11 | +11.7% | -15.0% to +18.2% | 0 | 0 | +8.0% | 11 |
| latest print Q3 FY18 (2018-03-21 to 2018-06-15) | 13 | +18.1% | +0.7% to +21.1% | 0 | 12 | +16.2% | 1 |
| latest print Q4 FY18 (2018-06-21 to 2018-09-14) | 13 | +20.4% | +15.4% to +30.3% | 0 | 5 | +10.5% | 8 |
| latest print Q1 FY19 (2018-09-19 to 2018-12-14) | 13 | +24.4% | +15.3% to +34.4% | 3 | 5 | +11.9% | 6 |
| latest print Q2 FY19 (2018-12-19 to 2018-12-28) | 2 | +48.9% | +44.1% to +48.9% | 2 | 0 | +23.0% | 0 |
3y (52 dates with one): 40 of 52 cleared, 40 beat SPY; range +22.2% to +120.9%
1-year total returns: -4.2% to 32.1%. 2-year return less SPY: -21.2 to 13.7 points.
Deepest fall inside the two years: -33.8% to -19.4%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-11-08) | 32 | +41.4% | +24.8% to +72.2% | 23 | 10 | +11.7% | 9 |
| class RICH, legacy tier WATCHLIST (2019-08-02 to 2019-12-27) | 18 | +71.6% | +60.6% to +89.0% | 18 | 18 | +37.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2019-08-23 to 2019-08-30) | 2 | +76.8% | +75.8% to +76.8% | 2 | 2 | +34.8% | 0 |
| FY19E $2.21 (2019-01-04 to 2019-06-14) | 24 | +40.4% | +24.8% to +61.4% | 15 | 6 | +10.0% | 9 |
| FY20E $2.97 (2019-06-21 to 2019-12-27) | 28 | +71.3% | +41.3% to +89.0% | 28 | 24 | +34.4% | 0 |
| latest print Q2 FY19 (2019-01-04 to 2019-03-08) | 10 | +29.3% | +24.8% to +40.5% | 3 | 0 | +10.0% | 7 |
| latest print Q3 FY19 (2019-03-15 to 2019-06-14) | 14 | +48.5% | +29.3% to +61.4% | 12 | 6 | +10.5% | 2 |
| latest print Q4 FY19 (2019-06-21 to 2019-09-06) | 12 | +60.6% | +41.3% to +76.8% | 12 | 8 | +20.8% | 0 |
| latest print Q1 FY20 (2019-09-13 to 2019-12-06) | 13 | +71.3% | +65.0% to +84.7% | 13 | 13 | +36.3% | 0 |
| latest print Q2 FY20 (2019-12-13 to 2019-12-27) | 3 | +75.0% | +71.5% to +89.0% | 3 | 3 | +50.6% | 0 |
3y (52 dates with one): 16 of 52 cleared, 20 beat SPY; range +15.7% to +96.8%
1-year total returns: -11.7% to 23.3%. 2-year return less SPY: -22.7 to 38.4 points.
Deepest fall inside the two years: -33.8% to -28.6%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2020-01-03 to 2020-08-14) | 19 | +48.1% | +30.5% to +68.1% | 18 | 12 | +56.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2020-02-28 to 2020-06-12) | 5 | +58.1% | +33.9% to +70.5% | 5 | 2 | +70.7% | 0 |
| class RICH, legacy tier BUY (2020-03-06 to 2020-03-13) | 2 | +67.0% | +66.2% to +67.0% | 2 | 2 | +78.7% | 0 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-03-20) | 1 | +83.8% | +83.8% to +83.8% | 1 | 0 | +86.2% | 1 |
| class RICH, legacy tier AVOID (2020-07-02 to 2020-12-31) | 26 | +35.9% | +7.0% to +47.6% | 15 | 22 | +36.9% | 4 |
| FY20E $2.97 (2020-01-03 to 2020-06-12) | 24 | +56.6% | +33.9% to +83.8% | 24 | 13 | +61.0% | 1 |
| FY21E $3.08 (2020-06-18 to 2020-12-31) | 29 | +34.8% | +7.0% to +50.5% | 17 | 25 | +38.5% | 4 |
| latest print Q2 FY20 (2020-01-03 to 2020-03-06) | 10 | +58.1% | +40.5% to +68.1% | 10 | 10 | +53.3% | 0 |
| latest print Q3 FY20 (2020-03-13 to 2020-06-12) | 14 | +48.1% | +33.9% to +83.8% | 14 | 3 | +62.1% | 1 |
| latest print Q4 FY20 (2020-06-18 to 2020-09-04) | 12 | +38.3% | +29.3% to +50.5% | 9 | 12 | +50.0% | 0 |
| latest print Q1 FY21 (2020-09-11 to 2020-12-04) | 13 | +37.4% | +7.0% to +47.6% | 7 | 9 | +36.1% | 4 |
| latest print Q2 FY21 (2020-12-11 to 2020-12-31) | 4 | +30.2% | +26.1% to +35.9% | 1 | 4 | +17.3% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +62.1% to +140.5%
1-year total returns: 13.4% to 73.1%. 2-year return less SPY: -16.5 to 33.6 points.
Deepest fall inside the two years: -41.1% to -28.1%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 49 | +30.9% | +6.5% to +51.5% | 23 | 49 | +4.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2021-06-17 to 2021-06-17) | 1 | +65.2% | +65.2% to +65.2% | 1 | 1 | +7.3% | 0 |
| class RICH, legacy tier WATCHLIST (2021-06-25 to 2021-07-02) | 2 | +54.6% | +48.8% to +54.6% | 2 | 2 | +7.1% | 0 |
| FY21E $3.08 (2021-01-08 to 2021-06-11) | 23 | +33.0% | +23.9% to +51.5% | 13 | 23 | +9.9% | 0 |
| FY22E $4.55 (2021-06-17 to 2021-12-31) | 29 | +28.9% | +6.5% to +65.2% | 13 | 29 | +3.8% | 0 |
| latest print Q2 FY21 (2021-01-08 to 2021-03-05) | 9 | +44.9% | +31.2% to +51.5% | 8 | 9 | +20.8% | 0 |
| latest print Q3 FY21 (2021-03-12 to 2021-06-11) | 14 | +30.4% | +23.9% to +35.7% | 5 | 14 | +2.7% | 0 |
| latest print Q4 FY21 (2021-06-17 to 2021-09-10) | 13 | +37.3% | +28.1% to +65.2% | 11 | 13 | +1.9% | 0 |
| latest print Q1 FY22 (2021-09-15 to 2021-12-03) | 12 | +23.9% | +6.5% to +35.9% | 2 | 12 | +6.7% | 0 |
| latest print Q2 FY22 (2021-12-10 to 2021-12-31) | 4 | +21.5% | +9.8% to +24.1% | 0 | 4 | +15.5% | 0 |
3y (52 dates with one): 49 of 52 cleared, 52 beat SPY; range +48.0% to +112.3%
1-year total returns: -31.9% to 44.0%. 2-year return less SPY: 5.0 to 57.7 points.
Deepest fall inside the two years: -41.1% to -31.6%.

## What the labels of 2018-2021 suggest (hypotheses only)

- **RICH did not hold.** It held on 39 of 208 dates. The median two-year return was +34.1%, 10.8 points ahead of SPY; 115 of the 209 dates cleared the hurdle and 142 beat SPY. No date landed at BEAR: 103 at XBULL, 102 at BULL, 4 at BASE. A model that says RICH on every date
  but one cannot be right or wrong about timing; it says that GAAP earnings and a ten-year median multiple of 17-18x did not explain the price of these years.
- **The tier ordered the dates although the class did not.** AVOID (159 dates) returned a median +29.2% and cleared the hurdle on 66. The 50 dates at WATCHLIST, ACCUMULATE or BUY returned +63% to +67% and cleared it on 49, all but one of them RICH.
- **The distance to the panic floor ordered the returns, this time across the range as well.** Its rank correlation with the two-year return is -0.72 (-0.57, -0.81, -0.72 and -0.64 in 2018 to 2021), against SPY -0.31. Up to 25% above the floor 40 of 41 dates cleared the hurdle, 25-40% above it
  49 of 59, 40-60% above it 23 of 87, beyond that 3 of 22. In 2014-2017 the same line ordered the dates inside each year only.
- **The best stretch began when the anchor moved.** All 52 dates from 2019-06-21 to 2020-06-12, the first year on EPS of $2.97, cleared the hurdle (median +65.9%). Of the 52 dates before them, on fiscal 2017's $2.21 because fiscal 2018 was left out, 20 did (median +28.8%).
- **The signals said nothing useful.** The proxy composite has a rank correlation of -0.46 with the two-year return and +0.12 with the return over SPY: the quarters of the best entries looked the weakest.
- **Fiscal 2021's $4.55 held a tax benefit of about $0.76 a share.** The 29 dates on it all beat SPY (median 27 points ahead), but 13 cleared the hurdle.

**What could be used from this, once tested elsewhere:** a floor distance under 25% beside a class of RICH was a good entry in this range, so the two should be read together and not the class alone. It is one stock, in a market that rose, with overlapping two-year windows (about four or five
independent ones), and the floor distance did not order the dates across 2014-2017. It is no evidence for a rule, and it was not used in these models.

# 2022-2026 (hindsight)

The 259 weekly dates from 2022-01-07 to 2026-12-16 (NYSE): labels and hypotheses, never inputs. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (225945df48, d22837a7b3, 3deb78ca37), on 2026-12-24,
with closes to 2026-12-23. The 155 dates to 2024-12-20 have a two-year horizon; the other 104 have none and carry no verdict. The tables come from `retro/generators/orcl/findings_tables.py 2022,2023,2024`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 31 | +108.0% | +20.2% to +184.0% | 29 | 31 | +65.2% | 0 |
| class RICH, legacy tier WATCHLIST (2022-01-21 to 2022-04-01) | 6 | +56.5% | +36.9% to +60.0% | 6 | 6 | +33.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2022-02-11 to 2022-04-14) | 6 | +52.9% | +49.9% to +56.8% | 6 | 6 | +40.7% | 0 |
| class CHEAP, legacy tier BUY (2022-02-18 to 2022-06-10) | 8 | +70.3% | +53.1% to +89.8% | 8 | 8 | +59.4% | 8 |
| class FAIR, legacy tier ACCUMULATE (2022-04-22 to 2022-04-22) | 1 | +54.2% | +54.2% to +54.2% | 1 | 1 | +47.3% | 0 |
| FY22E $4.55 (2022-01-07 to 2022-06-10) | 23 | +56.2% | +20.2% to +89.8% | 21 | 23 | +40.7% | 8 |
| FY23E $2.41 (2022-06-15 to 2022-12-30) | 29 | +113.1% | +69.2% to +184.0% | 29 | 29 | +65.4% | 0 |
| latest print Q2 FY22 (2022-01-07 to 2022-03-04) | 9 | +46.0% | +20.2% to +53.1% | 7 | 9 | +31.1% | 1 |
| latest print Q3 FY22 (2022-03-11 to 2022-06-10) | 14 | +62.7% | +50.4% to +89.8% | 14 | 14 | +53.5% | 7 |
| latest print Q4 FY22 (2022-06-15 to 2022-09-09) | 13 | +91.2% | +69.2% to +106.5% | 13 | 13 | +60.0% | 0 |
| latest print Q1 FY23 (2022-09-14 to 2022-12-09) | 13 | +142.4% | +121.4% to +184.0% | 13 | 13 | +71.0% | 0 |
| latest print Q2 FY23 (2022-12-14 to 2022-12-30) | 3 | +113.1% | +108.0% to +115.7% | 3 | 3 | +71.9% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +59.0% to +393.7%
1-year total returns: -1.0% to 83.5%. 2-year return less SPY: 17.1 to 119.6 points.
Deepest fall inside the two years: -31.6% to -20.8%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | +90.1% | +32.5% to +204.1% | 52 | 52 | +64.0% | 0 |
| FY23E $2.41 (2023-01-06 to 2023-06-09) | 23 | +76.1% | +32.5% to +109.0% | 23 | 23 | +62.6% | 0 |
| FY24E $3.07 (2023-06-14 to 2023-12-29) | 29 | +105.8% | +74.5% to +204.1% | 29 | 29 | +71.3% | 0 |
| latest print Q2 FY23 (2023-01-06 to 2023-03-03) | 9 | +91.7% | +76.1% to +109.0% | 9 | 9 | +65.3% | 0 |
| latest print Q3 FY23 (2023-03-10 to 2023-06-09) | 14 | +58.4% | +32.5% to +84.4% | 14 | 14 | +59.6% | 0 |
| latest print Q4 FY23 (2023-06-14 to 2023-09-08) | 13 | +105.5% | +77.3% to +126.5% | 13 | 13 | +43.4% | 0 |
| latest print Q1 FY24 (2023-09-13 to 2023-12-08) | 13 | +164.3% | +74.5% to +204.1% | 13 | 13 | +78.5% | 0 |
| latest print Q2 FY24 (2023-12-13 to 2023-12-29) | 3 | +88.6% | +87.9% to +90.1% | 3 | 3 | +94.5% | 0 |
3y (51 dates with one): 24 of 52 cleared, 19 beat SPY; range -9.6% to +136.0%
1-year total returns: 12.2% to 73.4%. 2-year return less SPY: 4.5 to 145.8 points.
Deepest fall inside the two years: -45.6% to -20.8%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-12-20) | 51 | +14.2% | -47.1% to +95.8% | 18 | 14 | +49.9% | 33 |
| FY24E $3.07 (2024-01-05 to 2024-06-07) | 23 | +51.0% | +14.1% to +95.8% | 16 | 14 | +78.7% | 7 |
| FY25E $3.71 (2024-06-13 to 2024-12-20) | 28 | -9.9% | -47.1% to +34.3% | 2 | 0 | +20.3% | 26 |
| latest print Q2 FY24 (2024-01-05 to 2024-03-08) | 10 | +47.1% | +29.4% to +95.4% | 8 | 6 | +83.5% | 2 |
| latest print Q3 FY24 (2024-03-13 to 2024-06-07) | 13 | +51.6% | +14.1% to +95.8% | 8 | 8 | +70.0% | 5 |
| latest print Q4 FY24 (2024-06-13 to 2024-09-06) | 13 | +8.0% | -14.5% to +34.3% | 2 | 0 | +45.8% | 11 |
| latest print Q1 FY25 (2024-09-11 to 2024-12-06) | 13 | -24.4% | -47.1% to -2.0% | 0 | 0 | -1.6% | 13 |
| latest print Q2 FY25 (2024-12-11 to 2024-12-20) | 2 | -26.7% | -43.4% to -26.7% | 0 | 0 | -9.6% | 2 |
3y: none yet
1-year total returns: 4.0% to 97.0%. 2-year return less SPY: -69.3 to 49.6 points.
Deepest fall inside the two years: -71.1% to -45.6%.

## 2025 and 2026 (104 dates with 2024-12-27, no two-year horizon yet)

- The 52 dates of 2025 are RICH. Of the 51 with a full year, 5 beat SPY; the median one-year return is -28.4%, 44 points behind it (range -55.3% to +37.7%). Over six months 23 of 52 beat it: the shares went from $128 to $309 and down again inside the year.
- The 20 RICH dates of 2026 with six months behind them (to 2026-06-05): none beat SPY, median -26.2%.
- The 26 CHEAP dates from 2026-06-26 have no horizon of six months at all. Against the close of $117.82 on 2026-12-23 the price is lower for 19 of them and higher for 7. That is no verdict.

## What the labels of 2022-2026 suggest (hypotheses only)

- **RICH failed for two and a half years, then held.** It held on none of the 95 RICH dates of 2022 and 2023, which returned a median of about 90% over two years, and on 33 of the 51 dates of 2024. From June 2024 it held on 26 of 28. The class said the same thing throughout; the price it was said at went from $61 to $192.
- **The eight CHEAP dates of early 2022 all held** (+53% to +90%). They rest on fiscal 2021's $4.55 with its tax benefit. Without that benefit all eight would have been RICH, and wrong.
- **The best entries were at the worst-looking anchor.** The 52 dates on fiscal 2022's $2.41, with the litigation charge in it, returned a median +93% and beat SPY by 47 points. The model called every one RICH at 25-46 times earnings. With the year left out 44 of them would have been CHEAP or FAIR.
  The year passed a test that was fixed before; a charge that is 41% of the year's income before it is the case where that test costs most.
- **The entry price ordered the dates, the model's ratios less so.** The rank correlation of the two-year return with the price is -0.57, with the distance to the panic floor -0.24 (+0.61 in 2022, when the anchor changed inside the year, -0.63 in 2023, -0.59 in 2024).
- **The guided growth of 2026 is untested.** BASE at +32% to +44% a year is what makes the last 26 dates CHEAP by a wide margin; whether revenue growth of that kind reaches GAAP EPS one for one is the open question on those dates.

# Across 2008-2026 (hindsight)

All 991 weekly dates, 2008-01-04 to 2026-12-16; 887 of them have a two-year return. The tables are written by `python3 retro/tools/all_years_summary.py ORCL --tables`, and `--check` proves that they still match the archive.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 346 | 177 (51%) | 57% | +26.2% | -4.1 | 41% |
| FAIR | 17 | 14 (82%) | 53% | +9.3% | -6.9 | 18% |
| RICH | 524 | 199 (38%) | 43% | +29.5% | +3.8 | 54% |
| All | 887 | 390 (44%) |  | +28.1% | -0.9 | 48% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 16.09-23.52 | 51/1/0 | +22.6% | +33.0 | 20 | 51 of 52 |
| 2009 | 14.47-24.95 | 53/0/0 | +54.0% | +23.2 | 44 | 51 of 53 |
| 2010 | 21.83-31.54 | 47/5/0 | +20.0% | -6.5 | 5 | 12 of 52 |
| 2011 | 24.78-35.96 | 52/0/0 | +9.2% | -25.7 | 2 | 2 of 52 |
| 2012 | 25.61-33.94 | 52/0/0 | +34.5% | -9.6 | 35 | 35 of 52 |
| 2013 | 30.14-38.26 | 53/0/0 | +25.6% | -4.3 | 14 | 14 of 53 |
| 2014 | 36.90-46.10 | 21/7/24 | +1.4% | -10.9 | 0 | 30 of 52 |
| 2015 | 36.05-44.37 | 6/2/45 | +27.0% | -3.4 | 15 | 37 of 53 |
| 2016 | 34.12-41.77 | 2/1/49 | +23.0% | -8.4 | 12 | 37 of 52 |
| 2017 | 38.45-51.58 | 0/0/52 | +19.4% | -4.0 | 0 | 40 of 52 |
| 2018 | 43.10-52.97 | 0/0/52 | +18.6% | -2.0 | 5 | 26 of 52 |
| 2019 | 46.71-59.81 | 0/0/52 | +54.5% | +3.4 | 43 | 9 of 52 |
| 2020 | 45.65-65.06 | 1/0/52 | +40.5% | +12.2 | 41 | 5 of 53 |
| 2021 | 60.36-102.63 | 0/0/52 | +31.9% | +28.3 | 26 | 0 of 52 |
| 2022 | 61.07-87.69 | 8/1/43 | +87.0% | +46.2 | 50 | 8 of 52 |
| 2023 | 84.07-126.32 | 0/0/52 | +89.9% | +41.9 | 52 | 0 of 52 |
| 2024 | 102.73-192.29 | 0/0/51 | +14.2% | -28.8 | 18 | 33 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 407 | +25.8% | -5.4 | 36% |
| tier ACCUMULATE | 59 | +20.4% | -6.5 | 39% |
| tier WATCHLIST | 72 | +42.5% | +11.2 | 71% |
| tier AVOID | 349 | +29.9% | +7.7 | 60% |
| price below the EPP floor | 53 | +50.7% | +4.0 | 57% |
| price above the EPP floor | 834 | +27.1% | -1.1 | 48% |
| CHEAP on the highest EPS of the history | 338 | +25.6% | -4.3 | 40% |
| CHEAP on a lower EPS | 8 | +36.5% | +2.8 | 75% |
| label holds in every robustness variant | 677 | +29.4% | +1.3 | 52% |
| label changes in some variant | 210 | +20.1% | -5.3 | 36% |

- **Neither main label beat a constant answer.** The calls were right on 390 of 887 dates (44%). CHEAP was right on 51% of its dates; saying CHEAP on every date would have been right on 57%. RICH was right on 38%, against 43% for RICH on every date. FAIR did better (14 of 17), on dates too few to weigh.
- **The labels came in blocks, not as timing.** CHEAP covers 2008-2013 almost alone and RICH 2014-2024 almost alone. The change of 2014 went with slower signals and a lower BASE more than with the price. In 2021-2023 the RICH label was wrong on every date it was given.
- **Inside a year the distance to the floor did order the dates.** The P/E percentile and the gap to the EPP floor had the right sign in 16 of 17 years each (2022 is the exception for both), but across all dates they say almost nothing (-0.07 and -0.09). Within a year most of that is the entry price itself: a lower price in the same
  year gives a lower ratio and a higher return. The proxy composite of the five signals had the right sign in 7 of 17 years.
- **Below the panic floor** (53 dates in 2008, 2009, 2011, 2012 and 2013) the median return was +50.7% against +27.1% above it, and 41 of 53 cleared the hurdle; only 30 beat SPY. Those dates fall in only five calendar years.
- **The tier did not rank the dates.** BUY returned a median +25.8%, AVOID +29.9%; WATCHLIST did best (+42.5%).
- **What the method could not see.** The GAAP EPS anchor was moved by one-off items three times (fiscal 2018 left out, fiscal 2021 and 2022 kept), and each time the class followed the anchor rather than the business. The revaluation of 2022-2025 came from a cloud business that the ten-year multiples and the thresholds of fiscal 1998-2007 do not know.
  Dates near its top (from September 2024) lost money over two years.

**What could be used from this, once tested elsewhere:** (1) treat the absolute class of a stock whose EPS anchor holds a large one-off as weak evidence, and read it with the item taken out as well; (2) inside one print and one anchor, prefer the dates nearer the EPP floor; (3) do not read RICH as a call to sell on this stock: it was wrong on
62% of its dates. It is one stock, in a market that mostly rose, with overlapping windows: 887 dates are about nine independent two-year periods. None of it was used in these models, and none of it is a rule.
