# NOT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the NOT weekly dates: 105 from 2008-01-04 to 2009-12-31 and 209 from 2010-01-08 to 2013-12-31, all Novartis AG (NYSE: NVS;
NOT is the series key). They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The 2008-2009 batch
was scored only after its point-in-time build, validation, README section and firewall result were committed and pushed (52394c7d9, e0bb97d6f,
2ffb5a013), the 2010-2013 batch after its own (c8bc39bf4 the last), both on 2026-12-23. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), FAIR should land within 15 points
of it, RICH should miss the hurdle and lag it. The tables come from `retro/generators/not/findings_tables.py 2008,2009` and `2010,2011,2012,2013`.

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
- **RICH rested on reported EPS and weak quarters.** The price rose from about $59 to $80 on a standing EPS of $3.78-3.89, so the multiple rose rather than the earnings: 80 of the 80 RICH dates
  ended in the BULL or XBULL scenario band. This is a hypothesis about amortization after a large acquisition, not a reason to switch the EPS basis.
- **The last RICH dates were right in the end.** No 2013 date cleared the three-year hurdle, and 2 beat SPY.
- **Limits.** One ticker, four years, overlapping horizons and a rising market: far fewer than 209 independent observations.
