# IBM 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "IBM"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/IBM.json`, `retro/build_ibm.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/ibm/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`; "call held" is
`call_check_2y`).

## What happened, in one paragraph

The stock (as traded) went from $101.13 (2008-01-04) to $74.88 (2008-11-21) and $130.90 by the end of 2009. Every one of the 105
dates was CHEAP and BUY, and every one made money over two years (+0.1% to +99.9%); 103 of 105 beat SPY over two years and all 105
over three. Only 15 of the 52 dates of 2008 cleared the 15%/yr hurdle; all 53 of 2009 did.

## Observations (hypotheses)

1. **The CHEAP call held on every date against SPY, but the hurdle only from late 2008.** The dates of January-October 2008 (P/E
   11-16x FY08E $8.25 against a 22x ten-year median) returned +0.1% to +36.7% over two years: better than the market through the
   crash, mostly short of 15%/yr. The class says "cheap against its own history"; it does not say "cheap enough to clear the hurdle
   from any entry". Hypothesis: a ten-year window that still holds the 1998-2001 multiples makes a quality compounder CHEAP on nearly
   every date, so the class carries little timing information here (a five-year window, untested on outcomes, moves 30 classes).
2. **The dates nearest the trough did best** (Q3 2008 print, October-December 2008: +59% to +100%; Q4 2008 print: +65% to +94%), at
   9-11x the anchor EPS: within a series that is CHEAP throughout, the lowest P/E percentile marked the best entries.
3. **The guide reading did not matter for the outcome:** the 'at least' bounds read as points move no class, and FY2009's anchor (the
   last full year's $8.93/$8.89, the company's 'at least $9.20-9.85' unused) left the 2009 dates CHEAP all the same; IBM earned more
   than its floor each year, so the conservative anchor erred low.
4. Scenario landings: BASE 89, BEAR 16 of 105 (all 16 BEAR landings on dates of February to September 2008).
5. Profile drift: the 2026 profile files IBM as AI_EXPOSED (risk 3) against CYCLICAL (risk 2) here; that is a later era's theme and
   says nothing about 2008-2009.

## Tables
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +15.4% | +0.1% to +99.9% | 15 | 52 | +4.0% | 52 |
| FY07E $6.939 (GAAP EPS guide) (2008-01-04 to 2008-01-11) | 2 | +36.7% | +35.0% to +36.7% | 2 | 2 | +12.9% | 2 |
| FY08E $8.25 (GAAP EPS guide) (2008-01-18 to 2008-12-26) | 50 | +14.7% | +0.1% to +99.9% | 13 | 50 | +3.4% | 50 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | +36.7% | +35.0% to +36.7% | 2 | 2 | +12.9% | 2 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | +16.5% | +11.5% to +31.4% | 0 | 13 | +2.9% | 13 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +6.0% | +0.1% to +9.6% | 0 | 13 | -2.0% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | +6.2% | +1.9% to +63.4% | 2 | 13 | +4.0% | 13 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +81.8% | +59.3% to +99.9% | 11 | 11 | +59.4% | 11 |
3y (52 dates with one): 22 of 52 cleared, 52 beat SPY; range +33.1% to +152.4%
1y range -22.9 72.4 excess 2y 11.6 51.4
drawdown -44.8 -13.8

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +60.9% | +35.7% to +94.2% | 53 | 51 | +36.2% | 53 |
| FY08E $8.25 (GAAP EPS guide) (2009-01-02 to 2009-01-16) | 3 | +80.1% | +73.3% to +82.1% | 3 | 3 | +56.1% | 3 |
| FY09E $8.93 (last full year, FY08) (2009-01-22 to 2009-03-13) | 8 | +81.5% | +74.9% to +94.2% | 8 | 6 | +48.3% | 8 |
| FY09E $8.89 (last full year, FY08) (2009-03-20 to 2009-12-31) | 42 | +56.4% | +35.7% to +80.0% | 42 | 42 | +34.2% | 42 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +80.1% | +73.3% to +82.1% | 3 | 3 | +56.1% | 3 |
| latest print Q4 2008 (2009-01-22 to 2009-04-17) | 13 | +77.8% | +65.4% to +94.2% | 13 | 11 | +47.6% | 13 |
| latest print Q1 2009 (2009-04-22 to 2009-07-10) | 12 | +68.8% | +55.4% to +80.0% | 12 | 12 | +40.7% | 12 |
| latest print Q2 2009 (2009-07-17 to 2009-10-09) | 13 | +47.5% | +35.7% to +61.7% | 13 | 13 | +30.8% | 13 |
| latest print Q3 2009 (2009-10-16 to 2009-12-31) | 12 | +53.3% | +44.6% to +60.9% | 12 | 12 | +32.6% | 12 |
3y (53 dates with one): 52 of 53 cleared, 53 beat SPY; range +51.7% to +139.0%
1y range 7.5 57.7 excess 2y -4.5 44.1
drawdown -14.9 -9.2

## 2010-2013 (209 dates): HINDSIGHT, hypotheses only

Computed after the 2010-2013 build, validation outputs, README section ("IBM 2010-2013") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule of any ticker. Returns are `retro_tool outcome`'s (Yahoo's
adjusted series, dividends in). Tables: `python3 retro/generators/ibm/findings_tables.py 2010,2011,2012,2013`.

### What happened, in one paragraph

