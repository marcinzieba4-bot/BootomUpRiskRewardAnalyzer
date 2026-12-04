# AWK 2009-02-27 to 2009-12-31: findings (HINDSIGHT)

**Hindsight.** Everything below comes from `outcome.json` (labels), computed after the build, validation, README section and firewall
were committed and pushed. These are hypotheses for the live model, never inputs: nothing here may feed `retro/facts/AWK.json`,
`retro/build_awk.py`, the engine or any rule (retro/README.md, "The one rule"). Tables: `retro/generators/awk/findings_tables.py 2009`.
Every date has a 2-year and a 3-year horizon. The 60 refused dates of 2008-01-04 to 2009-02-20 have no model and no outcome. One stock's
point returns depend on where the price happened to be; read the m12-24 average-price column first.

## What the series says

- **Every built date was a good entry.** All 45 dates cleared the 15%/yr hurdle over two years (+43.5% to +82.5% total) and over three
  (+77.2% to +115.0%), 40 beat SPY over two years, all 45 over three. The worst drawdown inside two years was only -14% to -17%. The
  scenario landing was XBULL on 43 dates and BULL on 2. So the classes sorted good entries from better ones, not good from bad.
- **CHEAP held, RICH missed.** The 28 CHEAP dates (all of February-July 2009 and five in the autumn) returned a median +65.7% (m12-24
  average +36.5%) and the call held on all 28. The 17 RICH dates returned a median of about +51% and the call held on none: RICH here
  meant a price a turn or two above the median of a window under two years long, on a regulated utility whose earnings kept growing.
- **The five early dates that trailed SPY** (2009-02-27 to 2009-03-27) are the market's March 2009 low: AWK fell less (its beta was
  0.5) and rose less than the index, though each still returned +56% to +75%.
- **Profile drift:** the live profile reads American Water as DURABLE, risk 1 ("Regulated water utility, bond proxy"); every built date
  read DURABLE, risk 2. No drift in kind.

## Hypotheses (to test on other tickers and periods, never to fold back here)

1. **A P/E window under two years cannot tell RICH from FAIR on a steady compounder.** The window's median (18x) carried the crisis
   prices of late 2008 and early 2009, so an ordinary recovery multiple read RICH. A test: on other listings inside the window (PM, V,
   AVGO, META), compare classes on dates with a window under two years against the same rule once the window passes three.
2. **The goodwill impairment reading was decisive and is now tempting to defend on outcomes.** Read as recurring, it would have built no
   date; the company's figure built 45 good entries. That comparison is hindsight and is not a reason to keep or change the reading.
