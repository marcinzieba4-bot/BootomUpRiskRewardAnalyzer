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