IBM rose from $130.85 (2010-01-08) to about $215 in March 2013, then fell back to $187.57 by 2013-12-31 as revenue shrank (Q2 2012 to
Q3 2013 all negative as reported, -3% to 0% adjusting for currency) while EPS kept rising. The method called 191 of the 209 dates
CHEAP: the first 67 (to the Q1 2011 print) all cleared the 15%/yr hurdle and beat SPY over two years (2010: +57.5% median); from
mid-2011 on almost nothing did. Of the 142 dates from 2011-04-21, 12 held their call: the CHEAP calls of 2012-2013 lost money over two
years (2012 median -3.1%, 2013 -16.6%) while the S&P 500 rallied (2-year excess -37pp to -64pp in 2012). The 9 RICH dates of
May-July 2013 were the only calls of 2012-2013 that held (-12.1% median two-year return). Across the 209 dates: CHEAP median +3.5%
(-36.6pp against SPY), FAIR -5.2%, RICH -12.1%; 79 calls held; the deepest drawdown within two years of a date was -33.4%.

### Observations (hypotheses)

- **The ordering held within the batch, the level did not.** RICH < FAIR < CHEAP by return, but CHEAP was the call on 124 of the 142
  dates after the Q1 2011 print and those dates trailed SPY on two years almost without exception. The method's anchor is the last full
  year's GAAP EPS (or the 2010 roadmap), which rose every year; the price stopped following it once reported revenue turned down. A
  hypothesis: an EPS that grows on buybacks and margin while revenue falls carries less than the P/E percentile assumes.
- **The two largest calls in the sensitivity are the ones the outcomes favour, which is exactly why they cannot be adopted here.** A
  five-year window (197 classes, 151 to RICH) and every signal at BEAR (151, 140 to RICH) would have turned most 2012-2013 dates RICH.
  Both are readings a builder who knows 2014-2015 would like; the frozen rules (ten-year window, rule-T bands over 1997-2006) stand
  unless the owner changes the method for every ticker with a full re-run.
- **The guide readings were not where the misses came from.** The 2010 roadmap moved no class, and the 'at least' bounds as points
  moved 18, all on dates in 2011 and 2013 that the outcomes do not separate.
- **CLOUD on the watch list** (from 2012-10-30, acknowledged from 2013-02-26) coincides with the weak two years, but it is a label: no
  dated evidence shows the market pricing cloud substitution for IBM in the range, so nothing is re-filed, and the outcomes cannot
  supply that evidence (CLOUD's registered first market pricing is 2015-04-23).
- **2010 behaved like 2008-2009** (CHEAP, every call held): the misses are a 2011-2013 regime, not a property of the whole series.

### Tables
### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +57.5% | +33.6% to +70.9% | 52 | 52 | +40.7% | 52 |
| FY09E $8.89 (last full year, FY08) (2010-01-08 to 2010-01-15) | 2 | +43.6% | +40.1% to +43.6% | 2 | 2 | +31.1% | 2 |
| FY10E $10.5 (GAAP EPS guide) (2010-01-21 to 2010-12-31) | 50 | +57.7% | +33.6% to +70.9% | 50 | 50 | +40.8% | 50 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | +43.6% | +40.1% to +43.6% | 2 | 2 | +31.1% | 2 |
| latest print Q4 2009 (2010-01-21 to 2010-04-16) | 13 | +61.1% | +50.3% to +67.1% | 13 | 13 | +38.9% | 13 |
| latest print Q1 2010 (2010-04-21 to 2010-07-16) | 13 | +56.8% | +48.9% to +70.9% | 13 | 13 | +47.1% | 13 |
| latest print Q2 2010 (2010-07-21 to 2010-10-15) | 13 | +58.3% | +52.4% to +63.7% | 13 | 13 | +48.1% | 13 |
| latest print Q3 2010 (2010-10-20 to 2010-12-31) | 11 | +36.8% | +33.6% to +43.4% | 11 | 11 | +35.4% | 11 |
3y (52 dates with one): 36 of 52 cleared, 25 beat SPY; range +27.6% to +74.2%
1y range 15.0 49.8 excess 2y 15.0 43.7
drawdown -14.9 -14.9
### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-08-19) | 15 | +30.7% | +21.3% to +40.9% | 6 | 13 | +22.3% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2011-01-14 to 2011-11-25) | 24 | +16.8% | +1.8% to +32.5% | 1 | 3 | +17.6% | 3 |
| class FAIR, legacy tier ACCUMULATE (2011-07-01 to 2011-07-15) | 3 | +14.2% | +13.4% to +14.3% | 0 | 0 | +13.8% | 2 |
| class CHEAP, legacy tier WATCHLIST (2011-10-14 to 2011-12-30) | 8 | +1.7% | -1.8% to +5.2% | 0 | 0 | +5.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-12-02 to 2011-12-09) | 2 | -2.7% | -5.2% to -2.7% | 0 | 0 | +2.9% | 0 |
| FY10E $10.5 (GAAP EPS guide) (2011-01-07 to 2011-01-14) | 2 | +34.8% | +32.5% to +34.8% | 2 | 2 | +33.0% | 2 |
| FY11E $11.52 (last full year, FY10) (2011-01-20 to 2011-12-30) | 50 | +16.8% | -5.2% to +40.9% | 5 | 14 | +17.6% | 16 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | +34.8% | +32.5% to +34.8% | 2 | 2 | +33.0% | 2 |
| latest print Q4 2010 (2011-01-20 to 2011-04-15) | 13 | +30.7% | +25.7% to +40.9% | 5 | 13 | +22.0% | 13 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +23.0% | +13.4% to +30.6% | 0 | 1 | +17.6% | 3 |
| latest print Q2 2011 (2011-07-20 to 2011-10-14) | 13 | +13.2% | +1.7% to +21.3% | 0 | 0 | +15.6% | 0 |
| latest print Q3 2011 (2011-10-19 to 2011-12-30) | 11 | +1.3% | -5.2% to +5.2% | 0 | 0 | +5.2% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -11.4% to +34.9%
1y range 0.4 34.1 excess 2y -55.6 15.5
drawdown -19.9 -13.0

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2012-01-06 to 2012-01-13) | 2 | +6.7% | +5.7% to +6.7% | 0 | 0 | +8.2% | 0 |
| class CHEAP, legacy tier BUY (2012-01-20 to 2012-12-28) | 50 | -3.1% | -14.8% to +5.1% | 0 | 0 | -4.7% | 0 |
| FY11E $11.52 (last full year, FY10) (2012-01-06 to 2012-01-13) | 2 | +6.7% | +5.7% to +6.7% | 0 | 0 | +8.2% | 0 |
| FY12E $13.06 (last full year, FY11) (2012-01-20 to 2012-12-28) | 50 | -3.1% | -14.8% to +5.1% | 0 | 0 | -4.7% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-13) | 2 | +6.7% | +5.7% to +6.7% | 0 | 0 | +8.2% | 0 |
| latest print Q4 2011 (2012-01-20 to 2012-04-13) | 13 | -3.2% | -8.1% to +4.5% | 0 | 0 | -3.7% | 0 |
| latest print Q1 2012 (2012-04-19 to 2012-07-13) | 13 | -1.2% | -4.8% to +5.1% | 0 | 0 | -4.3% | 0 |
| latest print Q2 2012 (2012-07-20 to 2012-10-12) | 13 | -2.1% | -6.8% to +3.9% | 0 | 0 | -7.0% | 0 |
| latest print Q3 2012 (2012-10-18 to 2012-12-28) | 11 | -10.8% | -14.8% to -2.7% | 0 | 0 | -4.1% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -25.3% to -2.5%
1y range -10.9 11.9 excess 2y -64.3 -36.8
drawdown -29.8 -19.9

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-12-31) | 40 | -16.6% | -23.0% to -6.4% | 0 | 0 | -12.0% | 0 |
| class FAIR, legacy tier BUY (2013-03-15 to 2013-07-12) | 4 | -8.6% | -24.4% to -8.4% | 0 | 0 | -10.4% | 0 |
| class RICH, legacy tier BUY (2013-05-03 to 2013-07-05) | 9 | -12.1% | -14.7% to -10.2% | 0 | 0 | -15.3% | 9 |
| FY12E $13.06 (last full year, FY11) (2013-01-04 to 2013-01-18) | 3 | -14.1% | -15.1% to -12.4% | 0 | 0 | -6.6% | 0 |
| FY13E $14.37 (last full year, FY12) (2013-01-24 to 2013-12-31) | 50 | -15.8% | -24.4% to -6.4% | 0 | 0 | -12.4% | 9 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | -14.1% | -15.1% to -12.4% | 0 | 0 | -6.6% | 0 |
| latest print Q4 2012 (2013-01-24 to 2013-04-12) | 12 | -19.3% | -24.4% to -14.5% | 0 | 0 | -12.2% | 0 |
| latest print Q1 2013 (2013-04-19 to 2013-07-12) | 13 | -11.1% | -14.7% to -8.4% | 0 | 0 | -15.0% | 9 |
| latest print Q2 2013 (2013-07-19 to 2013-10-11) | 13 | -14.7% | -19.3% to -6.4% | 0 | 0 | -12.3% | 0 |
| latest print Q3 2013 (2013-10-18 to 2013-12-31) | 12 | -17.8% | -23.0% to -8.3% | 0 | 0 | -11.8% | 0 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -33.7% to +5.9%
1y range -13.5 7.8 excess 2y -61.9 -29.4
drawdown -33.4 -23.4

