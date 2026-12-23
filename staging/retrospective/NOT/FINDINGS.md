# NOT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the NOT weekly dates: 105 from 2008-01-04 to 2009-12-31, 209 from 2010-01-08 to 2013-12-31, 208 from 2014-01-10 to 2017-12-29, 209 from 2018-01-05 to 2021-12-31 and 259 from 2022-01-07 to 2026-12-18, all Novartis AG (NYSE: NVS;
NOT is the series key). They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The 2008-2009 batch
was scored only after its point-in-time build, validation, README section and firewall result were committed and pushed (52394c7d9, e0bb97d6f,
2ffb5a013), the 2010-2013 batch after its own (c8bc39bf4 the last), the 2014-2017 batch after its own (7d7378f81 the last), the 2018-2021 batch after its own (97edaa222 the last) and the 2022-2026 batch after its own (9ea876c39 the last), all on 2026-12-23. Every date to 2023-12-15 has its 6-month, 1-, 2- and 3-year horizons, with the dividends and the Sandoz shares distributed in each; later dates have those that are over. The 15%/yr hurdle is
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), FAIR should land within 15 points
of it, RICH should miss the hurdle and lag it. The tables come from `retro/generators/not/findings_tables.py 2008,2009` `2010,2011,2012,2013`, `2014,2015,2016,2017`, `2018,2019,2020,2021` and `2022,2023,2024`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2008-01-04 to 2008-04-04) | 3 | +10.4% | +1.9% to +12.9% | 0 | 3 | -8.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2008-01-11 to 2008-01-18) | 2 | +4.7% | -2.6% to +4.7% | 0 | 2 | -16.3% | 0 |
| class CHEAP, legacy tier BUY (2008-01-25 to 2008-12-26) | 31 | +19.4% | -7.9% to +41.1% | 3 | 20 | -0.3% | 22 |
| class FAIR, legacy tier BUY (2008-02-01 to 2008-02-01) | 1 | +13.5% | +13.5% to +13.5% | 0 | 1 | -10.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-06-27 to 2008-10-03) | 4 | +11.9% | -1.6% to +13.6% | 0 | 4 | -2.9% | 4 |
| class FAIR, legacy tier ACCUMULATE (2008-07-03 to 2008-09-26) | 7 | -1.4% | -8.8% to +11.6% | 0 | 7 | -7.7% | 7 |
| class FAIR, legacy tier WATCHLIST (2008-07-18 to 2008-08-08) | 4 | -6.7% | -11.6% to -6.6% | 0 | 2 | -11.8% | 4 |
| FY07E $2.96 (2008-01-04 to 2008-01-11) | 2 | +1.9% | -2.6% to +1.9% | 0 | 2 | -18.5% | 0 |
| FY08E $2.8 (2008-01-18 to 2008-12-26) | 50 | +12.9% | -11.6% to +41.1% | 3 | 37 | -3.6% | 37 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | +1.9% | -2.6% to +1.9% | 0 | 2 | -18.5% | 0 |
| latest print Q4 2007 (2008-01-18 to 2008-04-18) | 14 | +15.2% | +4.7% to +24.1% | 0 | 14 | -6.5% | 10 |
| latest print Q1 2008 (2008-04-22 to 2008-07-11) | 12 | -0.7% | -8.8% to +13.7% | 0 | 12 | -4.0% | 12 |
| latest print Q2 2008 (2008-07-18 to 2008-10-17) | 14 | +6.3% | -11.6% to +41.1% | 1 | 11 | -5.7% | 13 |
| latest print Q3 2008 (2008-10-21 to 2008-12-26) | 10 | +24.8% | +20.9% to +33.8% | 2 | 0 | +12.1% | 2 |

Over three years none of the 52 dates cleared the hurdle and 41 beat SPY (range +4.4% to +45.7%). The deepest fall within two years was -32.1%
to -44.4%, to the low of March 2009.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +39.6% | +1.1% to +76.7% | 31 | 29 | +26.9% | 40 |
| FY08E $2.8 (2009-01-02 to 2009-01-23) | 4 | +27.9% | +26.2% to +33.3% | 1 | 0 | +12.5% | 1 |
| FY09E $3.56 (2009-01-29 to 2009-12-31) | 49 | +43.7% | +1.1% to +76.7% | 30 | 29 | +28.2% | 39 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +27.9% | +26.2% to +33.3% | 1 | 0 | +12.5% | 1 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | +61.5% | +39.6% to +76.7% | 12 | 2 | +44.7% | 12 |
| latest print Q1 2009 (2009-04-24 to 2009-07-10) | 12 | +66.7% | +54.0% to +72.2% | 12 | 12 | +40.0% | 12 |
| latest print Q2 2009 (2009-07-17 to 2009-10-16) | 14 | +31.3% | +18.8% to +55.4% | 6 | 14 | +24.9% | 14 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +11.7% | +1.1% to +21.6% | 0 | 1 | +6.8% | 1 |

Over three years 14 of the 53 dates cleared the hurdle and 7 beat SPY (range +21.6% to +73.0%). The deepest fall within two years was
-21.1% to -31.6%.

## What the labels say, 2008-2009

- **CHEAP did better than the other two classes, in this one sample.** Its 88 dates returned a median +24.5% over two years; 34 cleared the hurdle, and no FAIR or RICH date
  did. FAIR's 12 dates had a median of -5.5%, RICH's 5 a median of +4.7%.
- **Much of that is the date, not the class.** From January to September 2008, where all three classes occur, CHEAP's 22 dates had a median of +12.4% and none cleared the
  hurdle. The large returns come after October 2008, when every date is CHEAP.