3. **Rule T from four years under a private owner set tight bands** (revenue XBULL at +7%, the O&M gap's BULL at 0pp): the margins and
   gaps scored BULL or XBULL on most 2009 quarters. Whether thresholds from pre-listing years are too easy is worth a cross-ticker look.

## Tables

```

## 2009 (45 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-02-27 to 2009-11-06) | 28 | +65.7% | +50.8% to +82.5% | 28 | 23 | +36.5% | 28 |
| class RICH, legacy tier BUY (2009-08-07 to 2009-11-20) | 11 | +55.2% | +44.2% to +63.5% | 11 | 11 | +35.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-11-27 to 2009-12-11) | 3 | +48.8% | +43.5% to +52.1% | 3 | 3 | +29.4% | 0 |
| class RICH, legacy tier WATCHLIST (2009-12-18 to 2009-12-31) | 3 | +50.0% | +47.3% to +51.1% | 3 | 3 | +28.5% | 0 |
| FY09E $1.10 (FY08's) (2009-02-27 to 2009-12-31) | 45 | +61.2% | +43.5% to +82.5% | 45 | 40 | +34.6% | 28 |
| latest print Q4 2008 (2009-02-27 to 2009-05-01) | 10 | +63.6% | +56.2% to +76.7% | 10 | 5 | +28.7% | 10 |
| latest print Q1 2009 (2009-05-07 to 2009-07-31) | 13 | +68.9% | +50.8% to +82.5% | 13 | 13 | +36.5% | 13 |
| latest print Q2 2009 (2009-08-07 to 2009-11-06) | 14 | +57.6% | +44.2% to +69.6% | 14 | 14 | +38.2% | 5 |
| latest print Q3 2009 (2009-11-10 to 2009-12-31) | 8 | +51.1% | +43.5% to +63.5% | 8 | 8 | +29.4% | 0 |
3y (45 dates with one): 45 of 45 cleared, 45 beat SPY; range +77.2% to +115.0%
1y range 11.1 32.2 excess 2y -28.3 48.5
drawdown -16.5 -14.2
landing {'BULL': 2, 'XBULL': 43}
```


# AWK 2010-2013 (HINDSIGHT: labels, never inputs)

Written after the 2010-2013 build, validation outputs, README section ("AWK 2010-2013") and firewall result were committed and pushed,
from the 209 `outcome.json` files of 2010-01-08 to 2013-12-31 (`findings_tables.py 2010,2011,2012,2013`, which reads only those years).
The 2008-2009 sections of this file were not opened in this session. Nothing here may feed a fact sheet, a builder or a rule.

**Every date's 2-year total return cleared the 15%/yr hurdle but 12 (all RICH), and the class ordered the returns.** CHEAP (119 dates):
median 2-year total return +52.6% (+32.8% to +82.1%), all 119 cleared the hurdle, 91 beat SPY, median excess +22.4 points, the call held
on all 119. FAIR (8): median +48.7%, all cleared, 4 beat SPY. RICH (82): median +38.9% (+23.9% to +65.6%), 70 cleared, 44 beat SPY,
median excess +0.2 points, the call (a fall or a lag) held on 10. The call held on 133 of 209. The scenario landing was BULL on 112
dates and XBULL on 97, never BASE or below: the 2-year returns imply about 11-35%/yr while BEAR sat at the 0% cap.

**What looks like signal, as hypotheses:** the EPS guides moved the class (without them, 109 classes move, mostly CHEAP to RICH; the
sensitivity was run before any outcome) and the CHEAP dates' median return beat every RICH group's in 2010,
2011 and 2013 (in 2012 the four RICH dates of May-July, a median +46.1%, beat CHEAP's +43.3%); the RICH
dates of 2011-2013, priced at 17-20x the guide against a 16-17x window median, still cleared the hurdle on most dates, so the
multiple's position in the stock's own short window said more about relative than absolute return. 2010's eight RICH dates (FY08's
$1.10 still current before the first guide) returned +46% to +66%: the rollover anchor, not the price, made them RICH.

**What the period may flatter:** a regulated utility in a falling-rate market with a re-rating from about 15x to 20x; the hurdle and SPY
comparisons rest on one stock and four overlapping years of 2-year windows (about 4 independent observations), and the 3-year windows
of 2010-2013 dates end in 2013-2016. The class says little about magnitude: the worst RICH date still returned +23.9% over two years.
The profile drift is DURABLE/2 then and DURABLE/1 in the 2026 review ("Regulated water utility, bond proxy"), a label only.


## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2010-01-08 to 2010-02-19) | 3 | +49.1% | +46.3% to +55.6% | 3 | 3 | +28.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2010-01-22 to 2010-02-26) | 5 | +61.6% | +57.1% to +65.6% | 5 | 5 | +34.4% | 0 |
| class CHEAP, legacy tier BUY (2010-03-02 to 2010-12-31) | 44 | +66.3% | +53.6% to +82.1% | 44 | 44 | +43.9% | 44 |
| FY09E $1.10 (FY08's) (2010-01-08 to 2010-02-26) | 8 | +60.4% | +46.3% to +65.6% | 8 | 8 | +34.0% | 0 |
| FY10E $1.35 (guide) (2010-03-02 to 2010-04-30) | 9 | +65.5% | +62.3% to +71.9% | 9 | 9 | +43.2% | 9 |
| FY10E $1.365 (guide) (2010-05-06 to 2010-07-30) | 13 | +76.3% | +64.2% to +82.1% | 13 | 13 | +50.7% | 13 |
| FY10E $1.47 (guide) (2010-08-06 to 2010-12-31) | 22 | +61.9% | +53.6% to +78.2% | 22 | 22 | +42.8% | 22 |
| latest print Q3 2009 (2010-01-08 to 2010-02-26) | 8 | +60.4% | +46.3% to +65.6% | 8 | 8 | +34.0% | 0 |
| latest print Q4 2009 (2010-03-02 to 2010-04-30) | 9 | +65.5% | +62.3% to +71.9% | 9 | 9 | +43.2% | 9 |
| latest print Q1 2010 (2010-05-06 to 2010-07-30) | 13 | +76.3% | +64.2% to +82.1% | 13 | 13 | +50.7% | 13 |
| latest print Q2 2010 (2010-08-06 to 2010-10-29) | 13 | +65.8% | +60.9% to +78.2% | 13 | 13 | +43.6% | 13 |
| latest print Q3 2010 (2010-11-05 to 2010-12-31) | 9 | +58.1% | +53.6% to +61.5% | 9 | 9 | +39.6% | 9 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +75.2% to +125.2%
1y range 15.3 54.7 excess 2y 27.5 54.5
drawdown -16.5 -16.5

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-10-14) | 33 | +51.0% | +39.3% to +63.0% | 33 | 29 | +32.1% | 33 |
| class FAIR, legacy tier ACCUMULATE (2011-02-04 to 2011-02-25) | 3 | +50.3% | +50.3% to +54.6% | 3 | 3 | +33.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-02-18 to 2011-02-18) | 1 | +47.5% | +47.5% to +47.5% | 1 | 1 | +29.1% | 0 |
| class RICH, legacy tier BUY (2011-04-29 to 2011-12-16) | 12 | +44.6% | +37.6% to +48.3% | 12 | 4 | +31.5% | 0 |
| class FAIR, legacy tier BUY (2011-11-25 to 2011-11-25) | 1 | +48.4% | +48.4% to +48.4% | 1 | 0 | +36.0% | 1 |
| class RICH, legacy tier ACCUMULATE (2011-12-23 to 2011-12-30) | 2 | +38.9% | +36.5% to +38.9% | 2 | 0 | +28.5% | 0 |
| FY10E $1.47 (guide) (2011-01-07 to 2011-02-11) | 6 | +54.6% | +50.3% to +57.2% | 6 | 6 | +37.8% | 4 |
| FY10E $1.53 (guide) (2011-02-18 to 2011-02-25) | 2 | +50.3% | +47.5% to +50.3% | 2 | 2 | +31.7% | 0 |
| FY11E $1.70 (guide) (2011-03-01 to 2011-09-16) | 29 | +50.4% | +38.5% to +63.0% | 29 | 27 | +31.4% | 26 |
| FY11E $1.785 (guide) (2011-09-23 to 2011-12-30) | 15 | +43.6% | +36.5% to +48.4% | 15 | 2 | +31.5% | 4 |
| latest print Q3 2010 (2011-01-07 to 2011-02-25) | 8 | +54.3% | +47.5% to +57.2% | 8 | 8 | +36.6% | 4 |
| latest print Q4 2010 (2011-03-01 to 2011-04-29) | 9 | +53.3% | +47.2% to +55.8% | 9 | 9 | +31.2% | 8 |
| latest print Q1 2011 (2011-05-06 to 2011-07-29) | 13 | +47.6% | +39.3% to +60.7% | 13 | 13 | +31.0% | 13 |
| latest print Q2 2011 (2011-08-05 to 2011-10-28) | 13 | +44.5% | +38.5% to +63.0% | 13 | 6 | +34.0% | 8 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +40.2% | +36.5% to +48.4% | 9 | 1 | +30.4% | 1 |
3y (52 dates with one): 52 of 52 cleared, 48 beat SPY; range +66.4% to +94.8%
1y range 15.4 42.2 excess 2y -14.3 36.4
drawdown -16.5 -7.8

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2012-01-06 to 2012-07-27) | 6 | +37.9% | +32.5% to +41.9% | 6 | 0 | +25.1% | 0 |
| class RICH, legacy tier WATCHLIST (2012-01-27 to 2012-02-24) | 5 | +31.0% | +30.6% to +35.5% | 2 | 0 | +22.3% | 3 |
| class CHEAP, legacy tier BUY (2012-02-28 to 2012-12-28) | 34 | +43.3% | +32.8% to +52.6% | 34 | 12 | +24.4% | 34 |
| class FAIR, legacy tier BUY (2012-05-04 to 2012-06-01) | 3 | +46.2% | +40.9% to +48.7% | 3 | 0 | +25.0% | 3 |
| class RICH, legacy tier BUY (2012-05-11 to 2012-07-06) | 4 | +46.1% | +41.1% to +49.4% | 4 | 1 | +25.3% | 0 |
| FY11E $1.785 (guide) (2012-01-06 to 2012-02-24) | 8 | +35.1% | +30.6% to +36.7% | 5 | 0 | +23.1% | 3 |
| FY12E $1.95 (guide) (2012-02-28 to 2012-07-27) | 22 | +41.6% | +36.5% to +51.0% | 22 | 8 | +24.4% | 15 |
| FY12E $2.17 (guide) (2012-08-03 to 2012-12-28) | 22 | +43.8% | +32.8% to +52.6% | 22 | 5 | +24.6% | 22 |
| latest print Q3 2011 (2012-01-06 to 2012-02-24) | 8 | +35.1% | +30.6% to +36.7% | 5 | 0 | +23.1% | 3 |
| latest print Q4 2011 (2012-02-28 to 2012-04-27) | 9 | +40.2% | +36.5% to +44.0% | 9 | 7 | +23.5% | 9 |
| latest print Q1 2012 (2012-05-04 to 2012-07-27) | 13 | +46.1% | +37.9% to +51.0% | 13 | 1 | +25.0% | 6 |
| latest print Q2 2012 (2012-08-03 to 2012-11-02) | 14 | +39.9% | +32.8% to +52.4% | 14 | 5 | +22.0% | 14 |
| latest print Q3 2012 (2012-11-09 to 2012-12-28) | 8 | +46.9% | +44.2% to +52.6% | 8 | 0 | +26.2% | 8 |
3y (52 dates with one): 46 of 52 cleared, 39 beat SPY; range +46.6% to +80.6%
1y range 8.2 31.5 excess 2y -12.0 6.8
drawdown -10.0 -10.0

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-02-15) | 7 | +46.9% | +40.4% to +56.7% | 7 | 6 | +26.1% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2013-02-22 to 2013-02-22) | 1 | +41.4% | +41.4% to +41.4% | 1 | 0 | +24.4% | 1 |
| class RICH, legacy tier BUY (2013-02-28 to 2013-12-20) | 24 | +38.6% | +26.4% to +48.5% | 21 | 17 | +28.8% | 3 |
| class RICH, legacy tier ACCUMULATE (2013-03-28 to 2013-12-31) | 21 | +35.3% | +23.9% to +49.1% | 15 | 14 | +22.7% | 4 |
| FY12E $2.17 (guide) (2013-01-04 to 2013-02-22) | 8 | +46.9% | +40.4% to +56.7% | 8 | 6 | +26.1% | 8 |
| FY13E $2.20 (guide) (2013-02-28 to 2013-11-01) | 36 | +36.2% | +23.9% to +45.8% | 27 | 22 | +25.1% | 7 |
| FY13E $2.195 (guide) (2013-11-08 to 2013-12-31) | 9 | +45.2% | +35.6% to +49.1% | 9 | 9 | +28.3% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-02-22) | 8 | +46.9% | +40.4% to +56.7% | 8 | 6 | +26.1% | 8 |
| latest print Q4 2012 (2013-02-28 to 2013-05-03) | 10 | +36.2% | +33.2% to +43.1% | 10 | 5 | +23.2% | 0 |
| latest print Q1 2013 (2013-05-09 to 2013-08-02) | 13 | +29.7% | +23.9% to +38.4% | 5 | 4 | +24.9% | 7 |
| latest print Q2 2013 (2013-08-09 to 2013-11-01) | 13 | +39.9% | +27.6% to +45.8% | 12 | 13 | +28.0% | 0 |
| latest print Q3 2013 (2013-11-08 to 2013-12-31) | 9 | +45.2% | +35.6% to +49.1% | 9 | 9 | +28.3% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +65.9% to +119.8%
1y range 10.1 31.6 excess 2y -9.1 33.9
drawdown -15.2 -10.0
landing {'XBULL': 97, 'BULL': 112}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Regulated water utility, bond proxy"}}'}
no 2-year horizon yet: 0 [] []
1y 2010 CHEAP: 44 dates, median +32.6%, beat SPY 44
1y 2010 RICH: 8 dates, median +24.0%, beat SPY 6
1y 2011 CHEAP: 33 dates, median +24.9%, beat SPY 32
1y 2011 FAIR: 5 dates, median +27.8%, beat SPY 5
1y 2011 RICH: 14 dates, median +23.9%, beat SPY 13
1y 2012 CHEAP: 34 dates, median +16.9%, beat SPY 11
1y 2012 FAIR: 3 dates, median +24.4%, beat SPY 1
1y 2012 RICH: 15 dates, median +19.7%, beat SPY 9
1y 2013 CHEAP: 8 dates, median +13.7%, beat SPY 0
1y 2013 RICH: 45 dates, median +21.7%, beat SPY 23


