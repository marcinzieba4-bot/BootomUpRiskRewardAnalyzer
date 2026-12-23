# AMZN retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 AMZN weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed them back into the method or the fact
sheet, and never into another ticker's. The batch was scored on 2026-12-23, after its build, validation outputs, README section and firewall result were committed and pushed
(f866dc04f, e48120c30, 1f7b20ec2). The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should
miss both, FAIR should land within 15 points of SPY. The year tables come from `retro/generators/amzn/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-25) | 4 | +59.4% | +50.8% to +60.7% | 4 | 4 | +13.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-02-01 to 2008-12-26) | 20 | +75.3% | +51.8% to +252.6% | 20 | 20 | +50.2% | 20 |
| class CHEAP, legacy tier BUY (2008-02-29 to 2008-12-12) | 15 | +225.1% | +51.6% to +335.2% | 15 | 15 | +156.3% | 15 |
| class FAIR, legacy tier ACCUMULATE (2008-04-04 to 2008-10-31) | 8 | +71.5% | +52.3% to +188.7% | 8 | 8 | +39.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2008-08-08 to 2008-08-29) | 4 | +56.7% | +44.3% to +59.4% | 4 | 4 | +47.9% | 0 |
| class CHEAP, legacy tier WATCHLIST (2008-09-19 to 2008-09-19) | 1 | +83.1% | +83.1% to +83.1% | 1 | 1 | +54.0% | 1 |
| FY07E $0.45 (FY06's) (2008-01-04 to 2008-01-25) | 4 | +59.4% | +50.8% to +60.7% | 4 | 4 | +13.4% | 0 |
| FY08E $1.12 (FY07's) (2008-02-01 to 2008-12-26) | 48 | +77.5% | +44.3% to +335.2% | 48 | 48 | +50.8% | 36 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +59.4% | +50.8% to +60.7% | 4 | 4 | +13.4% | 0 |
| latest print Q4 2007 (2008-02-01 to 2008-04-18) | 12 | +78.1% | +59.0% to +101.1% | 12 | 12 | +38.0% | 10 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | +62.1% | +51.6% to +77.6% | 13 | 13 | +43.3% | 8 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +75.3% | +44.3% to +225.1% | 13 | 13 | +54.9% | 9 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +252.6% | +188.7% to +335.2% | 10 | 10 | +170.1% | 9 |

Three years: all 52 dates cleared the hurdle and beat SPY (+108.2% to +424.4%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2009-01-02 to 2009-02-27) | 5 | +231.1% | +164.4% to +265.9% | 5 | 5 | +152.5% | 5 |
| class CHEAP, legacy tier BUY (2009-01-23 to 2009-03-06) | 5 | +192.0% | +178.3% to +250.4% | 5 | 5 | +141.5% | 5 |
| class FAIR, legacy tier ACCUMULATE (2009-03-13 to 2009-03-27) | 3 | +142.5% | +131.3% to +144.9% | 3 | 3 | +114.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2009-04-03 to 2009-09-11) | 18 | +150.0% | +110.5% to +181.2% | 18 | 18 | +110.7% | 0 |
| class RICH, legacy tier AVOID (2009-04-24 to 2009-12-31) | 22 | +115.1% | +28.0% to +165.1% | 20 | 22 | +82.5% | 0 |
| FY08E $1.12 (FY07's) (2009-01-02 to 2009-01-23) | 4 | +250.4% | +231.1% to +265.9% | 4 | 4 | +173.9% | 4 |
| FY09E $1.49 (FY08's) (2009-01-30 to 2009-12-31) | 49 | +140.8% | +28.0% to +199.2% | 47 | 49 | +100.7% | 6 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +250.4% | +231.1% to +265.9% | 4 | 4 | +173.9% | 4 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | +164.4% | +130.4% to +199.2% | 12 | 12 | +118.1% | 6 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +148.0% | +115.1% to +181.2% | 13 | 13 | +99.2% | 0 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +147.0% | +110.5% to +166.3% | 13 | 13 | +106.9% | 0 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +43.9% | +28.0% to +98.1% | 9 | 11 | +48.8% | 0 |

Three years: all 53 dates cleared the hurdle and beat SPY (+70.4% to +267.5%).

## What the labels suggest (hypotheses only)

- **Nearly every date was a good entry, whatever the class.** 103 of 105 dates cleared the two-year hurdle and all 105 beat SPY (median return +121.8%). So the call "held" on
  every CHEAP date (46 of 46) and on no FAIR (0 of 33) or RICH (0 of 26) date. That says how the stock did, not that the classes worked.
- **CHEAP did not beat FAIR.** Median two-year returns: CHEAP +127.3%, FAIR +137.6%, RICH +82.9%. RICH was the weakest group, but even it beat SPY by a median 69 points.
- **RICH hid two different situations.** In January 2008 it rested on FY2006's $0.45; one print later the EPS in force was $1.12. In 2009 it rested on FY2008's $1.49, a completed
  year's EPS under a stock priced on growth. The two dates that missed the hurdle are the last two (2009-12-24 and 2009-12-31, 90-93x).
- **The multiple ranked returns, the composite did not.** Rank correlation with the two-year return: P/E -0.91, adjusted gap +0.32, proxy composite -0.35. The best entries
  were October 2008 to January 2009 at 34-51x. Neighbouring weeks overlap, so this is close to one episode, not 105 tests.
- **A CHEAP call was no protection on the way.** Dates to August 2008 later drew down 57-61% (low of $35.03 on 2008-11-20), most of them CHEAP or FAIR.
- **Dates on which all robustness variants agreed held less often** (5 of 21; 16 of them are RICH) than dates with two states (38 of 56). Dates with three states held on 3 of 28.
- **Landing.** The two-year price fell nearest BULL on 58 dates, BASE on 25 and XBULL on 22, never BEAR. BEAR's -43.9% a year comes from FY2004's tax benefit leaving the base.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile that `retro_tool outcome` copies into each file. Label only.

# 2010-2013 (209 dates)

Scored on 2026-12-23, after the range's build, validation outputs, README section and firewall result were committed and pushed. Same definitions as above; the tables come from
`retro/generators/amzn/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-12-31) | 17 | +40.7% | +36.2% to +66.5% | 17 | 17 | +28.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-01-29 to 2010-08-27) | 23 | +77.0% | +39.8% to +100.3% | 23 | 23 | +64.5% | 23 |
| class RICH, legacy tier ACCUMULATE (2010-03-12 to 2010-04-30) | 3 | +50.2% | +39.1% to +69.1% | 3 | 3 | +47.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2010-04-01 to 2010-04-01) | 1 | +53.6% | +53.6% to +53.6% | 1 | 1 | +51.0% | 0 |
| class RICH, legacy tier WATCHLIST (2010-04-09 to 2010-10-01) | 7 | +64.0% | +30.5% to +80.5% | 5 | 7 | +41.5% | 0 |
| class CHEAP, legacy tier BUY (2010-07-02 to 2010-07-02) | 1 | +110.1% | +110.1% to +110.1% | 1 | 1 | +87.1% | 1 |
| FY09E $1.49 (FY08's) (2010-01-08 to 2010-01-22) | 3 | +40.3% | +36.8% to +57.2% | 3 | 3 | +54.5% | 0 |
| FY10E $2.04 (FY09's) (2010-01-29 to 2010-12-31) | 49 | +58.5% | +30.5% to +110.1% | 47 | 49 | +51.0% | 24 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +40.3% | +36.8% to +57.2% | 3 | 3 | +54.5% | 0 |
| latest print Q4 2009 (2010-01-29 to 2010-04-16) | 12 | +51.3% | +30.5% to +59.9% | 11 | 12 | +53.0% | 7 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +77.0% | +31.1% to +110.1% | 12 | 13 | +64.0% | 11 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | +80.5% | +48.3% to +100.3% | 13 | 13 | +50.2% | 6 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +39.4% | +36.2% to +44.2% | 11 | 11 | +23.1% | 0 |

Three years: all 52 dates cleared the hurdle and beat SPY (+85.1% to +160.0%).

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-11-11) | 8 | +44.7% | +23.7% to +65.7% | 6 | 5 | +19.5% | 2 |
| class FAIR, legacy tier WATCHLIST (2011-01-28 to 2011-04-15) | 8 | +49.7% | +45.2% to +61.4% | 8 | 8 | +34.8% | 0 |
| class RICH, legacy tier WATCHLIST (2011-02-11 to 2011-12-09) | 31 | +40.5% | +29.4% to +106.5% | 28 | 24 | +26.1% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2011-03-18 to 2011-12-30) | 4 | +127.3% | +59.4% to +127.3% | 4 | 4 | +66.5% | 4 |
| class FAIR, legacy tier ACCUMULATE (2011-08-19 to 2011-08-19) | 1 | +59.6% | +59.6% to +59.6% | 1 | 1 | +47.2% | 1 |
| FY10E $2.04 (FY09's) (2011-01-07 to 2011-01-21) | 3 | +44.7% | +44.5% to +53.4% | 3 | 3 | +19.5% | 0 |
| FY11E $2.53 (FY10's) (2011-01-28 to 2011-12-30) | 49 | +44.6% | +23.7% to +127.3% | 44 | 39 | +29.7% | 7 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +44.7% | +44.5% to +53.4% | 3 | 3 | +19.5% | 0 |
| latest print Q4 2010 (2011-01-28 to 2011-04-21) | 13 | +47.8% | +35.9% to +61.4% | 13 | 13 | +32.3% | 1 |
| latest print Q1 2011 (2011-04-28 to 2011-07-22) | 13 | +34.8% | +29.4% to +50.7% | 10 | 13 | +24.6% | 0 |
| latest print Q2 2011 (2011-07-28 to 2011-10-21) | 13 | +39.4% | +23.7% to +59.6% | 11 | 3 | +24.3% | 3 |
| latest print Q3 2011 (2011-10-27 to 2011-12-30) | 10 | +100.1% | +63.0% to +127.3% | 10 | 10 | +50.1% | 3 |

Three years: 37 of 52 dates cleared the hurdle and 31 beat SPY (+25.0% to +134.1%).

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2012-01-06 to 2012-01-27) | 3 | +109.3% | +97.7% to +115.6% | 3 | 3 | +59.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-13 to 2012-01-13) | 1 | +119.1% | +119.1% to +119.1% | 1 | 1 | +69.4% | 1 |
| class RICH, legacy tier AVOID (2012-02-02 to 2012-12-28) | 48 | +38.7% | +16.7% to +102.0% | 34 | 15 | +47.6% | 14 |
| FY11E $2.53 (FY10's) (2012-01-06 to 2012-01-27) | 4 | +115.6% | +97.7% to +119.1% | 4 | 4 | +64.1% | 1 |
| FY12E $1.37 (FY11's) (2012-02-02 to 2012-12-28) | 48 | +38.7% | +16.7% to +102.0% | 34 | 15 | +47.6% | 14 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +115.6% | +97.7% to +119.1% | 4 | 4 | +64.1% | 1 |
| latest print Q4 2011 (2012-02-02 to 2012-04-20) | 12 | +95.8% | +65.4% to +102.0% | 12 | 12 | +72.1% | 0 |
| latest print Q1 2012 (2012-04-27 to 2012-07-20) | 13 | +46.7% | +28.4% to +58.5% | 12 | 3 | +50.8% | 1 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +30.7% | +24.8% to +38.3% | 6 | 0 | +39.0% | 7 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +31.4% | +16.7% to +45.5% | 4 | 0 | +41.9% | 6 |

Three years: 51 of 52 dates cleared the hurdle and 49 beat SPY (+51.6% to +189.6%).

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 53 | +63.9% | +6.8% to +88.2% | 49 | 47 | +23.9% | 4 |
| FY12E $1.37 (FY11's) (2013-01-04 to 2013-01-25) | 4 | +10.8% | +6.8% to +19.1% | 0 | 0 | +23.1% | 4 |
| FY13E $1.37 (FY11's) (2013-01-31 to 2013-12-31) | 49 | +64.8% | +33.5% to +88.2% | 49 | 47 | +24.2% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +10.8% | +6.8% to +19.1% | 0 | 0 | +23.1% | 4 |
| latest print Q4 2012 (2013-01-31 to 2013-04-19) | 12 | +43.1% | +33.5% to +46.8% | 12 | 10 | +22.9% | 0 |
| latest print Q1 2013 (2013-04-26 to 2013-07-19) | 13 | +58.2% | +44.2% to +74.7% | 13 | 13 | +27.1% | 0 |
| latest print Q2 2013 (2013-07-26 to 2013-10-18) | 13 | +73.5% | +65.9% to +86.6% | 13 | 13 | +25.1% | 0 |
| latest print Q3 2013 (2013-10-25 to 2013-12-31) | 11 | +72.8% | +64.8% to +88.2% | 11 | 11 | +17.5% | 0 |

Three years: all 53 dates cleared the hurdle and beat SPY (+86.3% to +173.2%).

## What the 2010-2013 labels suggest (hypotheses only)

| Group | Dates | Median 2-yr total return | Median vs SPY | Cleared hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP, all | 29 | +80.2% | +51.7 points | 29 | 29 | 29 |
| FAIR, all | 13 | +59.1% | +29.9 points | 13 | 13 | 1 |
| RICH, all | 167 | +44.5% | +17.2 points | 142 | 118 | 20 |
| RICH, to 2012-01-27 | 66 | +41.4% | +17.5 points | 59 | 56 | 2 |
| RICH, from 2012-02-02 (on FY2011's $1.37) | 101 | +50.9% | +7.9 points | 83 | 62 | 18 |

- **The classes ranked the returns, unlike in 2008-2009.** CHEAP beat FAIR and FAIR beat RICH, on the median return and against SPY. All 29 CHEAP dates cleared the hurdle and beat SPY.
- **The RICH call itself was mostly wrong.** It held on 20 of 167 dates: the stock still returned a median +44.5% over two years. RICH meant a smaller gain, not a loss: no date of the range lost
  money over two years (lowest +6.8%).
- **The ranking worked only while the EPS in force meant something.** To January 2012 the P/E ranked the two-year return at -0.57 and the adjusted gap at +0.69 (108 dates). From February 2012,
  on $1.37, they rank at +0.17 and -0.15 (101 dates), and all 101 dates carry one class. A completed year's EPS under a company spending its margin away gives no signal.
- **The weak entries form one block.** The 49 dates that failed to beat SPY all fall between 2011-08-12 and 2013-03-01, and most of the 25 that missed the hurdle between September 2012 and January 2013. Their
  two-year windows end in 2013 to early 2015. The dates just after, from 2013-03-08, all beat SPY.
- **Drawdown.** 183 of 209 dates fell more than 25% from a peak inside two years, never more than 29.8%.
- **Landing.** The two-year price fell nearest BULL on 134 dates, XBULL on 39 and BASE on 36, never BEAR.
- **Robustness.** Calls held on 20 of 133 dates where all variants agreed, 26 of 60 with two states and 4 of 16 with three. Agreement was not a sign of a better call.
- **Few independent tests.** Neighbouring weeks overlap by almost their whole window: this is a handful of episodes of one stock.
- **The kind held:** DURABLE then and in the 2026 profile (risk 2, now 1). Label only.