- **RICH was right on the return and wrong on the comparison.** All 5 dates missed the hurdle, but SPY fell further, so all 5 beat it and the call counts as failed.
- **The lowest multiples came with the highest returns.** All 24 dates between the Q4 2008 and Q2 2009 releases (9.8-12.0x the standing EPS) cleared the hurdle, with a median of
  +63.6%. Of the 20 dates from 2009-08-21 on, 1 did, though the class was still CHEAP.
- **The multiple did not return to its history.** After two years 54 dates were in the BEAR scenario band and 51 in the BASE one; none reached BULL. The
  window's median of 20-21x rests on 1999-2004.
- **Limits.** One ticker, two years, overlapping horizons and one market fall and rebound: far fewer than 105 independent observations.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +16.6% | +7.7% to +29.1% | 0 | 6 | +6.7% | 6 |
| FY09E $3.56 (2010-01-08 to 2010-01-22) | 3 | +13.7% | +11.0% to +17.8% | 0 | 1 | +8.5% | 1 |
| FY10E $3.69 (2010-01-27 to 2010-12-31) | 49 | +16.6% | +7.7% to +29.1% | 0 | 5 | +6.4% | 5 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +13.7% | +11.0% to +17.8% | 0 | 1 | +8.5% | 1 |
| latest print Q4 2009 (2010-01-27 to 2010-04-16) | 12 | +11.9% | +7.7% to +12.5% | 0 | 0 | +6.4% | 0 |
| latest print Q1 2010 (2010-04-21 to 2010-07-09) | 12 | +22.5% | +15.7% to +27.4% | 0 | 3 | +16.6% | 3 |
| latest print Q2 2010 (2010-07-16 to 2010-10-15) | 14 | +22.6% | +13.7% to +29.1% | 0 | 0 | +7.0% | 0 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +16.4% | +11.4% to +23.1% | 0 | 2 | -2.4% | 2 |

Over three years 24 of the 52 dates cleared the hurdle and 21 beat SPY (range +34.3% to +81.7%). The deepest fall within two years was -19.9% to -21.1%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-12-30) | 52 | +35.7% | +20.4% to +63.6% | 30 | 26 | +9.6% | 41 |
| FY10E $3.69 (2011-01-07 to 2011-01-21) | 3 | +23.7% | +21.4% to +24.9% | 0 | 3 | +1.7% | 3 |
| FY11E $4.26 (2011-01-28 to 2011-12-30) | 49 | +36.1% | +20.4% to +63.6% | 30 | 23 | +10.0% | 38 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +23.7% | +21.4% to +24.9% | 0 | 3 | +1.7% | 3 |
| latest print Q4 2010 (2011-01-28 to 2011-04-15) | 12 | +34.9% | +29.1% to +40.4% | 6 | 12 | +8.7% | 12 |
| latest print Q1 2011 (2011-04-20 to 2011-07-15) | 13 | +27.9% | +20.4% to +33.7% | 2 | 4 | +5.5% | 4 |
| latest print Q2 2011 (2011-07-20 to 2011-10-21) | 14 | +41.6% | +24.2% to +52.1% | 12 | 0 | +21.5% | 12 |
| latest print Q3 2011 (2011-10-26 to 2011-12-30) | 10 | +49.3% | +47.0% to +63.6% | 10 | 7 | +30.3% | 10 |

Over three years 50 of the 52 dates cleared the hurdle and 41 beat SPY (range +51.6% to +98.9%). The deepest fall within two years was -11.7% to -20.2%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-07-20) | 24 | +60.0% | +46.9% to +83.9% | 24 | 23 | +38.8% | 24 |
| class FAIR, legacy tier BUY (2012-04-25 to 2012-04-25) | 1 | +63.6% | +63.6% to +63.6% | 1 | 1 | +40.7% | 0 |
| class RICH, legacy tier BUY (2012-06-22 to 2012-11-16) | 9 | +68.1% | +54.4% to +75.3% | 9 | 9 | +43.2% | 0 |
| class RICH, legacy tier ACCUMULATE (2012-08-17 to 2012-12-28) | 18 | +60.7% | +45.5% to +65.4% | 18 | 18 | +38.9% | 0 |
| FY11E $4.26 (2012-01-06 to 2012-01-20) | 3 | +53.0% | +46.9% to +56.4% | 3 | 2 | +31.8% | 3 |
| FY12E $3.78 (2012-01-26 to 2012-12-28) | 49 | +61.1% | +45.5% to +83.9% | 49 | 49 | +39.5% | 21 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +53.0% | +46.9% to +56.4% | 3 | 2 | +31.8% | 3 |
| latest print Q4 2011 (2012-01-26 to 2012-04-20) | 13 | +57.4% | +50.1% to +63.7% | 13 | 13 | +37.6% | 13 |
| latest print Q1 2012 (2012-04-25 to 2012-07-13) | 12 | +76.2% | +63.6% to +83.9% | 12 | 12 | +46.3% | 7 |
| latest print Q2 2012 (2012-07-20 to 2012-10-19) | 14 | +59.8% | +45.5% to +65.4% | 14 | 14 | +38.5% | 1 |
| latest print Q3 2012 (2012-10-26 to 2012-12-28) | 10 | +61.5% | +56.3% to +68.1% | 10 | 10 | +40.2% | 0 |