# AWK 2014-2017 (HINDSIGHT: labels, never inputs)

Written after the 2014-2017 build, validation outputs, README section ("AWK 2014-2017") and firewall result were committed and pushed,
from the 209 `outcome.json` files of 2014-01-03 to 2017-12-29 (`findings_tables.py 2014,2015,2016,2017`, which reads only those years).
The 2008-2013 sections of this file were not opened while building the range. Nothing here may feed a fact sheet, a builder or a rule.

**The class said RICH on 206 of 209 dates, and the stock cleared the 15%/yr hurdle on 163 of them anyway.** The three non-RICH dates
(FAIR 2014-02-28 and 2014-05-09, CHEAP 2014-03-07) returned +50.3% to +66.4% over two years, but so did the RICH dates around them.
RICH dates: 160 of 206 cleared the hurdle and 162 beat SPY; the call (a fall or a lag) held on 40 of them, all in 2016, the
only year whose 2-year windows (to 2018) lagged: 2016's 52 dates returned a median +24.1% (+5.4% to +51.8%), 9 cleared, 8 beat SPY.
The call held on 41 of 209. The scenario landing was XBULL on all 209 (2-year returns of +5.4% to +80.5%, against a BEAR at the 0% cap and a
BASE near the revenue growth).

**What looks like signal, as hypotheses:** the multiple's position in its own window from the 2008 listing kept rising (19x to 30x the
guide against a 17-18x median, the 77th to 100th percentile), so the class could not tell a re-rating that continued (2014-2015, 2017:
medians +44% to +64%) from one that paused (2016); within 2016 the dates priced highest against the guide (FY16E $2.80, 2016-02-26 to
2016-10-28, 25-29x) did worst (median +20.9%, 1 of 36 cleared), and the year's 1-year returns beat SPY on 12 of 52 dates. The EPS
guides moved no class (0 without them; 30 tiers), and the one-off readings moved 15 classes, all from FY2013, none of which the
outcome separates (2014's FAIR and CHEAP dates did as well as their RICH neighbours).

**What the period may flatter:** a regulated water utility in a falling-rate market whose multiple re-rated through the whole range;
four overlapping years of 2-year windows (about 4 independent observations) on one stock; the 3-year windows end in 2017-2020, and the
2016 lag recovered by three years (45 of 52 cleared). The profile drift is DURABLE/2 then and DURABLE/1 in the 2026 review ("Regulated
water utility, bond proxy"), a label only.

## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2014-01-03 to 2014-01-17) | 2 | +51.7% | +50.2% to +51.7% | 2 | 2 | +31.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2014-01-10 to 2014-05-02) | 13 | +56.9% | +48.2% to +66.3% | 13 | 13 | +25.9% | 0 |
| class RICH, legacy tier WATCHLIST (2014-02-21 to 2014-10-17) | 22 | +64.5% | +48.3% to +80.5% | 22 | 22 | +32.2% | 0 |
| class FAIR, legacy tier ACCUMULATE (2014-02-28 to 2014-05-09) | 2 | +66.4% | +50.3% to +66.4% | 2 | 2 | +26.8% | 0 |
| class CHEAP, legacy tier BUY (2014-03-07 to 2014-03-07) | 1 | +57.7% | +57.7% to +57.7% | 1 | 1 | +25.9% | 1 |
| class RICH, legacy tier AVOID (2014-08-29 to 2014-12-26) | 12 | +44.4% | +40.2% to +54.4% | 12 | 12 | +34.5% | 0 |
| FY13E $2.195 (guide) (2014-01-03 to 2014-02-21) | 8 | +55.2% | +48.2% to +57.8% | 8 | 8 | +29.7% | 0 |
| FY14E $2.40 (guide) (2014-02-28 to 2014-10-31) | 36 | +59.3% | +41.0% to +80.5% | 36 | 36 | +30.0% | 1 |
| FY14E $2.41 (guide) (2014-11-07 to 2014-12-26) | 8 | +44.4% | +40.2% to +46.5% | 8 | 8 | +36.3% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-02-21) | 8 | +55.2% | +48.2% to +57.8% | 8 | 8 | +29.7% | 0 |
| latest print Q4 2013 (2014-02-28 to 2014-05-02) | 10 | +57.7% | +50.3% to +66.3% | 10 | 10 | +25.5% | 1 |
| latest print Q1 2014 (2014-05-09 to 2014-08-01) | 13 | +67.6% | +58.0% to +80.5% | 13 | 13 | +26.8% | 0 |
| latest print Q2 2014 (2014-08-08 to 2014-10-31) | 13 | +55.1% | +41.0% to +67.6% | 13 | 13 | +36.6% | 0 |
| latest print Q3 2014 (2014-11-07 to 2014-12-26) | 8 | +44.4% | +40.2% to +46.5% | 8 | 8 | +36.3% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +68.5% to +84.5%
1y range 3.8 38.1 excess 2y 27.7 70.4
drawdown -16.8 -15.2

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 23 | +51.1% | +31.8% to +68.1% | 21 | 23 | +35.0% | 0 |
| class RICH, legacy tier WATCHLIST (2015-02-26 to 2015-11-13) | 20 | +53.3% | +47.3% to +65.3% | 20 | 20 | +40.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2015-06-05 to 2015-09-11) | 10 | +64.0% | +59.1% to +69.3% | 10 | 10 | +49.2% | 0 |
| FY14E $2.41 (guide) (2015-01-02 to 2015-02-20) | 8 | +36.7% | +31.8% to +44.5% | 6 | 8 | +34.2% | 0 |
| FY15E $2.60 (guide) (2015-02-26 to 2015-10-30) | 36 | +55.7% | +43.2% to +69.3% | 36 | 36 | +42.3% | 0 |
| FY15E $2.625 (guide) (2015-11-06 to 2015-12-31) | 9 | +59.3% | +56.4% to +68.1% | 9 | 9 | +36.6% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-02-20) | 8 | +36.7% | +31.8% to +44.5% | 6 | 8 | +34.2% | 0 |
| latest print Q4 2014 (2015-02-26 to 2015-05-01) | 10 | +50.7% | +43.2% to +53.3% | 10 | 10 | +38.5% | 0 |
| latest print Q1 2015 (2015-05-08 to 2015-07-31) | 13 | +60.9% | +48.1% to +69.3% | 13 | 13 | +48.5% | 0 |
| latest print Q2 2015 (2015-08-07 to 2015-10-30) | 13 | +57.5% | +51.1% to +65.4% | 13 | 13 | +39.5% | 0 |
| latest print Q3 2015 (2015-11-06 to 2015-12-31) | 9 | +59.3% | +56.4% to +68.1% | 9 | 9 | +36.6% | 0 |
3y (53 dates with one): 53 of 53 cleared, 53 beat SPY; range +52.3% to +83.0%
1y range 10.9 71.5 excess 2y 14.6 49.1
drawdown -16.8 -16.8

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +24.1% | +5.4% to +51.8% | 9 | 8 | +17.4% | 40 |
| FY15E $2.625 (guide) (2016-01-08 to 2016-02-19) | 7 | +33.8% | +24.6% to +51.8% | 4 | 1 | +28.2% | 3 |
| FY16E $2.80 (guide) (2016-02-26 to 2016-10-28) | 36 | +20.9% | +5.4% to +33.1% | 1 | 0 | +13.2% | 35 |
| FY16E $2.835 (guide) (2016-11-04 to 2016-12-30) | 9 | +30.5% | +28.4% to +38.6% | 4 | 7 | +18.1% | 2 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +33.8% | +24.6% to +51.8% | 4 | 1 | +28.2% | 3 |
| latest print Q4 2015 (2016-02-26 to 2016-04-29) | 10 | +23.6% | +17.9% to +29.5% | 0 | 0 | +20.6% | 10 |
| latest print Q1 2016 (2016-05-06 to 2016-07-29) | 13 | +10.9% | +5.4% to +19.6% | 0 | 0 | +6.5% | 13 |
| latest print Q2 2016 (2016-08-05 to 2016-10-28) | 13 | +23.2% | +15.8% to +33.1% | 1 | 0 | +13.8% | 12 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | +30.5% | +28.4% to +38.6% | 4 | 7 | +18.1% | 2 |
3y (52 dates with one): 45 of 52 cleared, 51 beat SPY; range +43.7% to +83.7%
1y range -5.5 28.7 excess 2y -31.5 18.6
drawdown -17.6 -16.8

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +43.4% | +27.9% to +62.0% | 51 | 52 | +21.5% | 0 |
| FY16E $2.835 (guide) (2017-01-06 to 2017-02-17) | 7 | +33.7% | +27.9% to +37.8% | 6 | 7 | +19.4% | 0 |
| FY17E $3.03 (guide) (2017-02-23 to 2017-12-29) | 45 | +44.7% | +34.4% to +62.0% | 45 | 45 | +22.3% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-02-17) | 7 | +33.7% | +27.9% to +37.8% | 6 | 7 | +19.4% | 0 |
| latest print Q4 2016 (2017-02-23 to 2017-04-28) | 10 | +38.5% | +34.4% to +43.4% | 10 | 10 | +16.0% | 0 |
| latest print Q1 2017 (2017-05-05 to 2017-07-28) | 13 | +49.9% | +44.1% to +56.3% | 13 | 13 | +20.8% | 0 |
| latest print Q2 2017 (2017-08-04 to 2017-10-27) | 13 | +54.2% | +42.3% to +62.0% | 13 | 13 | +25.3% | 0 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | +38.1% | +35.3% to +42.4% | 9 | 9 | +22.9% | 0 |
3y (52 dates with one): 51 of 52 cleared, 52 beat SPY; range +42.0% to +96.2%
1y range 0.1 21.3 excess 2y 6.4 39.9
drawdown -17.6 -16.9
1y 2014 CHEAP: 1 dates, median +20.7%, beat SPY 1
1y 2014 FAIR: 2 dates, median +23.4%, beat SPY 2
1y 2014 RICH: 49 dates, median +13.5%, beat SPY 39
1y 2015 RICH: 53 dates, median +32.4%, beat SPY 53
1y 2016 RICH: 52 dates, median +14.1%, beat SPY 12
1y 2017 RICH: 52 dates, median +9.2%, beat SPY 8