## 2014-2017 (209 dates): HINDSIGHT, hypotheses only

Computed after the 2014-2017 build, validation outputs, README section ("IBM 2014-2017") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule of any ticker. Returns are `retro_tool outcome`'s (Yahoo's
adjusted series, dividends in). Tables: `python3 retro/generators/ibm/findings_tables.py 2014,2015,2016,2017`.

### What happened, in one paragraph

IBM fell from $186.64 (2014-01-03; $195.19 on 2014-04-11) to $121.04 on 2016-02-12, recovered to about $180 by early 2017 and ended
at $153.42 on 2017-12-29, as revenue shrank every quarter of the range (-0.3% to -13.9% as reported, the divestitures and the dollar
included) and GAAP EPS from continuing operations fell from $15.59 (2014) to $12.39 (2016). The method called CHEAP on 114 dates
(nearly all of 2014-2015 and parts of 2016), RICH on 92 (most of 2016 and all of 2017) and FAIR on 3. Only 8 of the 209 dates beat SPY
over two years. CHEAP's median two-year return was +2.8% (-22.5pp against SPY; 13 of 114 calls held), RICH's -2.3% (-31.1pp; all 92
held, as a RICH call holds when the stock does not clear the hurdle), FAIR's -23.5%; no date cleared the 15%/yr hurdle over three
years; the deepest drawdown within two years of a date was -40.9%.

### Observations (hypotheses)

- **CHEAP kept failing, as in 2011-2013.** The 2014 CHEAP dates lost money over two years (median -11.7%, none held); the 2015 ones
  made +11.8% but trailed SPY. The anchor (the last full year's GAAP EPS or IBM's own GAAP range) fell more slowly than the price,
  and the ten-year window's median (12.2-13.5x) still carried earlier, higher multiples. A hypothesis, as before: a falling-revenue
  company's EPS anchors carry less than the P/E percentile assumes.