Over three years 47 of the 52 dates cleared the hurdle and 47 beat SPY (range +46.6% to +116.8%). The deepest fall within two years was -9.4% to -11.7%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2013-01-04 to 2013-07-05) | 17 | +51.4% | +46.8% to +61.8% | 17 | 17 | +32.0% | 0 |
| class RICH, legacy tier AVOID (2013-04-12 to 2013-12-31) | 36 | +36.7% | +14.4% to +53.3% | 21 | 29 | +28.6% | 7 |
| FY12E $3.78 (2013-01-04 to 2013-01-18) | 3 | +55.0% | +51.7% to +61.8% | 3 | 3 | +35.2% | 0 |
| FY13E $3.89 (2013-01-24 to 2013-12-31) | 50 | +47.7% | +14.4% to +55.9% | 35 | 43 | +30.0% | 7 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +55.0% | +51.7% to +61.8% | 3 | 3 | +35.2% | 0 |
| latest print Q4 2012 (2013-01-24 to 2013-04-19) | 13 | +51.0% | +46.8% to +55.9% | 13 | 13 | +30.9% | 0 |
| latest print Q1 2013 (2013-04-25 to 2013-07-12) | 12 | +48.6% | +44.7% to +51.9% | 12 | 12 | +31.5% | 0 |
| latest print Q2 2013 (2013-07-18 to 2013-10-18) | 14 | +36.7% | +25.6% to +53.3% | 10 | 14 | +31.3% | 0 |
| latest print Q3 2013 (2013-10-23 to 2013-12-31) | 11 | +16.5% | +14.4% to +26.1% | 0 | 4 | +24.3% | 7 |

Over three years none of the 53 dates cleared the hurdle and 2 beat SPY (range -4.2% to +45.9%). The deepest fall within two years was -10.3% to -20.9%.

## What the labels say, 2010-2013

- **The classes ranked the wrong way round.** RICH's 80 dates returned a median +50.3% over two years, 65 cleared the hurdle and 73 beat SPY. CHEAP's 128 returned +29.1%, 54
  cleared and 55 beat it. The call held on 71 CHEAP dates and 7 RICH ones, all 7 of them from November and December 2013.
- **Much of that is the date again.** CHEAP covers 2010 and 2011, RICH all of 2013. From 2012-04-25 to 2012-07-20, where the classes alternate, CHEAP's 8 dates had a median
  of +79.6%, RICH's 4 of +74.0% and the one FAIR date +63.6%: no useful difference.
- **CHEAP needed the market or time.** None of 2010's 52 CHEAP dates cleared the hurdle and 6 beat SPY, while all 24 CHEAP dates of 2012 cleared it.
- **RICH rested on reported EPS and weak quarters.** The price rose from about $55 to $80 on a standing EPS of $3.78-3.89, so the multiple rose rather than the earnings: 80 of the 80 RICH dates
  ended in the BULL or XBULL scenario band. This is a hypothesis about amortization after a large acquisition, not a reason to switch the EPS basis.
- **The last RICH dates were right in the end.** No 2013 date cleared the three-year hurdle, and 2 beat SPY.
- **Limits.** One ticker, four years, overlapping horizons and a rising market: far fewer than 209 independent observations.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | -5.7% | -22.8% to +9.9% | 0 | 0 | -4.7% | 51 |
| FY13E $3.89 (2014-01-10 to 2014-01-24) | 3 | +7.1% | +5.6% to +9.9% | 0 | 0 | +19.4% | 3 |
| FY14E $3.7 (2014-01-30 to 2014-12-26) | 48 | -5.7% | -22.8% to +4.5% | 0 | 0 | -5.0% | 48 |
| latest print Q3 2013 (2014-01-10 to 2014-01-24) | 3 | +7.1% | +5.6% to +9.9% | 0 | 0 | +19.4% | 3 |
| latest print Q4 2013 (2014-01-30 to 2014-04-17) | 12 | -3.5% | -6.7% to +4.5% | 0 | 0 | +13.1% | 12 |
| latest print Q1 2014 (2014-04-25 to 2014-07-11) | 12 | -5.7% | -9.6% to -1.8% | 0 | 0 | -2.8% | 12 |
| latest print Q2 2014 (2014-07-18 to 2014-10-24) | 15 | -5.1% | -10.1% to +2.9% | 0 | 0 | -8.3% | 15 |
| latest print Q3 2014 (2014-10-29 to 2014-12-26) | 9 | -18.4% | -22.8% to -16.1% | 0 | 0 | -17.5% | 9 |

Over three years none of the 51 dates cleared the hurdle or beat SPY (range -3.8% to +9.3%). The deepest fall within two years was -23.1% to -36.3%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | -13.2% | -23.7% to +6.9% | 0 | 0 | -23.0% | 53 |
| FY14E $3.7 (2015-01-02 to 2015-01-23) | 4 | -17.0% | -22.8% to -15.0% | 0 | 0 | -20.4% | 4 |
| FY15E $4.31 (2015-01-28 to 2015-12-31) | 49 | -12.8% | -23.7% to +6.9% | 0 | 0 | -23.1% | 49 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | -17.0% | -22.8% to -15.0% | 0 | 0 | -20.4% | 4 |
| latest print Q4 2014 (2015-01-28 to 2015-04-17) | 12 | -19.7% | -23.7% to -16.4% | 0 | 0 | -24.0% | 12 |
| latest print Q1 2015 (2015-04-24 to 2015-07-17) | 13 | -16.1% | -23.2% to -8.7% | 0 | 0 | -25.6% | 13 |
| latest print Q2 2015 (2015-07-22 to 2015-10-23) | 14 | -5.6% | -13.0% to +0.5% | 0 | 0 | -19.9% | 14 |
| latest print Q3 2015 (2015-10-28 to 2015-12-31) | 10 | +4.0% | -5.3% to +6.9% | 0 | 0 | -7.7% | 10 |

