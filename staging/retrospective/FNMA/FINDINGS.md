# FNMA 2008-2009: hindsight findings

**HINDSIGHT.** Everything here is computed from `outcome.json` (what the stock did after each date). These are hypotheses for the live model, never
inputs: nothing below may feed the fact sheet, the builder, the engine or a rule. The models, README section and firewall result were committed and
pushed before any outcome was computed. Tables: `python3 retro/generators/fnma/findings_tables.py 2008,2009`. Every date has its full three years.

**All 105 dates were CHEAP, and the call failed on almost all of them.** Two dates cleared 15% a year over two years, none over three, and none beat SPY over
either. The median two-year return was -78%.

## Returns by stage

**One year**

| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| before the FY2007 loss (2008-01-04 to 2008-02-22) | 8 | -96.2% | -97.2% to -95.5% | 0 | 0 |
| FY2007 loss known, to the Q1 2008 print (2008-02-28 to 2008-05-02) | 10 | -96.3% | -97.3% to -95.6% | 0 | 0 |
| Q1 and Q2 2008 prints, before conservatorship (2008-05-07 to 2008-09-05) | 18 | -95.9% | -97.3% to -70.2% | 0 | 0 |
| conservatorship, 2008 (2008-09-12 to 2008-12-31) | 16 | +44.5% | -19.0% to +240.0% | 12 | 13 |
| conservatorship, to the Q2 2009 print (2009-01-01 to 2009-08-06) | 31 | +47.2% | -50.9% to +180.6% | 24 | 22 |
| conservatorship, after it (2009-08-07 to 2009-12-31) | 22 | -71.5% | -85.4% to -40.9% | 0 | 0 |
| all (2008-01-01 to 2009-12-31) | 105 | -64.8% | -97.3% to +240.0% | 36 | 35 |

**Two years**

| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| before the FY2007 loss (2008-01-04 to 2008-02-22) | 8 | -94.9% | -96.0% to -94.2% | 0 | 0 |
| FY2007 loss known, to the Q1 2008 print (2008-02-28 to 2008-05-02) | 10 | -94.6% | -95.7% to -93.4% | 0 | 0 |
| Q1 and Q2 2008 prints, before conservatorship (2008-05-07 to 2008-09-05) | 18 | -96.3% | -98.3% to -93.6% | 0 | 0 |
| conservatorship, 2008 (2008-09-12 to 2008-12-31) | 16 | -59.5% | -85.8% to +16.7% | 0 | 0 |
| conservatorship, to the Q2 2009 print (2009-01-01 to 2009-08-06) | 31 | -44.1% | -58.9% to +33.3% | 2 | 0 |
| conservatorship, after it (2009-08-07 to 2009-12-31) | 22 | -80.0% | -86.8% to -54.5% | 0 | 0 |
| all (2008-01-01 to 2009-12-31) | 105 | -78.3% | -98.3% to +33.3% | 2 | 0 |

**Three years**

| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| before the FY2007 loss (2008-01-04 to 2008-02-22) | 8 | -96.8% | -97.1% to -95.7% | 0 | 0 |
| FY2007 loss known, to the Q1 2008 print (2008-02-28 to 2008-05-02) | 10 | -97.1% | -98.2% to -96.2% | 0 | 0 |
| Q1 and Q2 2008 prints, before conservatorship (2008-05-07 to 2008-09-05) | 18 | -97.5% | -98.6% to -94.8% | 0 | 0 |
| conservatorship, 2008 (2008-09-12 to 2008-12-31) | 16 | -69.2% | -85.8% to -30.0% | 0 | 0 |
| conservatorship, to the Q2 2009 print (2009-01-01 to 2009-08-06) | 31 | -61.2% | -72.6% to -16.7% | 0 | 0 |
| conservatorship, after it (2009-08-07 to 2009-12-31) | 22 | -76.8% | -88.2% to -56.1% | 0 | 0 |
| all (2008-01-01 to 2009-12-31) | 105 | -76.4% | -98.6% to -16.7% | 0 | 0 |

## What stands out (hypotheses)

1. **The low multiple was the warning.** The price sat 16% to 99% below the EPP floor for two years, and the floor held nothing. A floor built on a trough multiple of
   past profit says nothing once that profit is gone.
2. **The anchor did the damage, not the signals.** FY2006's $3.64 stood through two loss years. Every signal at its worst value moves 3 classes, and the anchor on the current share count moves none.
3. **The common stock's claim had changed.** After 2008-09-12 a senior preferred stock and a 79.9% warrant stood ahead of it. The models said so in text, and the class could not show it.
4. **Rebounds were short.** From conservatorship to August 2009, 36 of 47 dates cleared the hurdle after one year; 2 did after two.

**What to try on the live model** (test on other companies first; never by re-reading this batch):
- hold back a CHEAP call, or show it as "no read", when the anchor year is older than the latest full year because that year was a loss;
- do the same when a filing puts a new senior claim or a large warrant ahead of the common stock.

## Not concluded

One stock in one crisis, chosen from a 2007 holdings list, with 105 overlapping windows. A stop rule tuned on this case would fit it by construction. Banks that survived
2008-2009 are the needed comparison: the same stop would also have removed their recoveries.