# AWK 2018-2021 (HINDSIGHT: labels, never inputs)

Written after the 2018-2021 build, validation outputs, README section ("AWK 2018-2021") and firewall result were committed and pushed,
from the 209 `outcome.json` files of 2018-01-05 to 2021-12-31 (`findings_tables.py 2018,2019,2020,2021`, which reads only those years).
The 2008-2017 sections of this file were not opened while building the range. Nothing here may feed a fact sheet, a builder or a rule.

**The class said RICH on all 209 dates; the stock cleared the 15%/yr hurdle on 111 of them, and the call (a fall or a lag) held on 95.**
The split is by year, not by anything the model saw: the 2018 dates returned a median +65.1% over two years (51 of 52 cleared, all 52
beat SPY) and the 2019 dates +48.7% (52 cleared, 21 beat SPY), as the re-rating of 2014-2017 ran on into 2020; the 2020 dates returned
+13.2% (7 of 53 cleared, 1 beat SPY) and the 2021 dates -5.7% (none cleared, 2 beat SPY), the windows ending in 2022-2023, when the
multiple fell back. Within 2020 the only non-AVOID tier (WATCHLIST, 2020-03-20, the COVID-19 low at 26x the guide, the 75th percentile)
returned +62.2%, the best 2-year return of the year. The scenario landing was XBULL on 131 dates, BULL on 67 and BASE on 11 (all in
late 2021); BEAR (the 0% cap) never.