Over three years none of the 53 dates cleared the hurdle or beat SPY (range -18.8% to +15.1%). The deepest fall within two years was -21.6% to -36.3%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +14.7% | -1.7% to +42.7% | 5 | 7 | +9.2% | 44 |
| FY15E $4.31 (2016-01-08 to 2016-01-22) | 3 | +12.5% | +12.5% to +14.9% | 0 | 0 | -1.0% | 3 |
| FY16E $2.88 (2016-01-28 to 2016-12-30) | 49 | +14.7% | -1.7% to +42.7% | 5 | 7 | +9.9% | 41 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +12.5% | +12.5% to +14.9% | 0 | 0 | -1.0% | 3 |
| latest print Q4 2015 (2016-01-28 to 2016-04-15) | 12 | +21.3% | +14.2% to +29.9% | 0 | 0 | +13.0% | 12 |
| latest print Q1 2016 (2016-04-22 to 2016-07-15) | 13 | +4.6% | -1.7% to +12.8% | 0 | 0 | +6.5% | 13 |
| latest print Q2 2016 (2016-07-20 to 2016-10-21) | 14 | +11.9% | +6.0% to +23.0% | 0 | 0 | +3.5% | 14 |
| latest print Q3 2016 (2016-10-26 to 2016-12-30) | 10 | +32.3% | +24.0% to +42.7% | 5 | 7 | +16.7% | 2 |

Over three years 7 of the 52 dates cleared the hurdle and 9 beat SPY (range +16.7% to +62.3%). The deepest fall within two years was -19.1% to -22.9%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +26.6% | +18.6% to +37.3% | 6 | 39 | +9.5% | 13 |
| FY16E $2.88 (2017-01-06 to 2017-01-20) | 3 | +29.1% | +24.7% to +34.1% | 1 | 3 | +14.4% | 0 |
| FY17E $2.8 (2017-01-26 to 2017-12-29) | 49 | +26.5% | +18.6% to +37.3% | 5 | 36 | +9.4% | 13 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +29.1% | +24.7% to +34.1% | 1 | 3 | +14.4% | 0 |
| latest print Q4 2016 (2017-01-26 to 2017-04-21) | 13 | +26.4% | +23.8% to +37.3% | 3 | 12 | +11.9% | 1 |
| latest print Q1 2017 (2017-04-26 to 2017-07-14) | 12 | +26.5% | +20.8% to +30.8% | 0 | 7 | +6.9% | 5 |
| latest print Q2 2017 (2017-07-19 to 2017-10-20) | 14 | +25.2% | +18.6% to +29.7% | 0 | 7 | +8.3% | 7 |
| latest print Q3 2017 (2017-10-25 to 2017-12-29) | 10 | +26.9% | +23.8% to +33.9% | 2 | 10 | +13.1% | 0 |

Over three years 7 of the 52 dates cleared the hurdle and 19 beat SPY (range +19.1% to +63.7%). The deepest fall within two years was -22.9% on every date.

## What the labels say, 2014-2017

- **One label for four years, so it ranks nothing.** All 208 dates are RICH and AVOID. What can be read is whether RICH held, not whether it beat another class.
- **RICH held on 161 of 208 dates,** on every one to 2016-10-26. The median two-year return was +4.8%, 20.9 points behind SPY; 88 dates lost money, 11 cleared the hurdle and 46 beat SPY.
- **It worked best while the multiple stood on ordinary earnings.** The 82 dates to July 2015, at 20-27x the standing EPS of $3.70-4.31, returned a median -9.4%; none cleared the hurdle or beat SPY.
- **It worked least once 2015's $2.88 set the multiple.** The 101 dates from 2016-01-28 returned a median +24.1%: 11 cleared the hurdle, 46 beat SPY, and all 47 failed calls are here, from 2016-11-04 on. At 26x or more
  the median was +23.7%, below 23x it was -2.4%: the higher multiple went with the higher return, because the earnings and not the price had moved. The same hypothesis as in 2012-2013, on reported EPS
  after amortization and charges, and again no reason to switch the EPS basis.
- **BEAR and BASE did not happen.** After two years 63 dates were in the XBULL scenario band, 68 in BULL, 77 in BASE and none in BEAR, although BEAR stood at -33.2%/yr from 2016.
- **The price data's factor of 2019-04-09** falls inside the horizons of the dates from April 2017 on; the returns are on the adjusted series, so the value it stands for is counted.
- **Limits.** One ticker, four years, overlapping horizons, one class: far fewer than 208 independent observations.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | +25.9% | +7.1% to +43.1% | 12 | 35 | +18.2% | 17 |
| FY17E $2.8 (2018-01-05 to 2018-01-19) | 3 | +29.4% | +27.6% to +29.9% | 0 | 3 | +11.7% | 0 |
| FY18E $3.25 (2018-01-25 to 2018-12-28) | 49 | +24.5% | +7.1% to +43.1% | 12 | 32 | +18.3% | 17 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +29.4% | +27.6% to +29.9% | 0 | 3 | +11.7% | 0 |
| latest print Q4 2017 (2018-01-25 to 2018-04-13) | 12 | +23.8% | +7.1% to +35.5% | 2 | 11 | +19.7% | 1 |
| latest print Q1 2018 (2018-04-20 to 2018-07-13) | 13 | +35.4% | +29.9% to +43.1% | 10 | 13 | +29.2% | 0 |
| latest print Q2 2018 (2018-07-19 to 2018-10-12) | 13 | +23.2% | +19.5% to +29.5% | 0 | 8 | +18.2% | 5 |
| latest print Q3 2018 (2018-10-19 to 2018-12-28) | 11 | +17.6% | +9.3% to +26.7% | 0 | 0 | +12.2% | 11 |