- **RICH held because the stock went nowhere, not because it fell far.** All 92 RICH calls held, but their median two-year return was
  -2.3%; 2016's RICH dates from the spring returned around 0% to +8%. The RICH calls rest on BASE's negative revenue term and the
  1997-2006 rule-T bands (69 classes at BEAR, 77 at XBULL in the sensitivity), not on the EPS readings.
- **The calls the outcomes favour are again the ones that cannot be adopted.** BASE on revenue growth as reported (35 classes, 29
  CHEAP to RICH, 2014-2016) and a five-year window (36, 25 CHEAP to RICH) would have turned more of 2014-2015 RICH; both are readings a
  builder who knows 2016-2019 would like, and the frozen rules stand unless the owner changes the method for every ticker with a full
  re-run.
- **The new encodings moved little.** The Microelectronics restatement of FY2013 and the Q3 2014 growth range moved no class; the
  successor segments in place of the n/r signals would have moved 9 (CHEAP to RICH, 2016); the bounds as points 20.
- **CLOUD on the watch list coincides with the weak years again**, but stays a label: the registry's first market pricing of cloud
  substitution is outside IBM's own filings, and no dated evidence in the sheet ties IBM's multiple to it.

### Tables
### 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-03 to 2014-12-26) | 45 | -11.7% | -27.9% to +13.3% | 0 | 0 | -20.8% | 0 |
| class FAIR, legacy tier BUY (2014-02-14 to 2014-02-28) | 2 | -23.5% | -28.9% to -23.5% | 0 | 0 | -17.3% | 0 |
| class RICH, legacy tier BUY (2014-03-07 to 2014-04-11) | 5 | -17.0% | -20.2% to -15.2% | 0 | 0 | -21.6% | 5 |
| FY13E $14.37 (last full year, FY12) (2014-01-03 to 2014-01-17) | 3 | -24.8% | -26.7% to -21.3% | 0 | 0 | -17.3% | 0 |
| FY14E $14.94 (last full year, FY13) (2014-01-23 to 2014-10-17) | 39 | -14.8% | -28.9% to -7.7% | 0 | 0 | -21.8% | 5 |
| FY14E $15.147 (GAAP EPS guide) (2014-10-21 to 2014-12-26) | 10 | +7.7% | -2.1% to +13.3% | 0 | 0 | -8.7% | 0 |
| latest print Q3 2013 (2014-01-03 to 2014-01-17) | 3 | -24.8% | -26.7% to -21.3% | 0 | 0 | -17.3% | 0 |
| latest print Q4 2013 (2014-01-23 to 2014-04-11) | 12 | -20.2% | -28.9% to -15.2% | 0 | 0 | -17.7% | 5 |
| latest print Q1 2014 (2014-04-17 to 2014-07-11) | 13 | -14.8% | -19.1% to -9.9% | 0 | 0 | -21.7% | 0 |
| latest print Q2 2014 (2014-07-18 to 2014-10-17) | 14 | -11.1% | -14.9% to -7.7% | 0 | 0 | -23.8% | 0 |
| latest print Q3 2014 (2014-10-21 to 2014-12-26) | 10 | +7.7% | -2.1% to +13.3% | 0 | 0 | -8.7% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -17.5% to +11.4%
1y range -23.0 -4.9 excess 2y -37.4 -1.7
drawdown -40.4 -32.4

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2015-01-02 to 2015-12-31) | 52 | +11.8% | -6.2% to +24.0% | 0 | 8 | +0.2% | 8 |
| class FAIR, legacy tier BUY (2015-07-31 to 2015-07-31) | 1 | -4.1% | -4.1% to -4.1% | 0 | 0 | +0.1% | 0 |
| FY14E $15.147 (GAAP EPS guide) (2015-01-02 to 2015-01-16) | 3 | +12.0% | +8.9% to +13.2% | 0 | 0 | -5.0% | 0 |
| FY15E $14.725 (GAAP EPS guide) (2015-01-22 to 2015-04-17) | 13 | +17.0% | +11.8% to +21.5% | 0 | 8 | -1.0% | 8 |
| FY15E $14.545 (GAAP EPS guide) (2015-04-22 to 2015-07-17) | 13 | -2.3% | -6.2% to +3.5% | 0 | 0 | -2.9% | 0 |
| FY15E $14.625 (GAAP EPS guide) (2015-07-22 to 2015-10-16) | 13 | +4.1% | -4.1% to +9.2% | 0 | 0 | +8.1% | 0 |
| FY15E $13.75 (GAAP EPS guide) (2015-10-21 to 2015-12-31) | 11 | +19.5% | +16.3% to +24.0% | 0 | 0 | +14.6% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +12.0% | +8.9% to +13.2% | 0 | 0 | -5.0% | 0 |
| latest print Q4 2014 (2015-01-22 to 2015-04-17) | 13 | +17.0% | +11.8% to +21.5% | 0 | 8 | -1.0% | 8 |
| latest print Q1 2015 (2015-04-22 to 2015-07-17) | 13 | -2.3% | -6.2% to +3.5% | 0 | 0 | -2.9% | 0 |
| latest print Q2 2015 (2015-07-22 to 2015-10-16) | 13 | +4.1% | -4.1% to +9.2% | 0 | 0 | +8.1% | 0 |
| latest print Q3 2015 (2015-10-21 to 2015-12-31) | 11 | +19.5% | +16.3% to +24.0% | 0 | 0 | +14.6% | 0 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -9.5% to +18.3%
1y range -21.3 27.8 excess 2y -26.6 3.4
drawdown -32.4 -23.2

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-11-04) | 17 | +8.3% | -16.3% to +42.8% | 5 | 0 | +4.4% | 5 |
| class RICH, legacy tier BUY (2016-03-04 to 2016-09-16) | 13 | +8.2% | -0.6% to +20.5% | 0 | 0 | +0.6% | 13 |
| class RICH, legacy tier ACCUMULATE (2016-07-08 to 2016-12-02) | 18 | -1.3% | -20.7% to +5.4% | 0 | 0 | -6.1% | 18 |
| class RICH, legacy tier WATCHLIST (2016-12-09 to 2016-12-30) | 4 | -21.1% | -26.2% to -20.8% | 0 | 0 | -12.8% | 4 |
| FY15E $13.75 (GAAP EPS guide) (2016-01-08 to 2016-01-15) | 2 | +34.2% | +32.8% to +34.2% | 2 | 0 | +21.1% | 2 |
| FY16E $13.6 (last full year, FY15) (2016-01-21 to 2016-12-30) | 50 | +2.7% | -26.2% to +42.8% | 3 | 0 | -1.3% | 38 |
| latest print Q3 2015 (2016-01-08 to 2016-01-15) | 2 | +34.2% | +32.8% to +34.2% | 2 | 0 | +21.1% | 2 |
| latest print Q4 2015 (2016-01-21 to 2016-04-15) | 13 | +20.5% | +8.2% to +42.8% | 3 | 0 | +12.5% | 10 |
| latest print Q1 2016 (2016-04-20 to 2016-07-15) | 13 | +3.6% | -1.3% to +8.3% | 0 | 0 | -0.7% | 7 |
| latest print Q2 2016 (2016-07-20 to 2016-10-14) | 13 | -0.7% | -3.4% to +5.4% | 0 | 0 | -5.2% | 13 |
| latest print Q3 2016 (2016-10-19 to 2016-12-30) | 11 | -16.7% | -26.2% to -6.8% | 0 | 0 | -8.4% | 8 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -8.8% to +27.2%
1y range -9.1 52.2 excess 2y -51.4 -9.0
drawdown -40.9 -23.2

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2017-01-06 to 2017-11-24) | 22 | +0.7% | -23.7% to +13.5% | 0 | 0 | -8.8% | 22 |
| class RICH, legacy tier AVOID (2017-01-20 to 2017-12-29) | 28 | -6.0% | -20.3% to +0.6% | 0 | 0 | -15.5% | 28 |
| class RICH, legacy tier ACCUMULATE (2017-08-11 to 2017-08-18) | 2 | +4.8% | +4.7% to +4.8% | 0 | 0 | -3.1% | 2 |
| FY16E $13.6 (last full year, FY15) (2017-01-06 to 2017-01-13) | 2 | -20.2% | -23.7% to -20.2% | 0 | 0 | -14.9% | 2 |
| FY17E $12.39 (last full year, FY16) (2017-01-20 to 2017-12-29) | 50 | -3.5% | -20.3% to +13.5% | 0 | 0 | -11.3% | 50 |
| latest print Q3 2016 (2017-01-06 to 2017-01-13) | 2 | -20.2% | -23.7% to -20.2% | 0 | 0 | -14.9% | 2 |
| latest print Q4 2016 (2017-01-20 to 2017-04-13) | 13 | -16.4% | -20.3% to -7.6% | 0 | 0 | -20.9% | 13 |
| latest print Q1 2017 (2017-04-20 to 2017-07-14) | 13 | -3.5% | -8.3% to +0.6% | 0 | 0 | -11.8% | 13 |
| latest print Q2 2017 (2017-07-20 to 2017-10-13) | 13 | +6.4% | -1.1% to +13.5% | 0 | 0 | -6.5% | 13 |
| latest print Q3 2017 (2017-10-19 to 2017-12-29) | 11 | -3.6% | -8.9% to +0.7% | 0 | 0 | -10.8% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -28.6% to +3.0%
1y range -23.2 8.9 excess 2y -42.2 -12.5
drawdown -40.9 -36.4