**What looks like signal, as hypotheses:** the multiple against the stock's own ten-year window rose from 24x to 45x the guide while the
median rose only from 18x to 25x, and the price stood at the 75th-100th percentile of its window on every date; the class could not
tell 2018-2019 (the re-rating continuing) from 2020-2021 (its end), but the dates priced highest against both the guide and the window
(late 2020 and 2021, 32-45x, the 86th-100th percentile) did worst (2-year -31% to +6%; 3-year windows from 2021 all negative). The 1-year
returns beat SPY on 52 of 52 dates of 2018 and 6 of 53 of 2020. None of the batch's judgement calls moved a class (sensitivity: at most
1), so nothing here speaks to them.

**What the period may flatter:** a regulated water utility whose multiple followed long interest rates down to 2020 and back up after
2021; four overlapping years of 2-year windows on one stock (about 4 independent observations), the 2021 windows ending in the 2023 rate
peak; the class is the same on every date, so its record here is the stock's path, not a test of the class. The profile drift is
DURABLE/2 then and DURABLE/1 in the 2026 review ("Regulated water utility, bond proxy"), a label only.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +65.1% | +27.3% to +85.7% | 51 | 52 | +45.8% | 0 |
| FY17E $3.03 (guide) (2018-01-05 to 2018-02-16) | 7 | +64.3% | +43.8% to +77.8% | 7 | 7 | +40.7% | 0 |
| FY18E $3.27 (guide) (2018-02-22 to 2018-10-26) | 36 | +64.3% | +27.3% to +85.0% | 35 | 36 | +45.9% | 0 |
| FY18E $3.295 (guide) (2018-11-02 to 2018-12-28) | 9 | +70.8% | +57.1% to +85.7% | 9 | 9 | +46.0% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | +64.3% | +43.8% to +77.8% | 7 | 7 | +40.7% | 0 |
| latest print Q4 2017 (2018-02-22 to 2018-04-27) | 10 | +55.7% | +27.3% to +79.8% | 9 | 10 | +47.1% | 0 |
| latest print Q1 2018 (2018-05-04 to 2018-07-27) | 13 | +56.7% | +46.2% to +72.1% | 13 | 13 | +46.6% | 0 |
| latest print Q2 2018 (2018-08-03 to 2018-10-26) | 13 | +68.9% | +62.2% to +85.0% | 13 | 13 | +45.0% | 0 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | +70.8% | +57.1% to +85.7% | 9 | 9 | +46.0% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +75.6% to +117.4%
1y range 5.6 49.0 excess 2y 10.5 71.1
drawdown -31.2 -11.7

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +48.7% | +34.7% to +77.3% | 52 | 21 | +33.0% | 0 |
| FY18E $3.295 (guide) (2019-01-04 to 2019-02-15) | 7 | +74.0% | +69.2% to +77.3% | 7 | 7 | +49.4% | 0 |
| FY19E $3.59 (guide) (2019-02-21 to 2019-10-25) | 36 | +46.9% | +34.7% to +60.3% | 36 | 11 | +30.6% | 0 |
| FY19E $3.60 (guide) (2019-11-01 to 2019-12-27) | 9 | +49.9% | +45.1% to +55.5% | 9 | 3 | +33.6% | 0 |
| latest print Q3 2018 (2019-01-04 to 2019-02-15) | 7 | +74.0% | +69.2% to +77.3% | 7 | 7 | +49.4% | 0 |
| latest print Q4 2018 (2019-02-21 to 2019-04-26) | 10 | +48.9% | +34.7% to +60.3% | 10 | 7 | +37.8% | 0 |
| latest print Q1 2019 (2019-05-03 to 2019-07-26) | 13 | +40.3% | +36.6% to +49.3% | 13 | 2 | +29.9% | 0 |
| latest print Q2 2019 (2019-08-02 to 2019-10-25) | 13 | +49.5% | +39.4% to +54.7% | 13 | 2 | +27.8% | 0 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +49.9% | +45.1% to +55.5% | 9 | 3 | +33.6% | 0 |
3y (52 dates with one): 17 of 52 cleared, 14 beat SPY; range +8.9% to +107.0%
1y range -3.8 47.7 excess 2y -15.7 31.7
drawdown -31.2 -31.2

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 52 | +13.2% | -15.1% to +55.9% | 7 | 1 | +18.2% | 45 |
| class RICH, legacy tier WATCHLIST (2020-03-20 to 2020-03-20) | 1 | +62.2% | +62.2% to +62.2% | 1 | 0 | +64.4% | 0 |
| FY19E $3.60 (guide) (2020-01-03 to 2020-02-14) | 7 | +21.0% | +9.6% to +55.9% | 2 | 1 | +22.7% | 5 |
| FY20E $3.84 (guide) (2020-02-20 to 2020-10-30) | 24 | +13.2% | -15.1% to +62.2% | 6 | 0 | +16.0% | 18 |
| FY20E $3.90 (guide) (2020-05-08 to 2020-12-31) | 22 | +8.6% | -10.7% to +30.2% | 0 | 0 | +16.7% | 22 |
| latest print Q3 2019 (2020-01-03 to 2020-02-14) | 7 | +21.0% | +9.6% to +55.9% | 2 | 1 | +22.7% | 5 |
| latest print Q4 2019 (2020-02-20 to 2020-05-01) | 11 | +32.4% | +11.3% to +62.2% | 6 | 0 | +33.0% | 5 |
| latest print Q1 2020 (2020-05-08 to 2020-07-31) | 13 | +20.7% | +5.8% to +30.2% | 0 | 0 | +30.5% | 13 |
| latest print Q2 2020 (2020-08-07 to 2020-10-30) | 13 | +6.8% | -15.1% to +13.2% | 0 | 0 | +10.7% | 13 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +2.7% | -10.7% to +8.6% | 0 | 0 | +0.1% | 9 |
3y (53 dates with one): 0 of 53 cleared, 3 beat SPY; range -20.1% to +48.8%
1y range -2.0 39.6 excess 2y -47.2 4.2
drawdown -33.3 -22.5

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -5.7% | -31.2% to +6.4% | 0 | 2 | -8.8% | 50 |
| FY20E $3.90 (guide) (2021-01-08 to 2021-02-19) | 7 | -1.3% | -3.8% to +4.0% | 0 | 0 | -5.6% | 7 |
| FY21E $4.23 (guide) (2021-02-26 to 2021-12-31) | 45 | -10.6% | -31.2% to +6.4% | 0 | 2 | -13.5% | 43 |
| latest print Q3 2020 (2021-01-08 to 2021-02-19) | 7 | -1.3% | -3.8% to +4.0% | 0 | 0 | -5.6% | 7 |
| latest print Q4 2020 (2021-02-26 to 2021-04-30) | 10 | +0.6% | -3.4% to +6.4% | 0 | 2 | +2.0% | 8 |
| latest print Q1 2021 (2021-05-05 to 2021-07-30) | 13 | -5.3% | -10.6% to +1.4% | 0 | 0 | -6.0% | 13 |
| latest print Q2 2021 (2021-08-04 to 2021-10-29) | 13 | -22.6% | -31.2% to -16.6% | 0 | 0 | -18.0% | 13 |
| latest print Q3 2021 (2021-11-04 to 2021-12-31) | 9 | -22.4% | -27.3% to -19.3% | 0 | 0 | -17.7% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -29.8% to -6.5%
1y range -23.9 20.2 excess 2y -30.1 2.9
drawdown -38.8 -33.3
1y 2018 RICH: 52 dates, median +35.1%, beat SPY 52
1y 2019 RICH: 52 dates, median +23.9%, beat SPY 49
1y 2020 RICH: 53 dates, median +23.2%, beat SPY 6
1y 2021 RICH: 52 dates, median -6.1%, beat SPY 19