Over three years none of the 52 dates cleared the hurdle or beat SPY (range +8.1% to +51.8%). The deepest fall within two years was -15.2% to -28.6%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-01-25) | 4 | +29.9% | +27.0% to +35.1% | 1 | 0 | +13.5% | 3 |
| class RICH, legacy tier ACCUMULATE (2019-01-31 to 2019-04-05) | 9 | +13.6% | +9.7% to +22.5% | 0 | 0 | +6.9% | 9 |
| class RICH, legacy tier WATCHLIST (2019-03-29 to 2019-03-29) | 1 | +8.8% | +8.8% to +8.8% | 0 | 0 | +1.5% | 1 |
| class FAIR, legacy tier BUY (2019-04-12 to 2019-04-12) | 1 | +16.8% | +16.8% to +16.8% | 0 | 0 | +9.1% | 0 |
| class CHEAP, legacy tier BUY (2019-04-18 to 2019-12-06) | 13 | +3.4% | -6.1% to +23.6% | 0 | 0 | +2.5% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2019-05-24 to 2019-12-27) | 16 | +7.9% | -6.2% to +13.3% | 0 | 0 | +0.3% | 0 |
| class FAIR, legacy tier ACCUMULATE (2019-06-14 to 2019-08-09) | 8 | +8.2% | +3.7% to +11.7% | 0 | 0 | -3.5% | 0 |
| FY18E $3.25 (2019-01-04 to 2019-01-25) | 4 | +29.9% | +27.0% to +35.1% | 1 | 0 | +13.5% | 3 |
| FY19E $5.38 (2019-01-31 to 2019-12-27) | 48 | +8.8% | -6.2% to +23.6% | 0 | 0 | +1.5% | 10 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +29.9% | +27.0% to +35.1% | 1 | 0 | +13.5% | 3 |
| latest print Q4 2018 (2019-01-31 to 2019-04-18) | 12 | +15.0% | +8.8% to +23.6% | 0 | 0 | +8.1% | 10 |
| latest print Q1 2019 (2019-04-25 to 2019-07-12) | 12 | +11.7% | +7.9% to +17.5% | 0 | 0 | +0.3% | 0 |
| latest print Q2 2019 (2019-07-19 to 2019-10-18) | 14 | +5.4% | +1.8% to +13.3% | 0 | 0 | +0.8% | 0 |
| latest print Q3 2019 (2019-10-23 to 2019-12-27) | 10 | -1.5% | -6.2% to +5.4% | 0 | 0 | -1.9% | 0 |

Over three years none of the 52 dates cleared the hurdle or beat SPY (range -3.4% to +33.5%). The deepest fall within two years was -28.6% on every date.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2020-01-03 to 2020-01-24) | 4 | +1.1% | -2.5% to +2.8% | 0 | 0 | -6.7% | 0 |
| class RICH, legacy tier AVOID (2020-01-30 to 2020-12-31) | 49 | +5.6% | -6.8% to +29.1% | 0 | 1 | -0.9% | 48 |
| FY19E $5.38 (2020-01-03 to 2020-01-24) | 4 | +1.1% | -2.5% to +2.8% | 0 | 0 | -6.7% | 0 |
| FY20E $3.08 (2020-01-30 to 2020-12-31) | 49 | +5.6% | -6.8% to +29.1% | 0 | 1 | -0.9% | 48 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +1.1% | -2.5% to +2.8% | 0 | 0 | -6.7% | 0 |
| latest print Q4 2019 (2020-01-30 to 2020-04-24) | 13 | +11.2% | -5.7% to +29.1% | 0 | 0 | +1.7% | 13 |
| latest print Q1 2020 (2020-04-29 to 2020-07-17) | 12 | +9.0% | -3.6% to +13.2% | 0 | 0 | +1.8% | 12 |
| latest print Q2 2020 (2020-07-22 to 2020-10-23) | 14 | -0.3% | -6.8% to +12.7% | 0 | 0 | -1.1% | 14 |
| latest print Q3 2020 (2020-10-28 to 2020-12-31) | 10 | +5.6% | +3.2% to +11.7% | 0 | 1 | -3.7% | 9 |

Over three years none of the 53 dates cleared the hurdle and 2 beat SPY (range -0.3% to +39.3%). The deepest fall within two years was -19.1% to -28.6%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | +19.0% | +1.3% to +37.8% | 4 | 45 | -1.2% | 7 |
| FY20E $3.08 (2021-01-08 to 2021-01-22) | 3 | +2.3% | +2.0% to +5.3% | 0 | 1 | -10.7% | 2 |
| FY21E $3.52 (2021-01-27 to 2021-12-31) | 49 | +19.0% | +1.3% to +37.8% | 4 | 44 | -0.9% | 5 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +2.3% | +2.0% to +5.3% | 0 | 1 | -10.7% | 2 |
| latest print Q4 2020 (2021-01-27 to 2021-04-23) | 13 | +4.8% | +1.3% to +21.4% | 0 | 8 | -2.3% | 5 |
| latest print Q1 2021 (2021-04-28 to 2021-07-16) | 12 | +17.7% | +9.5% to +26.8% | 0 | 12 | -2.7% | 0 |
| latest print Q2 2021 (2021-07-22 to 2021-10-22) | 14 | +23.1% | +15.6% to +32.5% | 1 | 14 | +7.5% | 0 |
| latest print Q3 2021 (2021-10-27 to 2021-12-31) | 10 | +29.3% | +25.4% to +37.8% | 3 | 10 | +15.5% | 0 |

