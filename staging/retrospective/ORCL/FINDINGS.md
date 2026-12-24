# ORCL retrospective findings (hindsight)

The range 2010-2013 has its own part below. Patterns seen in `outcome.json` for the 105 ORCL weekly dates from 2008-01-04 to 2009-12-31 (Oracle Corporation, NASDAQ: ORCL). They are **labels and hypotheses**: never feed them back into the method or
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