# FNMA 2010-2013: hindsight findings

**HINDSIGHT,** under the same rule as above: hypotheses, never inputs. The models, README part and firewall result of this range were committed and pushed before any of its outcomes was computed.
Tables: `python3 retro/generators/fnma/findings_tables.py 2010,2011,2012,2013`. Every date has its full three years.

**The same call that failed in 2008-2009 paid off here, for a reason the model never saw.** Over two years 133 of 197 CHEAP calls held and 64 failed; all 12 RICH calls held. The median two-year return was +130.8%. The common stock moved from cents to dollars in
2013, while the company's own filings said that its profit goes to Treasury.

## Returns by stage

**One year**

| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| on the NYSE (2010-01-04 to 2010-07-02) | 26 | -60.7% | -71.3% to +0.0% | 0 | 0 |
| over the counter, to the third amendment (2010-07-09 to 2012-08-16) | 110 | -10.2% | -64.7% to +1000.0% | 41 | 36 |
| third amendment, to the FY2012 10-K (2012-08-17 to 2013-04-01) | 33 | +881.5% | +314.3% to +1737.9% | 33 | 33 |
| FY2012's $0.24, CHEAP (2013-04-02 to 2013-12-31) | 28 | +180.6% | +16.0% to +435.6% | 28 | 28 |
| FY2012's $0.24, RICH (2013-04-02 to 2013-12-31) | 12 | -9.7% | -34.5% to +45.8% | 1 | 1 |
| all (2010-01-04 to 2013-12-31) | 209 | +12.5% | -71.3% to +1737.9% | 103 | 98 |

**Two years**

| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| on the NYSE (2010-01-04 to 2010-07-02) | 26 | -72.0% | -82.6% to -21.2% | 0 | 0 |
| over the counter, to the third amendment (2010-07-09 to 2012-08-16) | 110 | +389.8% | -57.4% to +1708.3% | 74 | 74 |
| third amendment, to the FY2012 10-K (2012-08-17 to 2013-04-01) | 33 | +742.3% | +210.1% to +1545.8% | 33 | 33 |
| FY2012's $0.24, CHEAP (2013-04-02 to 2013-12-31) | 28 | +69.7% | +21.9% to +260.3% | 26 | 25 |
| FY2012's $0.24, RICH (2013-04-02 to 2013-12-31) | 12 | -22.4% | -45.5% to +3.6% | 0 | 0 |
| all (2010-01-04 to 2013-12-31) | 209 | +130.8% | -82.6% to +1708.3% | 133 | 132 |

**Three years**

| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| on the NYSE (2010-01-04 to 2010-07-02) | 26 | -33.4% | -74.8% to +442.9% | 7 | 7 |
| over the counter, to the third amendment (2010-07-09 to 2012-08-16) | 110 | +836.5% | +265.8% to +1329.6% | 110 | 110 |
| third amendment, to the FY2012 10-K (2012-08-17 to 2013-04-01) | 33 | +660.7% | +91.1% to +862.5% | 33 | 33 |
| FY2012's $0.24, CHEAP (2013-04-02 to 2013-12-31) | 28 | +36.9% | +10.5% to +145.2% | 7 | 17 |
| FY2012's $0.24, RICH (2013-04-02 to 2013-12-31) | 12 | +14.3% | -30.0% to +51.4% | 0 | 4 |
| all (2010-01-04 to 2013-12-31) | 209 | +559.3% | -74.8% to +1329.6% | 157 | 171 |

## What stands out (hypotheses)

1. **CHEAP was a constant, so it timed nothing.** It read the same on the 26 dates of 2010 on the NYSE, which lost a median 72% over two years, and on the dates after them, which gained several hundred percent. On both sides the
   gap to the floor was over 95%. A class that cannot change carries no information.
2. **The delisting was a better marker than the model.** The stock closed at $0.27 on 2010-07-09. All 110 dates from there to the third amendment cleared 15% a year over three years. One event in one stock, so an anecdote.
3. **The new anchor gave the class some life.** On FY2012's $0.24, the 28 CHEAP dates returned a median +69.7% over two years and the 12 RICH dates -22.4%. But this is a price rule in disguise: RICH means "above about
   $2.20" and CHEAP "below it", on an EPS the common stock does not receive.
4. **Improving results did not help the holder on paper.** Credit costs turned into income in 2012 and signals went to XBULL. In the same months an amendment gave Treasury the net worth above a reserve. The gain came anyway,
   from price moves that no input of the model explains.

**What to try on the live model** (test on other companies first; never by re-reading this batch):
- show "no read" when the anchor is a profit from before a run of loss years, in place of CHEAP (it would have dropped the failures of 2008-2010 and the gains of 2011-2013 alike);
- when a filing says that earnings are not available to common stockholders, do not value the common stock on them;
- treat a stock under $1 with a senior claim ahead of it as an option: size it by what can be lost, whatever the class says.

## Not concluded