Over three years 8 of the 52 dates cleared the hurdle and 37 beat SPY (range +23.9% to +59.5%). The deepest fall within two years was -20.4% to -24.2%.

## What the labels say, 2018-2021

- **The CHEAP and FAIR calls all failed.** The 42 dates from 2019-04-12 to 2020-01-24 (33 CHEAP, 9 FAIR) returned a median +5.4% over two years, 46.2 points behind SPY. None cleared the hurdle, beat SPY or held. They
  all rest on 2018's $5.38, which holds the $5.7 billion gain on the GSK joint venture; the build's own sensitivity turns every one of them to RICH without it. The hypothesis: a gain on a stake sold that stays below the frozen
  one-off test can still set a false low multiple. It is one gain at one company, and no reason to move the test's limit here.
- **RICH held on 85 of 167 dates.** The median two-year return was +17.6%, about level with SPY (0.6 points behind). 17 dates cleared the hurdle and 81 beat SPY. It ranked above CHEAP (+3.2%) and FAIR (+8.2%), the reverse of what the classes say.
- **RICH worked in one year and failed in two.** It held on 50 of the 52 dates from 2020-01-30 to 2021-01-22 (median +5.5%), on 20 of the 56 to 2019-01-25 (+26.0%) and on 5 of the 49 from 2021-01-27 (+19.0%, 44 of them ahead of SPY).
  Those last dates beat SPY without clearing the hurdle (four did): SPY's own two years were weak.
- **The BUY and ACCUMULATE tiers failed too.** 51 dates, with medians of +4.4% and +8.5%; none cleared the hurdle or beat SPY. The 157 AVOID dates returned a median +17.7%.
- **BEAR did not happen, and neither did the 38.6%/yr of XBULL.** After two years 103 dates were in the BASE band, 87 in BULL and 19 in XBULL, all of these among the dates to 2019-01-25, on 2016's or 2017's EPS.
- **The two spin-offs are both counted.** Yahoo's factor of 2019-04-09 (Alcon) is in the adjusted series. Yahoo books nothing for Sandoz (2023-10-04), so `retro_tool.py` adds it as a distribution of $5.304 per ADS, one fifth of the Sandoz
  ADR's first close. This section was first written without it: re-scoring lifted the two-year returns of the 13 dates from 2021-10-08 and the three-year returns of the 65 dates from 2020-10-09 by 5.4 to 6.7 points. No call check changed.
- **Dividends.** Yahoo's amounts for the payments of 2018-2020 are within 2.5% of the dollar figures the 20-Fs give ($2.94, $2.84, $3.12), and those of 2022-2025 within 1.2% ($3.33, $3.51, $3.76, $3.97). The one of 2021 is $3.378 against $3.20,
  5.6% too high: $0.18 on a price of about $88, left as Yahoo has it.
- **Limits.** One ticker, four years, overlapping horizons and, for the CHEAP calls, one underlying event: far fewer than 209 independent observations.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-12-30) | 48 | +34.6% | +14.6% to +67.4% | 30 | 25 | +17.0% | 12 |
| class RICH, legacy tier WATCHLIST (2022-09-23 to 2022-10-14) | 4 | +69.6% | +67.0% to +70.5% | 4 | 4 | +36.9% | 0 |
| FY21E $3.52 (2022-01-07 to 2022-01-28) | 4 | +38.3% | +32.1% to +38.9% | 3 | 4 | +11.6% | 0 |
| FY22E $3.52 (2022-02-03 to 2022-12-30) | 48 | +38.3% | +14.6% to +70.5% | 31 | 25 | +18.0% | 12 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +38.3% | +32.1% to +38.9% | 3 | 4 | +11.6% | 0 |
| latest print Q4 2021 (2022-02-03 to 2022-04-22) | 12 | +30.0% | +14.6% to +38.3% | 5 | 10 | +14.2% | 2 |
| latest print Q1 2022 (2022-04-27 to 2022-07-15) | 12 | +38.6% | +23.0% to +45.1% | 7 | 1 | +17.5% | 5 |
| latest print Q2 2022 (2022-07-20 to 2022-10-21) | 14 | +60.5% | +40.9% to +70.5% | 14 | 13 | +27.4% | 0 |
| latest print Q3 2022 (2022-10-26 to 2022-12-30) | 10 | +32.3% | +21.1% to +58.7% | 5 | 1 | +20.4% | 5 |

Over three years 30 of the 52 dates cleared the hurdle and 22 beat SPY (range +27.3% to +95.7%). The deepest fall within two years was -14.7% to -20.4%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2023-01-06 to 2023-12-29) | 52 | +35.7% | +18.3% to +54.3% | 32 | 2 | +14.6% | 20 |
| FY22E $3.52 (2023-01-06 to 2023-01-27) | 4 | +22.8% | +19.4% to +29.5% | 0 | 0 | +16.0% | 4 |
| FY23E $3.17 (2023-02-02 to 2023-12-29) | 48 | +36.2% | +18.3% to +54.3% | 32 | 2 | +13.4% | 16 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +22.8% | +19.4% to +29.5% | 0 | 0 | +16.0% | 4 |
| latest print Q4 2022 (2023-02-02 to 2023-04-21) | 12 | +38.0% | +23.2% to +54.3% | 9 | 2 | +22.3% | 3 |
| latest print Q1 2023 (2023-04-26 to 2023-07-14) | 12 | +29.7% | +18.3% to +42.7% | 3 | 0 | +8.8% | 9 |
| latest print Q2 2023 (2023-07-19 to 2023-10-20) | 14 | +35.7% | +23.3% to +47.4% | 10 | 0 | +9.9% | 4 |
| latest print Q3 2023 (2023-10-25 to 2023-12-29) | 10 | +44.7% | +36.8% to +46.8% | 10 | 0 | +19.6% | 0 |

