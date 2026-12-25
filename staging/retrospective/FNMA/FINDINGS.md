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