# AWK 2022-2026 (HINDSIGHT: labels, never inputs)

Written after the 2022-2026 build, validation outputs, README section ("AWK 2022-2026") and firewall result were committed and pushed,
from the 256 `outcome.json` files of 2022-01-07 to 2026-11-27 (`findings_tables.py 2022,2023,2024,2025,2026`, which reads only those
years). The 2008-2021 sections of this file were not opened while building the range. Nothing here may feed a fact sheet, a builder or a
rule. Only the 152 dates to 2024-11-29 have a 2-year horizon; the 104 from 2024-12-06 have 1-year or shorter ones.

**The class said RICH on 65 dates (2022 to April 2023), FAIR on 15 and CHEAP on 176 (every date from 2023-07-28); the stock cleared
the 15%/yr hurdle and beat SPY over two years on none of the 152 dates with a 2-year horizon.** So the RICH call held on all 65 (median
2-year -11.6% for the 2022 AVOID dates, every one behind SPY by 21-73 points), and the CHEAP call failed on all 72 CHEAP dates with a
horizon (2023: median +7.1%, 2024: +3.9%; best +30.9% from the October 2023 low, still under the hurdle and behind SPY). The 1-year
record says the same: the 2024 CHEAP dates returned a median +4.8% (13 of 52 beat SPY), the 2025 dates -1.5% (5 of 48). The scenario
landing was BASE on 99 dates, BEAR on 39 (most of the 2024 dates) and BULL on 14; XBULL never.