## 2018-2021 (209 dates): HINDSIGHT, hypotheses only

Computed after the 2018-2021 build, validation outputs, README section ("IBM 2018-2021") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule of any ticker. Returns are `retro_tool outcome`'s (Yahoo's
adjusted series, dividends in; from 2021-11-04 that series also carries the Kyndryl distribution as a price factor, so the returns
of dates before it count the Kyndryl shares received). Tables: `python3 retro/generators/ibm/findings_tables.py 2018,2019,2020,2021`.

### What happened, in one paragraph

IBM traded at $162.49 on 2018-01-05 ($167.34 on 2018-01-26), fell to $95.39 on 2020-03-20 and ended at $133.66 on 2021-12-31 (after
the Kyndryl spin-off), while revenue kept shrinking as reported (Red Hat from July 2019 included) and GAAP EPS from continuing operations
swung with one-off charges: $6.14 (2017, the tax reform charge), $9.51, $10.57, $6.13 (2020, the structural actions). The method called
RICH on 205 dates, FAIR on 3 and CHEAP on 1 (all four in March-April 2020). RICH held on 137 of 205 (all 104 of 2018-2019, 26 of 49 in
2020, 7 of 52 in 2021); its median two-year return was +10.5% (-21.5pp against SPY; 67 beat SPY, 20 cleared the 15%/yr hurdle). The
three FAIR dates returned +32% to +41% and the one CHEAP date (2020-03-20) +55% over two years, all trailing SPY's rebound from the
March 2020 low. The deepest drawdown within two years of a date was -41.1%.

### Observations (hypotheses)