One stock, 209 overlapping windows and one jump in 2013 that sits in most of them. The returns start from prices of $0.20 to $0.50, where a few cents of spread is a large cost that the outcomes leave out. Nothing here says that
a stock in conservatorship is worth buying.

# FNMA 2014-2017: hindsight findings

**HINDSIGHT,** under the same rule as above: hypotheses, never inputs. The models, README part and firewall result of this range were committed and pushed before any of its outcomes was computed.
Tables: `python3 retro/generators/fnma/findings_tables.py 2014,2015,2016,2017`. Every date has its full three years.

**RICH was mostly right, but it said the same thing almost every week.** 179 of 206 RICH dates missed 15% a year over two years, and 27 cleared it. The median two-year return over all dates was -4.7%. The single CHEAP date (2016-01-15,
$1.26) returned +70.6%.

## Returns by stage

**One year**

| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| FY2012's $0.24, to the FY2013 loss (2014-01-06 to 2014-02-20) | 6 | -27.6% | -31.0% to -10.1% | 0 | 0 |
| FY2013 loss known (2014-02-21 to 2015-02-19) | 52 | -33.6% | -52.7% to +30.2% | 3 | 4 |
| FY2014 loss known (2015-02-20 to 2016-02-18) | 52 | -21.0% | -51.9% to +224.6% | 14 | 14 |
| FY2015 loss known (2016-02-19 to 2017-02-16) | 52 | +40.5% | -55.2% to +196.4% | 34 | 31 |
| FY2016's $0.01 (2017-02-17 to 2017-12-31) | 46 | -44.8% | -59.6% to -36.5% | 0 | 0 |
| all (2014-01-06 to 2017-12-31) | 208 | -28.5% | -59.6% to +224.6% | 51 | 49 |

**Two years**

| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| FY2012's $0.24, to the FY2013 loss (2014-01-06 to 2014-02-20) | 6 | -54.8% | -60.1% to -47.1% | 0 | 0 |
| FY2013 loss known (2014-02-21 to 2015-02-19) | 52 | -49.0% | -67.5% to +91.7% | 11 | 14 |
| FY2014 loss known (2015-02-20 to 2016-02-18) | 52 | +17.8% | -15.6% to +70.6% | 16 | 15 |
| FY2015 loss known (2016-02-19 to 2017-02-16) | 52 | -25.9% | -72.3% to +27.9% | 0 | 0 |
| FY2016's $0.01 (2017-02-17 to 2017-12-31) | 46 | +7.7% | -34.7% to +39.6% | 2 | 6 |
| all (2014-01-06 to 2017-12-31) | 208 | -4.7% | -72.3% to +91.7% | 29 | 35 |

**Three years**

| Dates | Number | Median return | Range | Cleared 15%/yr | Beat SPY |
|---|---|---|---|---|---|
| FY2012's $0.24, to the FY2013 loss (2014-01-06 to 2014-02-20) | 6 | +32.8% | +21.5% to +40.2% | 0 | 3 |
| FY2013 loss known (2014-02-21 to 2015-02-19) | 52 | -27.1% | -47.8% to +67.2% | 2 | 4 |
| FY2014 loss known (2015-02-20 to 2016-02-18) | 52 | -38.2% | -51.4% to +96.2% | 4 | 5 |
| FY2015 loss known (2016-02-19 to 2017-02-16) | 52 | +39.9% | -29.8% to +129.9% | 19 | 24 |
| FY2016's $0.01 (2017-02-17 to 2017-12-31) | 46 | -21.9% | -41.9% to +11.7% | 0 | 0 |
| all (2014-01-06 to 2017-12-31) | 208 | -21.5% | -51.4% to +129.9% | 25 | 36 |

## What stands out (hypotheses)

1. **RICH was a constant, as CHEAP was before it.** Of all 208 dates 86% missed the hurdle over two years, and 87% of the RICH ones did. The label adds almost nothing to the base rate.
2. **The price level sorted the dates better than the class.** At $3 or more, none of 56 dates cleared the hurdle over two years (median -53%). Below $2.50, 25 of 98 did. The price is the only input that moved much in this range.
3. **The few cheaper weeks came at the low.** The one CHEAP and one FAIR date (January and February 2016, $1.26 and $1.30) returned +70.6% and +43.8% over two years, and the five WATCHLIST dates +2.9% to +70.6%.
   Both classes come from one episode, so this is an anecdote.
4. **Record profits did nothing for the holder.** The company earned $84B in 2013 and $11B to $14B a year after it. The EPS after Treasury's dividend was the honest figure: valuing the stock on net income would have made 106 more dates
   CHEAP, in 2014 to April 2016.

**What to try on the live model** (test on other companies first; never by re-reading this batch):
- value a common stock on the income left after senior claims, as filed, and never on total net income;
- show "no read" when the anchor EPS is a few cents, because rounding and one item then decide the multiple;
- for a stock whose earnings belong to someone else, watch the price against its own multi-year range and the terms of the senior claim, and treat the class as unavailable.

## Not concluded

One stock, 208 overlapping windows and about three price swings ($6 to $1.3, to $5, to $1), which followed news that no input of the model reads. The split at $3 was seen after the fact, so it is not a rule.