**What looks like signal, as hypotheses:** the class turned from RICH to CHEAP because the stock's own ten-year median rose from 25x to
28x (the 2012-2016 years at 18-20x leaving the window) while the price fell from 41x to 22-28x the guide; it was the window catching up
with a re-rated stock, not the stock becoming cheap against its rates, which rose through 2023 (the multiple of a bond proxy follows
them). The CHEAP dates sat at the 0th-51st percentile of a window built from 2016-2025 multiples, all set at lower rates; "cheap against
its own history" carried no information here. The best 2-year returns within CHEAP came from the October 2023 and March-April 2024 lows
(+19% to +31%), dates priced lowest against the guide, so the multiple ranked returns within the class while the class as a whole failed.

**What the period may flatter or hide:** five overlapping years on one regulated water utility (about two independent 2-year
observations); the 2022-2024 windows all span the rise in long rates, and none ends after 2026-12; the pending Essential Utilities merger
(announced 2025-10-27) is in the price of every date from then. The batch's largest call (FY2021 at the company's $4.25 rather than GAAP
$6.95) moves 87 classes in the sensitivity, all from 2022-10-21 on, mostly CHEAP to FAIR or RICH: with GAAP the CHEAP calls of 2023-2024
would have been fewer, a hypothesis for other tickers, not a reason to change this one. The profile drift is DURABLE/2 then and DURABLE/1
in the 2026 review ("Regulated water utility, bond proxy"), a label only.

## Tables


## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 46 | -11.6% | -26.6% to +8.7% | 0 | 0 | -13.9% | 46 |
| class RICH, legacy tier WATCHLIST (2022-06-17 to 2022-11-02) | 3 | +2.5% | +1.9% to +10.5% | 0 | 0 | -1.8% | 3 |
| class FAIR, legacy tier WATCHLIST (2022-09-30 to 2022-09-30) | 1 | +16.7% | +16.7% to +16.7% | 0 | 0 | -0.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-10-07 to 2022-10-14) | 2 | +13.7% | +11.9% to +13.7% | 0 | 0 | +1.9% | 0 |
| FY21E $4.23 (guide) (2022-01-07 to 2022-02-11) | 6 | -17.2% | -20.9% to -14.6% | 0 | 0 | -12.4% | 6 |
| FY22E $4.44 (guide) (2022-02-18 to 2022-12-30) | 46 | -6.9% | -26.6% to +16.7% | 0 | 0 | -13.5% | 43 |
| latest print Q3 2021 (2022-01-07 to 2022-02-11) | 6 | -17.2% | -20.9% to -14.6% | 0 | 0 | -12.4% | 6 |
| latest print Q4 2021 (2022-02-18 to 2022-04-22) | 10 | -22.7% | -26.6% to -13.5% | 0 | 0 | -15.7% | 10 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | -8.9% | -17.1% to +1.9% | 0 | 0 | -13.3% | 13 |
| latest print Q2 2022 (2022-07-29 to 2022-10-28) | 14 | +0.5% | -6.9% to +16.7% | 0 | 0 | -13.2% | 11 |
| latest print Q3 2022 (2022-11-02 to 2022-12-30) | 9 | -8.0% | -14.7% to +2.5% | 0 | 0 | -13.6% | 9 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -25.1% to +18.8%
1y range -18.4 15.0 excess 2y -73.0 -21.3
drawdown -33.4 -29.5

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-02-10) | 6 | -14.3% | -20.2% to -12.6% | 0 | 0 | -16.1% | 6 |
| class RICH, legacy tier WATCHLIST (2023-02-17 to 2023-04-21) | 8 | +2.6% | -12.1% to +6.3% | 0 | 0 | -8.7% | 8 |
| class RICH, legacy tier ACCUMULATE (2023-03-03 to 2023-03-10) | 2 | +16.1% | +4.1% to +16.1% | 0 | 0 | -0.9% | 2 |
| class FAIR, legacy tier WATCHLIST (2023-04-28 to 2023-07-21) | 5 | +0.0% | -4.0% to +3.8% | 0 | 0 | -8.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2023-05-19 to 2023-07-14) | 7 | +2.2% | -0.6% to +5.8% | 0 | 0 | -5.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-07-07 to 2023-07-28) | 2 | +3.5% | -1.5% to +3.5% | 0 | 0 | -2.0% | 0 |
| class CHEAP, legacy tier BUY (2023-08-04 to 2023-12-29) | 22 | +7.1% | +1.6% to +30.9% | 0 | 0 | +4.2% | 0 |
| FY22E $4.44 (guide) (2023-01-06 to 2023-02-10) | 6 | -14.3% | -20.2% to -12.6% | 0 | 0 | -16.1% | 6 |
| FY23E $4.77 (guide) (2023-02-17 to 2023-12-29) | 46 | +3.9% | -12.1% to +30.9% | 0 | 0 | -2.0% | 10 |
| latest print Q3 2022 (2023-01-06 to 2023-02-10) | 6 | -14.3% | -20.2% to -12.6% | 0 | 0 | -16.1% | 6 |
| latest print Q4 2022 (2023-02-17 to 2023-04-21) | 10 | +3.4% | -12.1% to +16.1% | 0 | 0 | -7.0% | 10 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +1.8% | -4.0% to +5.8% | 0 | 0 | -5.9% | 0 |
| latest print Q2 2023 (2023-07-28 to 2023-10-27) | 14 | +7.8% | -1.5% to +30.9% | 0 | 0 | +0.6% | 0 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +4.3% | +1.6% to +9.4% | 0 | 0 | +4.2% | 0 |
3y (48 dates with one): 0 of 52 cleared, 0 beat SPY; range -13.8% to +29.5%
1y range -20.2 25.1 excess 2y -76.2 -26.1
drawdown -29.5 -19.3

## 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-11-29) | 48 | +3.9% | -5.1% to +24.7% | 0 | 0 | +3.0% | 0 |
| FY23E $4.77 (guide) (2024-01-05 to 2024-02-09) | 6 | +7.7% | +1.3% to +11.4% | 0 | 0 | +11.9% | 0 |
| FY24E $5.25 (guide) (2024-02-16 to 2024-07-26) | 24 | +10.3% | -3.0% to +24.7% | 0 | 0 | +6.0% | 0 |
| FY24E $5.275 (guide) (2024-08-02 to 2024-11-29) | 18 | +1.3% | -5.1% to +17.2% | 0 | 0 | -5.8% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-02-09) | 6 | +7.7% | +1.3% to +11.4% | 0 | 0 | +11.9% | 0 |
| latest print Q4 2023 (2024-02-16 to 2024-04-26) | 11 | +19.0% | +13.9% to +24.7% | 0 | 0 | +16.0% | 0 |
| latest print Q1 2024 (2024-05-03 to 2024-07-26) | 13 | +0.8% | -3.0% to +10.3% | 0 | 0 | +3.0% | 0 |
| latest print Q2 2024 (2024-08-02 to 2024-10-25) | 13 | -0.3% | -5.1% to +8.5% | 0 | 0 | -7.2% | 0 |
| latest print Q3 2024 (2024-11-01 to 2024-11-29) | 5 | +15.3% | +11.0% to +17.2% | 0 | 0 | -2.7% | 0 |
3y: none yet
1y range -6.1 27.9 excess 2y -48.7 -4.5
drawdown -20.3 -19.3

## 2025 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|

## 2026 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
landing {'BASE': 99, 'BULL': 14, 'BEAR': 39}
drift {'{"then": {"kind": "DURABLE", "risk": 2}, "today": {"kind": "DURABLE", "reviewed": "2026-09-22", "risk": 1, "why": "Regulated water utility, bond proxy"}}'}
no 2-year horizon yet: 104 ['2024-12-06'] ['2026-11-27']
1y 2022 FAIR: 3 dates, median -4.6%, beat SPY 0
1y 2022 RICH: 49 dates, median -5.6%, beat SPY 10
1y 2023 CHEAP: 24 dates, median +6.0%, beat SPY 0
1y 2023 FAIR: 12 dates, median -8.3%, beat SPY 0
1y 2023 RICH: 16 dates, median -15.4%, beat SPY 0
1y 2024 CHEAP: 52 dates, median +4.8%, beat SPY 13
1y 2025 CHEAP: 48 dates, median -1.5%, beat SPY 5