Over three years all 50 dates with that horizon cleared the hurdle and 21 beat SPY (range +52.4% to +116.5%). The deepest fall within two years was -20.0% on every date.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-11-29) | 23 | +40.5% | +26.2% to +60.9% | 19 | 11 | +25.8% | 4 |
| class FAIR, legacy tier AVOID (2024-02-01 to 2024-11-15) | 9 | +53.1% | +48.1% to +66.0% | 9 | 9 | +29.9% | 4 |
| class FAIR, legacy tier WATCHLIST (2024-02-09 to 2024-12-20) | 19 | +62.3% | +51.6% to +74.1% | 19 | 19 | +33.7% | 4 |
| FY23E $3.17 (2024-01-05 to 2024-01-26) | 4 | +40.5% | +37.0% to +46.4% | 4 | 1 | +11.6% | 0 |
| FY24E $4.1 (2024-02-01 to 2024-12-20) | 47 | +54.0% | +26.2% to +74.1% | 43 | 38 | +29.9% | 12 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +40.5% | +37.0% to +46.4% | 4 | 1 | +11.6% | 0 |
| latest print Q4 2023 (2024-02-01 to 2024-04-19) | 12 | +66.8% | +48.5% to +74.1% | 12 | 12 | +31.4% | 1 |
| latest print Q1 2024 (2024-04-24 to 2024-07-12) | 12 | +54.1% | +45.8% to +59.9% | 12 | 12 | +31.2% | 7 |
| latest print Q2 2024 (2024-07-19 to 2024-10-25) | 15 | +39.2% | +26.2% to +53.1% | 11 | 6 | +25.9% | 4 |
| latest print Q3 2024 (2024-10-30 to 2024-12-20) | 8 | +62.0% | +52.7% to +64.2% | 8 | 8 | +45.1% | 0 |

51 of the year's 52 dates have two years behind them, none three. The deepest fall within two years was -17.4% to -20.0%.

## 2025 and 2026 (103 dates, no two-year horizon yet)

| Group | Dates with one year | Median 1-yr total return | Range | Cleared 15% | Beat SPY |
|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2024-12-27 to 2025-12-12) | 14 | +23.9% | +10.1% to +52.1% | 13 | 13 |
| class CHEAP, legacy tier BUY (2025-01-31 to 2025-05-30) | 18 | +41.7% | +33.8% to +58.5% | 18 | 18 |
| class CHEAP, legacy tier ACCUMULATE (2025-06-06 to 2025-09-26) | 14 | +31.6% | +14.4% to +39.6% | 13 | 13 |
| class CHEAP, legacy tier WATCHLIST (2025-08-22 to 2025-10-29) | 5 | +27.0% | +14.2% to +36.2% | 4 | 4 |
| class RICH, legacy tier AVOID (2025-12-19 to 2025-12-19) | 1 | +12.9% | +12.9% to +12.9% | 0 | 1 |

The one-year returns stand from 2024-12-27 to 2025-12-19. 2026's dates have six months at most: 26 dates from 2025-12-26 to 2026-06-18, median +2.8%, 13 ahead of SPY. The 26 dates from 2026-06-26 on have no horizon yet.

## What the labels say, 2022-2026

- **RICH was too cautious on the price and about even with the market.** Its 127 scored dates returned a median +36.8% over two years: 85 cleared the hurdle, but the median was 4.2 points behind SPY, 42 beat it and 36 calls held. No date lost money.
- **FAIR was the best class so far, for the wrong reason.** Its 28 scored dates of 2024 returned a median +61.5%, 22.9 points ahead of SPY; all cleared the hurdle and beat SPY, so only the 8 within 15 points count as held.
- **CHEAP looks right after one year.** All 37 dates are in 2025 (2025-01-31 to 2025-10-29). They returned a median +35.8% in a year, 13.7 points ahead of SPY; 35 cleared 15% and 35 beat SPY. Their two-year check starts in January 2027.
- **The class changed when the reported EPS caught up.** The dates that turned FAIR and then CHEAP did so with the $4.10 and $5.87 results, after two years of RICH on $3.52 and $3.17. The hypothesis, as in 2012-2017 the other way round: reported EPS after
  charges lags the business, so RICH on a depressed year says little. It is no reason to switch the EPS basis.
- **Leaving 2021 out did not help the score.** With 2021 kept, the build's sensitivity turns 52 dates to 2023-01-27 from RICH to CHEAP, and those dates returned a median +34.4% over two years. The rule was applied before any outcome was read and stays.
- **BEAR did not happen.** After two years 127 dates were in the BULL band and 28 in BASE, although BEAR stood at -43.6%/yr throughout.
- **Sandoz is counted** at $5.304 per ADS in every horizon that crosses 2023-10-04. The average price over months 12-24 and the largest fall are read on the closes alone, so for those dates they still hold the drop of that day.
- **Limits.** One ticker, a rising market, overlapping horizons, and nothing yet on 2025 and 2026 over two years: far fewer than 155 independent observations.