- **RICH rested on depressed GAAP anchors, and it held while IBM went nowhere.** 2018's FY18E was FY17's $6.14 (the tax reform charge
  in), 2021's FY20's $6.13 (the structural actions in): 18-27x against a 12-13x median. The 2018-2019 RICH calls all held (median
  two-year return -5.3% and +5.8%); the 2021 ones mostly failed as IBM rose after the Kyndryl separation (+16.3% median, 45 of 52 beat
  SPY). A hypothesis: one-off charges below the AAPL test's line still move the P/E anchor far, both ways.
- **The largest reading call cuts the wrong way for 2018-2019.** FY2017 at $11.98 without the tax charge (20 classes, RICH to CHEAP 14,
  2018-10-18 to 2020-11-06) would have called CHEAP on dates that then returned little in 2018-2019; it is not a rule the outcomes
  support, and the frozen rule (a figure no filing prints is not used) stands.
- **The March 2020 low was the one non-RICH stretch,** and the rebound made it right on price but not against SPY; a five-year window
  (25 classes, RICH to FAIR, 2020) would have widened it. Neither is adoptable from outcomes.
- **Signals, BASE and the Global Services reading barely mattered** (0-3 classes): the classes rest on the GAAP anchor against the
  ten-year window, as in 2014-2017's later years.
- **Kyndryl:** the nine dates after the spin-off priced IBM ex-Kyndryl against EPS with it (RICH); the 2021-12-27 recast, had it been a
  vintage, could have reached one date. The outcome series' treatment of the distribution is Yahoo's, not the method's.

### Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | -5.3% | -30.2% to +22.9% | 0 | 0 | -9.4% | 52 |
| FY17E $12.39 (last full year, FY16) (2018-01-05 to 2018-01-12) | 2 | -8.5% | -9.5% to -8.5% | 0 | 0 | -15.5% | 2 |
| FY18E $6.14 (last full year, FY17) (2018-01-19 to 2018-12-28) | 50 | -5.2% | -30.2% to +22.9% | 0 | 0 | -8.5% | 50 |
| latest print Q3 2017 (2018-01-05 to 2018-01-12) | 2 | -8.5% | -9.5% to -8.5% | 0 | 0 | -15.5% | 2 |
| latest print Q4 2017 (2018-01-19 to 2018-04-13) | 13 | -8.4% | -30.2% to +11.1% | 0 | 0 | -11.1% | 13 |
| latest print Q1 2018 (2018-04-19 to 2018-07-13) | 13 | -6.6% | -10.0% to +1.7% | 0 | 0 | -7.0% | 13 |
| latest print Q2 2018 (2018-07-20 to 2018-10-12) | 13 | -6.0% | -12.0% to -0.5% | 0 | 0 | -11.0% | 13 |
| latest print Q3 2018 (2018-10-18 to 2018-12-28) | 11 | +9.8% | +0.2% to +22.9% | 0 | 0 | +4.1% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -15.4% to +40.0%
1y range -24.0 28.0 excess 2y -34.6 -16.8
drawdown -41.1 -33.1

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 52 | +5.8% | -3.9% to +23.4% | 0 | 0 | -7.0% | 52 |
| FY18E $6.14 (last full year, FY17) (2019-01-04 to 2019-01-18) | 3 | +16.5% | +14.1% to +16.7% | 0 | 0 | +2.2% | 3 |
| FY19E $9.51 (last full year, FY18) (2019-01-24 to 2019-12-27) | 49 | +5.3% | -3.9% to +23.4% | 0 | 0 | -7.3% | 49 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | +16.5% | +14.1% to +16.7% | 0 | 0 | +2.2% | 3 |
| latest print Q4 2018 (2019-01-24 to 2019-04-12) | 12 | +1.5% | -3.9% to +5.5% | 0 | 0 | -12.6% | 12 |
| latest print Q1 2019 (2019-04-18 to 2019-07-12) | 13 | +14.8% | +4.5% to +23.4% | 0 | 0 | -7.8% | 13 |
| latest print Q2 2019 (2019-07-19 to 2019-10-11) | 13 | +8.6% | +0.8% to +17.8% | 0 | 0 | -7.1% | 13 |
| latest print Q3 2019 (2019-10-18 to 2019-12-27) | 11 | +3.9% | +0.5% to +15.9% | 0 | 0 | -0.5% | 11 |
3y (52 dates with one): 0 of 52 cleared, 3 beat SPY; range +0.3% to +39.7%
1y range -26.9 20.0 excess 2y -53.5 -29.9
drawdown -39.5 -39.5

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 49 | +22.6% | -4.4% to +43.6% | 11 | 22 | +11.4% | 26 |
| class FAIR, legacy tier WATCHLIST (2020-03-13 to 2020-04-03) | 3 | +39.4% | +32.4% to +40.5% | 3 | 0 | +27.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-20 to 2020-03-20) | 1 | +55.1% | +55.1% to +55.1% | 1 | 0 | +44.2% | 1 |
| FY19E $9.51 (last full year, FY18) (2020-01-03 to 2020-01-17) | 3 | +12.9% | +11.0% to +15.7% | 0 | 0 | -1.1% | 3 |
| FY20E $10.57 (last full year, FY19) (2020-01-23 to 2020-12-31) | 50 | +26.5% | -4.4% to +55.1% | 15 | 22 | +11.9% | 24 |
| latest print Q3 2019 (2020-01-03 to 2020-01-17) | 3 | +12.9% | +11.0% to +15.7% | 0 | 0 | -1.1% | 3 |
| latest print Q4 2019 (2020-01-23 to 2020-04-17) | 13 | +14.0% | -4.4% to +55.1% | 4 | 0 | +7.5% | 10 |
| latest print Q1 2020 (2020-04-22 to 2020-07-17) | 13 | +27.6% | +21.9% to +38.2% | 4 | 5 | +12.9% | 7 |
| latest print Q2 2020 (2020-07-22 to 2020-10-16) | 13 | +19.8% | +7.8% to +28.4% | 0 | 6 | +11.2% | 7 |
| latest print Q3 2020 (2020-10-21 to 2020-12-31) | 11 | +34.7% | +27.2% to +43.6% | 7 | 11 | +12.0% | 0 |
3y (53 dates with one): 6 of 53 cleared, 22 beat SPY; range +4.6% to +59.2%
1y range -17.4 42.0 excess 2y -46.6 28.8
drawdown -39.5 -19.9

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +16.3% | -2.9% to +46.2% | 9 | 45 | +3.7% | 7 |
| FY20E $10.57 (last full year, FY19) (2021-01-08 to 2021-01-15) | 2 | +29.4% | +27.5% to +29.4% | 0 | 2 | +9.1% | 0 |
| FY21E $6.13 (last full year, FY20) (2021-01-22 to 2021-12-31) | 50 | +16.2% | -2.9% to +46.2% | 9 | 43 | +3.2% | 7 |
| latest print Q3 2020 (2021-01-08 to 2021-01-15) | 2 | +29.4% | +27.5% to +29.4% | 0 | 2 | +9.1% | 0 |
| latest print Q4 2020 (2021-01-22 to 2021-04-16) | 13 | +21.5% | +6.1% to +35.9% | 1 | 13 | +14.6% | 0 |
| latest print Q1 2021 (2021-04-21 to 2021-07-16) | 13 | +2.8% | -2.9% to +10.3% | 0 | 6 | -2.9% | 7 |
| latest print Q2 2021 (2021-07-21 to 2021-10-15) | 13 | +16.2% | +9.7% to +23.1% | 0 | 13 | -0.6% | 0 |
| latest print Q3 2021 (2021-10-22 to 2021-12-31) | 11 | +36.4% | +23.0% to +46.2% | 8 | 11 | +12.0% | 0 |
3y (52 dates with one): 36 of 52 cleared, 51 beat SPY; range +30.7% to +114.8%
1y range -8.5 33.8 excess 2y -3.5 44.3
drawdown -19.9 -19.7

## 2022-2026 (256 dates): HINDSIGHT, hypotheses only

Computed after the 2022-2026 build, validation outputs, README section ("IBM 2022-2026") and firewall result were committed and
pushed. Nothing here may feed the fact sheet, the builder or a rule of any ticker. Returns are `retro_tool outcome`'s (Yahoo's
adjusted series, dividends in). Only the 152 dates to 2024-11-29 have a two-year horizon; the 104 from 2024-12-06 have none yet.
Tables: `python3 retro/generators/ibm/findings_tables.py 2022,2023,2024,2025,2026`.

### What happened, in one paragraph

IBM traded at $134.83 on 2022-01-07, bottomed at $118.81 on 2022-09-30, peaked at $309.24 on 2025-12-12 and ended at $248.08 on
2026-11-27. GAAP EPS from continuing operations: $5.21 (2021), $1.95 (2022, the pension settlement; excluded), $8.15, $6.42, $11.14.
The method called RICH on 145 dates, FAIR on 98 and CHEAP on 13. Of the 152 dates with a two-year horizon: CHEAP 13 (median two-year
return +93.7%, all 13 beat SPY and held), FAIR 82 (+73.5%, 74 beat SPY, 23 held), RICH 57 (+37.7%, 33 beat SPY, 21 held). The deepest
drawdown within two years of a date was -37.5%.

### Observations (hypotheses)

- **The ordering was right and every class rose.** CHEAP > FAIR > RICH by median return, but a 2022-2024 rally lifted all three;
  RICH held on 21 of 57 (mostly the dates after the Q2 and Q3 2024 prints, which returned +3% to +30%).
- **The guided margin step carried 2022-2023.** Without it (95 classes) the FAIR and CHEAP dates of 2022-2023 would have been RICH, and
  those dates returned +26% to +134% over two years. The margin step stands as decided before the outcomes; that it "worked" here is
  one stock in one rally, not a reason to change any rule.
- **FY2023's +12-point step on a $5.21 anchor** gave FAIR through 2023 while IBM doubled; the alternative step from the excluded year's
  margin (11 classes, to FAIR and CHEAP) would have been closer still. Not adoptable from outcomes.
- **FY2022's exclusion** kept FY21's $5.21 as the anchor through 2023; kept at GAAP $1.95 (51 classes) most of those dates would have
  been RICH. A hypothesis: excluding a year whose one-off exceeds its income protected the anchor here, as the rule intends.
- **The five-year window** (93 classes, mostly FAIR to CHEAP) would have been more bullish in 2022-2023; the ten-year window's
  2016-2021 lows made 2024-2026 look RICH against a median rising to 23x. Not adoptable from outcomes.
- **GENAI** stayed text only; the live registry's later AI_EXPOSED profile of IBM (profile drift) is a 2026 analysis, never an input.

### Tables

#### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-21) | 3 | +33.4% | +27.8% to +42.8% | 2 | 3 | +4.1% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-01-26 to 2022-12-09) | 20 | +45.1% | +26.5% to +65.5% | 18 | 12 | +16.0% | 13 |
| class FAIR, legacy tier BUY (2022-02-18 to 2022-12-30) | 23 | +60.3% | +35.3% to +88.6% | 23 | 23 | +26.8% | 10 |
| class CHEAP, legacy tier BUY (2022-02-25 to 2022-10-14) | 6 | +97.3% | +60.2% to +107.0% | 6 | 6 | +48.0% | 6 |
| FY21E $6.13 (last full year, FY20) (2022-01-07 to 2022-01-21) | 3 | +33.4% | +27.8% to +42.8% | 2 | 3 | +4.1% | 0 |
| FY22E $5.21 (last full year, FY21) (2022-01-26 to 2022-12-30) | 49 | +56.6% | +26.5% to +107.0% | 47 | 41 | +21.9% | 29 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | +33.4% | +27.8% to +42.8% | 2 | 3 | +4.1% | 0 |
| latest print Q4 2021 (2022-01-26 to 2022-04-14) | 12 | +59.0% | +45.1% to +65.4% | 12 | 12 | +15.8% | 2 |
| latest print Q1 2022 (2022-04-21 to 2022-07-15) | 13 | +35.3% | +26.5% to +42.6% | 11 | 6 | +16.0% | 11 |
| latest print Q2 2022 (2022-07-20 to 2022-10-14) | 13 | +67.8% | +48.4% to +107.0% | 13 | 13 | +32.9% | 6 |
| latest print Q3 2022 (2022-10-21 to 2022-12-30) | 11 | +63.3% | +50.0% to +88.6% | 11 | 10 | +32.0% | 10 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +77.1% to +164.1%
1y range -5.4 25.1 excess 2y -17.4 43.5
drawdown -19.7 -17.1

#### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-05-12) | 5 | +112.3% | +64.2% to +117.4% | 5 | 5 | +67.1% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2023-01-13 to 2023-01-13) | 1 | +58.1% | +58.1% to +58.1% | 1 | 1 | +34.3% | 1 |
| class FAIR, legacy tier ACCUMULATE (2023-01-27 to 2023-11-10) | 31 | +109.9% | +73.9% to +133.7% | 31 | 31 | +67.6% | 0 |
| class FAIR, legacy tier BUY (2023-03-03 to 2023-04-28) | 6 | +103.3% | +97.0% to +115.4% | 6 | 6 | +65.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2023-09-01 to 2023-11-24) | 4 | +103.1% | +73.6% to +104.6% | 4 | 4 | +66.6% | 0 |
| class RICH, legacy tier WATCHLIST (2023-12-01 to 2023-12-29) | 5 | +98.5% | +95.0% to +99.2% | 5 | 5 | +62.0% | 0 |
| FY22E $5.21 (last full year, FY21) (2023-01-06 to 2023-01-20) | 3 | +64.2% | +58.1% to +68.6% | 3 | 3 | +35.6% | 3 |
| FY23E $5.21 (last full year, FY21) (2023-01-27 to 2023-12-29) | 49 | +103.4% | +73.6% to +133.7% | 49 | 49 | +66.9% | 3 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +64.2% | +58.1% to +68.6% | 3 | 3 | +35.6% | 3 |
| latest print Q4 2022 (2023-01-27 to 2023-04-14) | 12 | +103.3% | +76.7% to +115.4% | 12 | 12 | +59.2% | 1 |
| latest print Q1 2023 (2023-04-21 to 2023-07-14) | 13 | +114.7% | +97.4% to +133.7% | 13 | 13 | +71.4% | 2 |
| latest print Q2 2023 (2023-07-21 to 2023-10-20) | 14 | +92.8% | +73.6% to +116.5% | 14 | 14 | +67.6% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +103.1% | +95.0% to +129.1% | 10 | 10 | +66.6% | 0 |
3y (48 dates with one): 48 of 52 cleared, 36 beat SPY; range +64.3% to +163.8%
1y range 15.4 74.1 excess 2y 7.3 92.0
drawdown -20.4 -16.9

#### 2024 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2024-01-05 to 2024-01-05) | 1 | +93.7% | +93.7% to +93.7% | 1 | 1 | +67.7% | 1 |
| class FAIR, legacy tier WATCHLIST (2024-01-12 to 2024-01-19) | 2 | +96.4% | +86.1% to +96.4% | 2 | 2 | +61.8% | 0 |
| class RICH, legacy tier AVOID (2024-01-26 to 2024-11-29) | 45 | +33.7% | +3.1% to +86.5% | 23 | 21 | +42.9% | 21 |
| FY23E $5.21 (last full year, FY21) (2024-01-05 to 2024-01-19) | 3 | +93.7% | +86.1% to +96.4% | 3 | 3 | +61.8% | 1 |
| FY24E $8.15 (last full year, FY23) (2024-01-26 to 2024-11-29) | 45 | +33.7% | +3.1% to +86.5% | 23 | 21 | +42.9% | 21 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +93.7% | +86.1% to +96.4% | 3 | 3 | +61.8% | 1 |
| latest print Q4 2023 (2024-01-26 to 2024-04-19) | 13 | +38.3% | +27.5% to +76.6% | 11 | 10 | +45.0% | 1 |
| latest print Q1 2024 (2024-04-26 to 2024-07-19) | 13 | +56.4% | +23.4% to +86.5% | 12 | 11 | +60.0% | 1 |
| latest print Q2 2024 (2024-07-26 to 2024-10-18) | 13 | +19.5% | +3.1% to +30.1% | 0 | 0 | +32.3% | 13 |
| latest print Q3 2024 (2024-10-25 to 2024-11-29) | 6 | +24.4% | +6.7% to +30.3% | 0 | 0 | +21.7% | 6 |
3y: none yet
1y range 21.1 71.4 excess 2y -33.8 47.5
drawdown -37.5 -20.4

#### 2025 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|

#### 2026 (0 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
landing {'BULL': 80, 'BASE': 54, 'XBULL': 18}