## Across 2008-2026

990 weekly dates, 886 of them with a two-year result (2008-01-04 to 2024-12-20). Hindsight only; the figures come from `retro/tools/all_years_summary.py NOT`.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 249 | 137 (55%) | 53% | +24.2% | -3.0 | 43% |
| FAIR | 50 | 19 (38%) | 52% | +52.2% | +13.2 | 78% |
| RICH | 587 | 289 (49%) | 47% | +23.3% | -3.7 | 42% |
| All | 886 | 445 (50%) |  | +23.8% | -2.4 | 44% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 43.85-59.30 | 35/12/5 | +12.4% | +12.4 | 3 | 37 of 52 |
| 2009 | 34.74-55.55 | 53/0/0 | +39.6% | +5.7 | 31 | 40 of 53 |
| 2010 | 44.81-59.02 | 52/0/0 | +16.6% | -7.8 | 0 | 6 of 52 |
| 2011 | 51.65-63.62 | 52/0/0 | +35.4% | +0.0 | 30 | 41 of 52 |
| 2012 | 51.72-63.19 | 24/1/27 | +60.8% | +15.8 | 52 | 24 of 52 |
| 2013 | 64.28-80.39 | 0/0/53 | +47.8% | +12.0 | 38 | 7 of 53 |
| 2014 | 79.84-96.65 | 0/0/51 | -5.7% | -18.8 | 0 | 51 of 51 |
| 2015 | 84.52-105.81 | 0/0/53 | -13.2% | -34.8 | 0 | 53 of 53 |
| 2016 | 68.17-83.26 | 0/0/52 | +14.6% | -23.9 | 5 | 44 of 52 |
| 2017 | 70.65-86.34 | 0/0/52 | +26.6% | +4.0 | 6 | 13 of 52 |
| 2018 | 75.06-93.65 | 0/0/52 | +25.5% | +5.2 | 12 | 17 of 52 |
| 2019 | 76.41-96.14 | 29/9/14 | +8.9% | -42.4 | 1 | 13 of 52 |
| 2020 | 72.42-97.63 | 4/0/49 | +5.4% | -22.5 | 0 | 48 of 53 |
| 2021 | 80.00-96.90 | 0/0/52 | +18.7% | +15.4 | 4 | 7 of 52 |
| 2022 | 75.57-92.73 | 0/0/52 | +36.5% | +3.3 | 34 | 12 of 52 |
| 2023 | 80.67-104.72 | 0/0/52 | +35.7% | -13.1 | 32 | 20 of 52 |
| 2024 | 93.52-120.89 | 0/28/23 | +53.1% | +12.7 | 47 | 12 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 240 | +26.4% | -0.8 | 49% |
| tier ACCUMULATE | 68 | +10.2% | -27.4 | 46% |
| tier WATCHLIST | 45 | +55.3% | +12.6 | 93% |
| tier AVOID | 533 | +22.8% | -5.1 | 38% |
| price below the EPP floor | 230 | +32.8% | +2.7 | 54% |
| price above the EPP floor | 656 | +20.8% | -4.3 | 41% |
| CHEAP on the highest EPS of the history | 189 | +23.8% | -4.8 | 33% |
| CHEAP on a lower EPS | 60 | +25.2% | +16.1 | 75% |
| label holds in every robustness variant | 661 | +23.1% | -5.1 | 37% |
| label changes in some variant | 225 | +31.9% | +12.1 | 67% |

- **The three labels did not rank the stock.** CHEAP held on 55% of its dates and RICH on 49%; the same call made on every date would have held on 53% and 47%. The median two-year returns of CHEAP and RICH are a point apart (+24.2% and +23.3%).
  FAIR has the highest return, on 50 dates, all but one of them in 2008, 2019 and 2024.
- **The multiple against its own history did rank it, inside each year.** A lower P/E percentile went with a higher two-year return in 16 of 17 years, a smaller distance to the EPP floor in all 17. But so did a lower entry price, in all 17: within a year the three are nearly
  the same signal. The proxy composite of the reported signals was right in 7 years and wrong in 10.
- **Reported EPS decides when the label is wrong.** RICH failed most in 2012-2013, 2017, 2021-2022 and 2024, when amortization, charges or an excluded year held EPS down. CHEAP failed in 2010 and in 2019, when the EPS in use was the highest of the history, in 2019 with a $5.7 billion
  gain in it; 2009 and 2011 stood on the highest EPS too, and CHEAP mostly held. CHEAP on a lower EPS beat SPY on 75% of 60 dates, CHEAP on the highest EPS on 33% of 189.
- **RICH on the highest EPS of the history was the best call:** 62 of 64 dates held, 52 of them from 2015-01-28 to 2016-01-22, with a median of -5.9%. The 44 RICH dates of 2026 from 2026-02-05 on are the same case ($7.15, the highest of the history) and have no two-year result yet.
- **Agreement between the variants did not help.** Labels that hold in all eight variants were right on 56% of 661 dates and beat SPY on 37%; the others beat it on 67% of 225.
- **For the live model, as a hypothesis to test on other tickers:** check whether the EPS in use is a peak year or holds a gain before trusting CHEAP, and whether it is depressed by charges before trusting RICH.
- **The last date, 2026-12-18:** $148.82, RICH, tier WATCHLIST, no outcome yet.
- **Limits.** One company, two spin-offs, overlapping two-year windows and a handful of market regimes: 17 years, not 886 observations.
