# ENI 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "ENI"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/ENI.json`, `retro/build_eni.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/eni/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call
held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix in the euro-dollar rate. `SERIES.md` prints "$" before
euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are about one fall and one partial recovery, not 105 observations.

## What happened, in one paragraph

The share fell from €25.17 (2008-01-04) to €12.30 (2009-03-06) and ended 2009 at €17.80. The models said CHEAP on 80 of 105 dates and never worse than ACCUMULATE.
It was not a good call: the median CHEAP date returned +0.4% over two years with dividends, 11 of 80 calls held, 6 beat SPY and 5 cleared the 15% a year hurdle.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| CHEAP | 80 | +0.4% | -34.1% to +60.7% | 6 | 5 | 11 |
| FAIR | 8 | +0.8% | -18.2% to +13.7% | 1 | 0 | 4 |
| RICH | 17 | -3.3% | -15.5% to +5.2% | 0 | 0 | 17 |
| every date | 105 | -0.2% | -34.1% to +60.7% | 7 | 5 | 32 |

## Observations (hypotheses)

1. **CHEAP failed because the multiple stood on peak earnings.** The 36 CHEAP dates to September 2008 returned a median -15.8%, none above zero. The price was 7.1x to 9.8x the
   standing EPS (€2.49, then €2.73), around or below its own median, while BASE carried sales growth of up to 39.5% forward. Earnings then halved. Hypothesis: for a commodity producer, a low
   multiple together with a high BASE rate that comes from prices is a warning, not a confirmation.
2. **The price paid did the work.** The 5 dates that cleared the hurdle were bought at €12.30 to €14.80, between 2008-10-10 and 2009-04-09, when the P/E on the standing EPS was 5.0x to
   6.1x. No date bought above €15 cleared it.
3. **RICH held 17 of 17,** the only class that separated anything: a median -3.3% against +4.9% for the 13 CHEAP dates mixed among them from May 2009. It came from falling sales in BASE, not from the
   multiple, which was about 7x. All 17 lie within five months, so this is one event.
4. **The class was lost at the wrong moment.** With the Q3 2009 release it went back to CHEAP on gas volumes and refinery runs, though earnings were down 58%; the eight dates returned a median
   of about +3% and none held. Hypothesis: volume signals say little about an oil group's profit when prices move this much.
5. **The dividend was most of the return.** Two-year returns include €1.50 to €2.50 a share of dividends, on prices of €12 to €27. The cut of the interim dividend in July 2009 was a
   plain signal the frozen rules do not read.
6. **BULL and XBULL were out of reach:** 53 dates landed nearest BASE and 52 nearest BEAR. The upper rates rest on 1999-2001, which starts from an oil-price trough and ends on a
   disposal gain. BEAR (-39.4% a year) looked extreme and was the better guide for 2008.
7. **SPY is a hard benchmark here:** from October 2008 no date beat it, by any class. The excess return also carries the dollar.

8. **Distance to the EPP floor ranked the outcomes better than the class did** (the same dates, so the same single cycle):

   | Price against the EPP floor | Dates | Median 2-yr return | Range |
   |---|---:|---:|---|
   | more than 15% below | 16 | +15.5% | -1.5% to +60.7% |
   | 0 to 15% below | 42 | +5.1% | -19.4% to +34.6% |
   | up to 10% above | 35 | -10.6% | -25.0% to +18.5% |
   | more than 10% above | 12 | -25.4% | -34.1% to -9.7% |

   Hypothesis for the live model: for a commodity producer, wait for a price well under the floor instead of acting on CHEAP alone. One ticker and one cycle cannot show it;
   test it on others first.

## Tables


### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2008-01-04 to 2008-01-18) | 3 | -15.8% | -18.2% to -9.7% | 0 | 1 | -33.6% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-25 to 2008-04-18) | 2 | -10.1% | -16.0% to -10.1% | 0 | 1 | -24.1% | 1 |
| class CHEAP, legacy tier BUY (2008-02-01 to 2008-12-23) | 47 | -11.6% | -34.1% to +33.4% | 1 | 5 | -22.8% | 6 |
| FY07E €2.49 (2008-01-04 to 2008-02-08) | 6 | -10.6% | -18.2% to -9.7% | 0 | 4 | -24.1% | 6 |
| FY08E €2.73 (2008-02-15 to 2008-12-23) | 46 | -12.0% | -34.1% to +33.4% | 1 | 3 | -22.8% | 4 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | -10.6% | -18.2% to -9.7% | 0 | 4 | -24.1% | 6 |
| latest print Q4 2007 (2008-02-15 to 2008-04-18) | 10 | -12.0% | -16.8% to -6.1% | 0 | 3 | -25.6% | 3 |
| latest print Q1 2008 (2008-04-25 to 2008-07-25) | 14 | -23.9% | -34.1% to -17.7% | 0 | 0 | -30.1% | 0 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | -9.1% | -19.3% to +33.4% | 1 | 0 | -17.3% | 1 |
| latest print Q3 2008 (2008-10-31 to 2008-12-23) | 9 | +4.3% | -1.0% to +16.3% | 0 | 0 | -7.1% | 0 |

3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range -25.9% to +31.0%

1y range -39.6 32.8 excess 2y -42.4 7.8

drawdown -54.3 -31.0

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-10) | 21 | +22.8% | +4.9% to +60.7% | 4 | 0 | +2.8% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2009-02-13 to 2009-12-18) | 10 | +4.4% | -0.2% to +18.5% | 0 | 0 | -4.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2009-05-08 to 2009-12-30) | 3 | +1.3% | +0.2% to +13.7% | 0 | 0 | -10.0% | 1 |
| class FAIR, legacy tier BUY (2009-05-15 to 2009-05-29) | 2 | +13.4% | +7.5% to +13.4% | 0 | 0 | -3.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-06-05 to 2009-10-23) | 11 | -1.8% | -15.5% to +4.2% | 0 | 0 | -6.1% | 11 |
| class RICH, legacy tier BUY (2009-07-31 to 2009-09-04) | 6 | -5.1% | -12.3% to +5.2% | 0 | 0 | +1.7% | 6 |
| FY08E €2.73 (2009-01-02 to 2009-02-06) | 6 | +17.3% | +6.0% to +19.9% | 0 | 0 | -2.7% | 0 |
| FY09E €2.43 (2009-02-13 to 2009-12-30) | 47 | +4.4% | -15.5% to +60.7% | 4 | 0 | -3.4% | 22 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +17.3% | +6.0% to +19.9% | 0 | 0 | -2.7% | 0 |
| latest print Q4 2008 (2009-02-13 to 2009-04-17) | 10 | +32.1% | +18.5% to +60.7% | 4 | 0 | +11.1% | 4 |
| latest print Q1 2009 (2009-04-24 to 2009-07-24) | 14 | +9.6% | -0.1% to +24.0% | 0 | 0 | -1.7% | 4 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | -6.6% | -15.5% to +5.2% | 0 | 0 | -3.6% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-30) | 10 | +2.1% | -0.2% to +8.8% | 0 | 0 | -6.0% | 1 |

3y (53 dates with one): 2 of 53 cleared, 0 beat SPY; range +5.0% to +66.2%

1y range -9.9 50.7 excess 2y -60.7 -9.7

drawdown -34.4 -21.3

# ENI 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models of 2010-2013 were built, validated, firewalled, documented, committed and pushed (retro/README.md, "ENI 2010-2013"). Hypotheses only: none may feed
the fact sheet, the builder, the engine or any rule of any ticker. Tables: `python3 retro/generators/eni/findings_tables.py 2010,2011,2012,2013`. The dates overlap heavily: they are about one flat stretch with one deep dip in 2011.

**A dividend corrected in both ranges (2026-12-23).** Yahoo's dividend list for ENI.MI holds €0.3625 on 2010-10-18, which Eni never paid: its 20-F gives €1.00 for the 2010 financial year and €3,622M paid in 2010, €1.00 a share. The outcome tool now
leaves it out (`drop_unpaid_dividend` in `retro/retro_tool.py`). 146 `outcome.json` files changed, 2008-01-04 to 2010-10-15; two-year returns fell by 2.0 to 2.9 points on 104 dates. Four calls that had held now fail: CHEAP on 2009-03-20 and 2009-03-27 (the 32.2%
hurdle) and FAIR on 2009-12-23 and 2010-01-08 (more than 15 points behind SPY). Every figure in this file, for 2008-2009 too, is on the corrected list. No model reads dividends from Yahoo, so no model or class changed.

## What happened, in one paragraph

The share went nowhere: €18.37 on 2010-01-08, €12.37 at the lowest weekly date (2011-09-23), €17.49 on 2013-12-30. Dividends of about €1 a year were most of the return. The models said RICH on 121 dates, mostly because the EPS
anchor halved after 2009 and fell again for 2012. RICH kept its literal promise (109 of 121 calls held), yet the median RICH date still returned +12.9% over two years. CHEAP was right only in the dip of August and September 2011.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| CHEAP | 17 | +39.8% | -0.6% to +57.5% | 4 | 9 | 9 |
| FAIR | 71 | +18.8% | -18.2% to +37.2% | 0 | 10 | 19 |
| RICH | 121 | +12.9% | -9.3% to +28.3% | 12 | 0 | 109 |
| every date | 209 | +14.7% | -18.2% to +57.5% | 16 | 19 | 137 |

## Observations (hypotheses)

1. **The classes ranked in the right order this time,** CHEAP above FAIR above RICH, unlike in 2008-2009. No RICH date cleared the hurdle.
2. **CHEAP was one event.** The nine CHEAP dates of 2011-08-05 to 2011-09-30 returned +39.8% to +57.5% and all held; the other eight, in early 2010 and between October 2012 and February 2013, returned -0.6% to +20.3% and none held.
   What set the nine apart was the price, €12.37 to €13.80, 7.1x to 7.9x earnings that had already fallen. The others were bought at €16.01 to €17.81.
3. **Distance to the EPP floor ranked the outcomes again,** as the 2008-2009 findings suggested. This range is a second stretch of the same share, so it is a weak test, not a confirmation:

   | Price against the EPP floor | Dates | Median 2-yr return | Range |
   |---|---:|---:|---|
   | 0 to 15% below | 11 | +45.0% | +11.5% to +57.5% |
   | up to 10% above | 19 | +30.4% | -0.2% to +37.2% |
   | 10 to 40% above | 79 | +14.1% | -18.2% to +32.9% |
   | 40 to 100% above | 97 | +12.5% | -9.3% to +28.3% |
   | more than 100% above | 3 | +0.9% | -9.2% to +4.5% |

   Rank correlation with the two-year return: -0.58 for the distance, -0.76 for the plain price, +0.32 for the model's adjusted gap. In a share that moves sideways, any measure of a low price looks good.
4. **Volume signals did not help.** Rank correlations with the two-year return: oil and gas production -0.35, gas sales -0.09, refinery runs -0.14; sales +0.28 and the pre-tax margin +0.20. Libya took production down 14% to 15% in 2011, the
   best time to buy, and its return lifted production by 16% in October 2012, before the worst two-year returns.
5. **A trough year as the anchor calls everything dear.** Through 2010 the models stood on €1.21 to €1.27, though the first nine months had already earned €1.59. RICH was right against a 15% hurdle, but those 47 dates still returned a median +19.9%.
   Hypothesis for the live model: when the quarters reported so far have passed the anchor year's EPS, say so next to the class.
6. **RICH in 2013 was the most useful call.** From 2013-02-15 all 47 dates held, with a median of +2.0%, before the fall in the oil price of late 2014. The class came from €1.16 of EPS; with €2.15, the figure with the Snam gains, it would have been the same on 46 of the
   47 dates, because falling sales and volumes carried it as well.
7. **SPY was out of reach** on 193 of 209 dates; the excess return also carries the dollar.

## Tables

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2010-01-08 to 2010-01-15) | 2 | -0.1% | -0.2% to -0.1% | 0 | 0 | -13.2% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2010-01-22 to 2010-01-29) | 2 | +11.5% | +9.7% to +11.5% | 0 | 0 | -6.1% | 0 |
| class CHEAP, legacy tier BUY (2010-02-05 to 2010-02-05) | 1 | +20.3% | +20.3% to +20.3% | 0 | 0 | -0.8% | 0 |
| class RICH, legacy tier AVOID (2010-02-12 to 2010-12-30) | 47 | +19.9% | +2.3% to +28.3% | 0 | 8 | +2.0% | 39 |
| FY09E €2.43 (2010-01-08 to 2010-02-05) | 5 | +9.7% | -0.2% to +20.3% | 0 | 0 | -9.1% | 0 |
| FY10E €1.27 (2010-02-12 to 2010-03-05) | 4 | +14.7% | +12.2% to +18.2% | 0 | 0 | -4.7% | 4 |
| FY10E €1.21 (2010-03-12 to 2010-12-30) | 43 | +20.6% | +2.3% to +28.3% | 0 | 8 | +2.5% | 35 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | +9.7% | -0.2% to +20.3% | 0 | 0 | -9.1% | 0 |
| latest print Q4 2009 (2010-02-12 to 2010-04-16) | 10 | +14.7% | +5.1% to +21.1% | 0 | 0 | -8.7% | 10 |
| latest print Q1 2010 (2010-04-23 to 2010-07-23) | 14 | +16.4% | +2.3% to +27.7% | 0 | 0 | +1.7% | 14 |
| latest print Q2 2010 (2010-07-29 to 2010-10-22) | 13 | +21.4% | +18.7% to +27.9% | 0 | 0 | +2.6% | 13 |
| latest print Q3 2010 (2010-10-29 to 2010-12-30) | 10 | +23.6% | +19.7% to +28.3% | 0 | 8 | +5.0% | 2 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +17.2% to +41.2%
1y range -14.9 20.6 excess 2y -17.9 9.1
drawdown -34.4 -33.9

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-10-21) | 13 | +21.3% | +6.2% to +25.4% | 0 | 4 | +0.2% | 9 |
| class FAIR, legacy tier WATCHLIST (2011-02-17 to 2011-12-30) | 29 | +19.5% | +7.9% to +36.5% | 3 | 0 | +9.8% | 17 |
| class FAIR, legacy tier AVOID (2011-07-01 to 2011-07-01) | 1 | +9.7% | +9.7% to +9.7% | 0 | 0 | +7.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2011-08-05 to 2011-09-30) | 7 | +45.0% | +39.8% to +47.9% | 7 | 2 | +32.1% | 7 |
| class CHEAP, legacy tier ACCUMULATE (2011-08-19 to 2011-09-23) | 2 | +57.5% | +53.4% to +57.5% | 2 | 2 | +42.5% | 2 |
| FY10E €1.21 (2011-01-07 to 2011-02-11) | 6 | +21.3% | +6.2% to +22.6% | 0 | 4 | -1.9% | 2 |
| FY11E €1.74 (2011-02-17 to 2011-12-30) | 46 | +22.3% | +7.9% to +57.5% | 12 | 4 | +10.9% | 33 |
| latest print Q3 2010 (2011-01-07 to 2011-02-11) | 6 | +21.3% | +6.2% to +22.6% | 0 | 4 | -1.9% | 2 |
| latest print Q4 2010 (2011-02-17 to 2011-04-21) | 10 | +12.1% | +7.9% to +20.7% | 0 | 0 | -0.3% | 10 |
| latest print Q1 2011 (2011-04-28 to 2011-07-22) | 13 | +17.9% | +9.7% to +23.8% | 0 | 0 | +9.8% | 10 |
| latest print Q2 2011 (2011-07-29 to 2011-10-21) | 13 | +44.5% | +22.3% to +57.5% | 10 | 4 | +30.0% | 12 |
| latest print Q3 2011 (2011-10-28 to 2011-12-30) | 10 | +24.8% | +19.5% to +36.5% | 2 | 0 | +11.7% | 1 |
3y (52 dates with one): 9 of 52 cleared, 0 beat SPY; range +8.1% to +73.6%
1y range -2.3 54.2 excess 2y -29.4 2.3
drawdown -33.9 -21.5

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2012-01-06 to 2012-12-28) | 31 | +20.1% | -12.2% to +37.2% | 6 | 0 | +3.8% | 2 |
| class RICH, legacy tier AVOID (2012-01-20 to 2012-04-20) | 14 | +13.3% | +4.2% to +26.9% | 0 | 0 | +0.8% | 14 |
| class FAIR, legacy tier ACCUMULATE (2012-06-01 to 2012-09-28) | 3 | +27.1% | +21.9% to +35.6% | 1 | 0 | +9.0% | 0 |
| class CHEAP, legacy tier WATCHLIST (2012-10-31 to 2012-12-07) | 4 | +6.6% | -0.6% to +7.5% | 0 | 0 | +3.6% | 0 |
| FY11E €1.74 (2012-01-06 to 2012-02-10) | 6 | +13.7% | +8.2% to +20.7% | 0 | 0 | +3.4% | 4 |
| FY12E €1.9 (2012-02-16 to 2012-03-09) | 4 | +12.2% | +9.8% to +12.4% | 0 | 0 | -0.8% | 4 |
| FY12E €1.89 (2012-03-16 to 2012-08-31) | 25 | +27.1% | +4.2% to +37.2% | 7 | 0 | +5.1% | 8 |
| FY12E €1.91 (2012-09-07 to 2012-12-28) | 17 | +6.6% | -12.2% to +21.9% | 0 | 0 | +0.9% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | +13.7% | +8.2% to +20.7% | 0 | 0 | +3.4% | 4 |
| latest print Q4 2011 (2012-02-16 to 2012-04-20) | 10 | +13.3% | +4.2% to +26.9% | 0 | 0 | -0.8% | 10 |
| latest print Q1 2012 (2012-04-27 to 2012-07-27) | 14 | +32.5% | +21.6% to +37.2% | 7 | 0 | +7.8% | 2 |
| latest print Q2 2012 (2012-08-02 to 2012-10-26) | 13 | +14.7% | +5.0% to +27.1% | 0 | 0 | +2.9% | 0 |
| latest print Q3 2012 (2012-10-31 to 2012-12-28) | 9 | +0.5% | -12.2% to +7.6% | 0 | 0 | +0.0% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -10.9% to +27.2%
1y range -4.3 25.8 excess 2y -60.5 -11.6
drawdown -34.9 -21.5

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2013-01-04 to 2013-02-01) | 5 | -11.7% | -18.2% to -7.5% | 0 | 0 | -8.2% | 0 |
| class CHEAP, legacy tier WATCHLIST (2013-02-08 to 2013-02-08) | 1 | +1.9% | +1.9% to +1.9% | 0 | 0 | +0.8% | 0 |
| class RICH, legacy tier AVOID (2013-02-15 to 2013-12-30) | 47 | +2.0% | -9.3% to +20.7% | 0 | 0 | -4.8% | 47 |
| FY12E €1.91 (2013-01-04 to 2013-02-08) | 6 | -10.2% | -18.2% to +1.9% | 0 | 0 | -6.2% | 0 |
| FY13E €1.16 (2013-02-15 to 2013-12-30) | 47 | +2.0% | -9.3% to +20.7% | 0 | 0 | -4.8% | 47 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | -10.2% | -18.2% to +1.9% | 0 | 0 | -6.2% | 0 |
| latest print Q4 2012 (2013-02-15 to 2013-04-19) | 10 | +4.7% | -2.5% to +9.6% | 0 | 0 | -0.8% | 10 |
| latest print Q1 2013 (2013-04-25 to 2013-07-26) | 14 | +7.8% | +0.9% to +20.7% | 0 | 0 | -1.2% | 14 |
| latest print Q2 2013 (2013-08-02 to 2013-10-25) | 13 | -3.8% | -6.8% to +7.4% | 0 | 0 | -7.5% | 13 |
| latest print Q3 2013 (2013-10-31 to 2013-12-30) | 10 | -5.9% | -9.3% to -1.9% | 0 | 0 | -11.9% | 10 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -19.3% to +12.1%
1y range -10.7 36.0 excess 2y -61.9 -14.8
drawdown -35.6 -34.9

# ENI 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 208 models of 2014-2017 were built, validated, firewalled, documented, committed and pushed (retro/README.md, "ENI 2014-2017"). Hypotheses only: none may feed
the fact sheet, the builder, the engine or any rule of any ticker. Tables: `python3 retro/generators/eni/findings_tables.py 2014,2015,2016,2017`. The dates overlap heavily: they are about one fall with the oil price and one partial recovery.

**Dividends checked.** Yahoo's 14 dividends from 2014-05-19 to 2020-09-21 equal the interim and final amounts in Eni's 20-Fs and meeting notices (€0.55 and 0.56 for 2014, €0.12 on the last date). Nothing was changed.

## What happened, in one paragraph

The share rose from €17.40 (2014-01-10) to €20.24 (2014-07-04), fell to €11.66 (2016-02-12) with the oil price and stood at €13.80 on 2017-12-29. The models said RICH and AVOID on every one of the 208 dates. By the test the archive uses the call held on 191 of them, because
the share seldom earned 15% a year; the median date still returned +9.8% over two years with dividends. A class that never changes cannot separate good dates from bad ones, and this one did not.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| RICH, 2014 | 51 | -15.4% | -23.8% to +20.1% | 2 | 0 | 49 |
| RICH, 2015 | 53 | +2.2% | -9.7% to +25.9% | 3 | 0 | 50 |
| RICH, 2016 | 52 | +25.8% | -0.7% to +39.6% | 3 | 12 | 40 |
| RICH, 2017 | 52 | +12.8% | +0.8% to +24.8% | 0 | 0 | 52 |
| every date | 208 | +9.8% | -23.8% to +39.6% | 8 | 12 | 191 |

## Observations (hypotheses)

1. **RICH was worth having in 2014.** 49 of 51 dates held, with a median of -15.4%, at 10 to 15x earnings while sales were already falling and before the oil price broke. Together with 2013 (47 of 47 held) this is the clearest use of the class in the
   ENI series: falling sales plus a multiple above its own median.
2. **The same class was wrong at the low.** The 12 dates that cleared the hurdle all lie between 2016-05-06 and 2016-11-18, at €12.38 to €13.61. RICH there came from €0.96 of 2013 earnings and sales down 18% to 38%. In 2008 CHEAP stood on peak earnings;
   in 2016 RICH stood on redrawn ones and on trailing sales. Hypothesis: for a commodity producer, the quarter's sales growth carried forward two years works against the reader at both turns.
3. **The price paid explains nearly everything:** rank correlation with the two-year return -0.92.

   | Close | Dates | Median 2-yr return | Range |
   |---|---:|---:|---|
   | below €13 | 17 | +28.3% | +21.7% to +39.6% |
   | €13 to €14 | 58 | +19.5% | +9.5% to +35.5% |
   | €14 to €15 | 42 | +12.1% | +2.2% to +25.1% |
   | €15 to €17 | 49 | -0.9% | -13.6% to +14.7% |
   | above €17 | 42 | -16.6% | -23.8% to -0.2% |

   Some of this is built in: with a share that ends where it began, a low entry price is a high return.
4. **Distance to the EPP floor stopped working.** It ranked the outcomes in 2008-2009 and 2010-2013; here the rank correlation is -0.05. The floor is a multiple of the anchor EPS, and the anchor fell from €1.42 to €0.96 to €0.48 through restatements, not through trading.
   This weakens the hypothesis of the two earlier sections: the distance is only as good as the earnings under it.
5. **The other measures did not help either:** adjusted gap +0.15, the P/E's place in its own range -0.32, production +0.26, gas sales -0.03, refinery runs +0.15, sales growth -0.30, the pre-tax margin -0.27. Falling sales and margins came before better returns.
6. **The call on FY2014 did not decide a hit.** If 2014 had stayed out in 2017, 35 dates would have read CHEAP and 6 FAIR. Those 41 dates returned +3.9% to +24.8% and none cleared the hurdle, so the CHEAP calls would have failed. This says nothing on
   whether the rule was read rightly; it was read before any outcome.
7. **An old anchor should be named as old.** On every date from 2015-02-19 the models stood on earnings of a year already followed by an excluded one, up to three years back. Hypothesis for the live model: when the last usable year is more than one year old, say so
   beside the class and treat the multiple as unreliable.
8. **The dividend cut of 2015 came with the fall, not before it.** The plan of 2015-03-13 announced €0.80 after €1.12; the next two-year returns were -9.7% to +16.0%. The dividend was still most of the return for a buyer in 2015.
9. **SPY was out of reach** on 200 of 208 dates; the excess return also carries the dollar.

**What a reader could take from it.** For this share the useful signals were a plain low price after a long fall and falling sales before one. The class helped to avoid 2014 and did not help to buy 2016. One share and one oil cycle cannot prove either.

## Tables

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-23) | 51 | -15.4% | -23.8% to +20.1% | 0 | 2 | -20.8% | 49 |
| FY13E €1.16 (2014-01-10 to 2014-02-07) | 5 | -11.6% | -15.1% to -8.9% | 0 | 0 | -9.0% | 5 |
| FY14E €1.43 (2014-02-14 to 2014-03-14) | 5 | -15.4% | -20.5% to -9.7% | 0 | 0 | -12.8% | 5 |
| FY14E €1.42 (2014-03-21 to 2014-12-23) | 41 | -16.3% | -23.8% to +20.1% | 0 | 2 | -23.3% | 39 |
| latest print Q3 2013 (2014-01-10 to 2014-02-07) | 5 | -11.6% | -15.1% to -8.9% | 0 | 0 | -9.0% | 5 |
| latest print Q4 2013 (2014-02-14 to 2014-04-25) | 11 | -16.3% | -20.5% to -9.7% | 0 | 0 | -17.3% | 11 |
| latest print Q1 2014 (2014-04-30 to 2014-07-25) | 13 | -18.3% | -23.7% to -13.0% | 0 | 0 | -27.4% | 13 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | -17.6% | -23.8% to -5.5% | 0 | 0 | -24.9% | 13 |
| latest print Q3 2014 (2014-10-31 to 2014-12-23) | 9 | -10.2% | -16.6% to +20.1% | 0 | 2 | -16.8% | 7 |
3y (51 dates with one): 0 of 51 cleared, 0 beat SPY; range -20.6% to +21.3%
1y range -19.9 6.0 excess 2y -36.4 3.2
drawdown -46.4 -37.3

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +2.2% | -9.7% to +25.9% | 0 | 3 | -10.4% | 50 |
| FY14E €1.42 (2015-01-02 to 2015-02-13) | 7 | +13.4% | +2.8% to +25.9% | 0 | 3 | -8.5% | 4 |
| FY15E €1.42 (2015-02-19 to 2015-12-31) | 46 | -0.1% | -9.7% to +16.0% | 0 | 0 | -10.7% | 46 |
| latest print Q3 2014 (2015-01-02 to 2015-02-13) | 7 | +13.4% | +2.8% to +25.9% | 0 | 3 | -8.5% | 4 |
| latest print Q4 2014 (2015-02-19 to 2015-04-24) | 10 | +2.2% | -3.4% to +6.4% | 0 | 0 | -14.9% | 10 |
| latest print Q1 2015 (2015-04-30 to 2015-07-24) | 13 | -3.3% | -9.7% to +1.2% | 0 | 0 | -11.8% | 13 |
| latest print Q2 2015 (2015-07-31 to 2015-10-23) | 13 | +2.2% | -6.9% to +11.1% | 0 | 0 | -3.7% | 13 |
| latest print Q3 2015 (2015-10-30 to 2015-12-31) | 10 | +10.7% | -0.1% to +16.0% | 0 | 0 | -1.4% | 10 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -2.3% to +35.6%
1y range -20.7 17.9 excess 2y -31.1 10.8
drawdown -37.3 -20.8

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +25.8% | -0.7% to +39.6% | 12 | 3 | +7.9% | 40 |
| FY15E €1.42 (2016-01-08 to 2016-02-19) | 7 | +27.5% | +23.4% to +31.6% | 0 | 0 | +12.5% | 7 |
| FY16E €1.42 (2016-02-26 to 2016-04-08) | 7 | +19.5% | +10.6% to +28.3% | 0 | 0 | +6.3% | 7 |
| FY16E €0.96 (2016-04-15 to 2016-12-30) | 38 | +28.1% | -0.7% to +39.6% | 12 | 3 | +7.0% | 26 |
| latest print Q3 2015 (2016-01-08 to 2016-02-19) | 7 | +27.5% | +23.4% to +31.6% | 0 | 0 | +12.5% | 7 |
| latest print Q4 2015 (2016-02-26 to 2016-04-22) | 9 | +21.7% | +10.6% to +28.3% | 0 | 0 | +5.2% | 9 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +24.3% | +18.1% to +35.5% | 3 | 0 | +3.0% | 10 |
| latest print Q2 2016 (2016-07-29 to 2016-10-21) | 13 | +30.1% | +23.5% to +39.6% | 6 | 1 | +9.1% | 7 |
| latest print Q3 2016 (2016-10-28 to 2016-12-30) | 10 | +22.8% | -0.7% to +36.1% | 3 | 2 | +12.5% | 7 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +5.4% to +47.8%
1y range -5.8 31.2 excess 2y -28.4 3.7
drawdown -19.4 -17.6

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +12.8% | +0.8% to +24.8% | 0 | 0 | +5.1% | 52 |
| FY16E €0.96 (2017-01-06 to 2017-02-24) | 8 | +12.1% | +0.8% to +18.6% | 0 | 0 | +4.8% | 8 |
| FY17E €0.96 (2017-03-02 to 2017-03-17) | 3 | +13.4% | +11.0% to +15.3% | 0 | 0 | +3.2% | 3 |
| FY17E €0.48 (2017-03-24 to 2017-12-29) | 41 | +13.0% | +3.9% to +24.8% | 0 | 0 | +5.9% | 41 |
| latest print Q3 2016 (2017-01-06 to 2017-02-24) | 8 | +12.1% | +0.8% to +18.6% | 0 | 0 | +4.8% | 8 |
| latest print Q4 2016 (2017-03-02 to 2017-05-05) | 10 | +15.3% | +11.0% to +17.4% | 0 | 0 | +3.3% | 10 |
| latest print Q1 2017 (2017-05-11 to 2017-07-21) | 11 | +12.4% | +3.9% to +24.8% | 0 | 0 | +10.0% | 11 |
| latest print Q2 2017 (2017-07-28 to 2017-10-20) | 13 | +12.7% | +9.8% to +20.4% | 0 | 0 | +9.6% | 13 |
| latest print Q3 2017 (2017-10-27 to 2017-12-29) | 10 | +11.5% | +6.8% to +15.7% | 0 | 0 | +4.1% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -39.7% to +9.7%
1y range -5.5 31.2 excess 2y -20.6 -2.1
drawdown -22.2 -19.4

Landing after two years, nearest scenario price: BULL 168, BASE 33, XBULL 7.

# ENI 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 209 models of 2018-2021 were built, validated, firewalled, documented, committed and pushed (retro/README.md, "ENI 2018-2021"). Hypotheses only: none may feed
the fact sheet, the builder, the engine or any rule of any ticker. Tables: `python3 retro/generators/eni/findings_tables.py 2018,2019,2020,2021`. The dates overlap heavily: they are about one slide, one collapse and one recovery.

**Dividends checked.** Yahoo's 19 dividends from 2018-05-21 to 2024-11-18 equal the interim, final and quarterly amounts in Eni's documents (the 20-Fs for FY2021 to FY2024 were opened for this label check only). Nothing was changed.

## What happened, in one paragraph

The share moved between €12.66 and €16.55 to mid-February 2020, fell to €5.92 (2020-10-29) with the pandemic and stood at €12.22 on 2021-12-30. The models said RICH or FAIR on every date to 2020-03-06, and that was right: the median date of 2018 lost about a third of its value in two years.
They said CHEAP for six weeks in the collapse, RICH again for most of the low, and CHEAP from 2021-02-19. The first and the last call were useful; the one in the middle was the costliest error of the ENI series.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| CHEAP | 53 | +47.9% | +32.3% to +144.3% | 49 | 53 | 53 |
| FAIR | 13 | -30.6% | -37.2% to -26.8% | 0 | 0 | 0 |
| RICH | 143 | -5.0% | -50.3% to +134.3% | 42 | 44 | 99 |
| every date | 209 | +6.7% | -50.3% to +144.3% | 91 | 97 | 152 |

| Stretch | Dates | Median 2-yr return | Range | Call held |
|---|---:|---:|---|---:|
| RICH, 2018-01-05 to 2018-11-09 | 45 | -36.4% | -50.3% to +9.3% | 45 |
| FAIR, 2018-11-16 to 2019-02-08 | 13 | -30.6% | -37.2% to -26.8% | 0 |
| RICH, 2019-02-15 to 2020-03-06 | 56 | -14.3% | -30.5% to +37.5% | 54 |
| CHEAP, 2020-03-13 to 2020-04-17 | 6 | +79.6% | +56.9% to +106.3% | 6 |
| RICH, 2020-04-24 to 2021-02-12, but for one date | 42 | +74.0% | +36.8% to +134.3% | 0 |
| CHEAP, 2020-10-29 | 1 | +144.3% | | 1 |
| CHEAP, 2021-02-19 to 2021-12-30 | 46 | +46.4% | +32.3% to +72.2% | 46 |

## Observations (hypotheses)

1. **RICH was wrong at the bottom, for the reason seen in 2016.** From 2020-04-24 to 2021-02-12, 42 RICH dates at €6.44 to €9.51 all cleared the hurdle. The multiple was at the bottom of its own range; what made the class was the last quarter's sales
   fall (-25% to -56%) carried forward two years, and volume signals at BEAR. For this share the rule has now failed at two troughs. Hypothesis: for a commodity producer, a quarter's sales fall that comes from prices says little about the next two years.
2. **The same rule was right by accident in 2021.** The 23 dates from 2021-07-30 rest on sales growth of +84% to +100% against 2020's collapse, which nobody would forecast. They returned +32.3% to +56.8%. The 23 CHEAP dates before them, with BASE at -28% and +5% a year, did as well
   (+47.9% median) on the low price alone.
3. **Distance to the EPP floor worked again,** after failing in 2014-2017: rank correlation with the two-year return -0.92.

   | Price against the EPP floor | Dates | Median 2-yr return | Range | Cleared 15%/yr |
   |---|---:|---:|---|---:|
   | more than 30% below | 18 | +88.2% | +62.4% to +144.3% | 18 |
   | 15 to 30% below | 61 | +55.4% | +34.7% to +90.9% | 61 |
   | 0 to 15% below | 17 | +39.4% | +32.3% to +56.1% | 17 |
   | up to 40% above | 57 | -14.4% | -31.4% to +33.5% | 1 |
   | more than 40% above | 56 | -35.1% | -50.3% to +9.3% | 0 |

   It needs care: the plain price ranked the dates just as well (-0.94), and the floor stood still because FY2018's €1.15 did. Three of four ranges support it; the one that does not is the one whose anchor was redrawn by restatements.
4. **The legacy tier read the low better than the class,** because it includes that distance: BUY and ACCUMULATE, 57 dates, all cleared the hurdle; AVOID, 101 dates, cleared it twice and returned a median -22.7%. In the 42 RICH dates of 2020-2021 the tier said ACCUMULATE or BUY on 19 and never AVOID.
   Hypothesis for the live model: when class and tier disagree after a collapse, show both and do not let the class overrule the floor.
5. **The volume and margin signals pointed the wrong way:** rank correlations production -0.68, sales -0.53, the pre-tax margin -0.39, refinery runs -0.34, gas sales -0.18; the model's adjusted gap only +0.16. The worse the last quarter, the better the next two years. In the three ranges where this was measured, no volume signal has ranked the outcomes the right way twice.
6. **An old anchor can still be a good one.** FY2018's €1.15 stood for nearly three years over two excluded ones, and was closer to normal earnings than €0.04 or a loss. The 2014-2017 findings called old anchors unreliable; here the redrawn ones were the unreliable ones. Name the age, and ask what the
   company has earned since.
7. **The late change to the refining figure made the score worse, not better.** Q1 and Q2 2020 without ADNOC Refining turned 14 dates from CHEAP to RICH; all 14 cleared the hurdle, so the CHEAP calls would have held and the RICH ones failed. It was adopted on the releases' own words before any outcome was computed.
8. **The dividend said more than the class at one point.** The cut from €0.86 to a €0.36 floor (2020-07-30) came three months before the low, and the return to €0.86 (2021-07-30) when the share had already risen by two thirds from its low. As in 2015, the cut followed the fall: buyers after it earned +57.1% to +144.3%.
9. **SPY was out of reach** on every date to April 2020 but two, and was beaten on every date from 2020-04-24. The excess return also carries the dollar.

**What a reader could take from it.** Across fourteen years of this share the usable pattern is a price well under the EPP floor after a long fall, against a class that turns RICH just then because sales have fallen. Selling worked the other way round: RICH with sales mostly still growing, at €13 to €16.55 in 2018, preceded the worst
returns. One share and three oil cycles cannot prove either; test both on other producers first.

## Tables

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-09) | 45 | -36.4% | -50.3% to +9.3% | 0 | 0 | -22.0% | 45 |
| class FAIR, legacy tier WATCHLIST (2018-11-16 to 2018-12-28) | 7 | -30.1% | -37.2% to -27.4% | 0 | 0 | -34.6% | 0 |
| FY17E €0.48 (2018-01-05 to 2018-02-09) | 6 | +7.1% | -0.2% to +9.3% | 0 | 0 | -0.5% | 6 |
| FY18E €0.95 (2018-02-16 to 2018-03-09) | 4 | +4.6% | -28.2% to +6.7% | 0 | 0 | +4.4% | 4 |
| FY18E €0.94 (2018-03-16 to 2018-12-28) | 42 | -36.7% | -50.3% to -25.4% | 0 | 0 | -28.7% | 35 |
| latest print Q3 2017 (2018-01-05 to 2018-02-09) | 6 | +7.1% | -0.2% to +9.3% | 0 | 0 | -0.5% | 6 |
| latest print Q4 2017 (2018-02-16 to 2018-04-20) | 10 | -28.2% | -42.2% to +6.7% | 0 | 0 | -1.8% | 10 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | -35.3% | -39.6% to -25.4% | 0 | 0 | -22.0% | 13 |
| latest print Q2 2018 (2018-07-27 to 2018-10-19) | 13 | -42.7% | -50.3% to -37.3% | 0 | 0 | -31.9% | 13 |
| latest print Q3 2018 (2018-10-26 to 2018-12-28) | 10 | -30.9% | -49.6% to -27.4% | 0 | 0 | -34.6% | 3 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -28.2% to +5.2%
1y range -14.8 18.5 excess 2y -87.6 -12.6
drawdown -63.1 -22.2

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2019-01-04 to 2019-02-08) | 6 | -30.6% | -35.1% to -26.8% | 0 | 0 | -40.3% | 0 |
| class RICH, legacy tier AVOID (2019-02-15 to 2019-12-27) | 46 | -16.7% | -30.5% to +1.9% | 0 | 0 | -36.3% | 46 |
| FY18E €0.94 (2019-01-04 to 2019-02-08) | 6 | -30.6% | -35.1% to -26.8% | 0 | 0 | -40.3% | 0 |
| FY19E €1.17 (2019-02-15 to 2019-03-08) | 4 | -27.2% | -30.5% to -22.7% | 0 | 0 | -45.1% | 4 |
| FY19E €1.15 (2019-03-15 to 2019-12-27) | 42 | -14.8% | -27.0% to +1.9% | 0 | 0 | -34.8% | 42 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | -30.6% | -35.1% to -26.8% | 0 | 0 | -40.3% | 0 |
| latest print Q4 2018 (2019-02-15 to 2019-04-18) | 10 | -25.5% | -30.5% to -22.7% | 0 | 0 | -45.8% | 10 |
| latest print Q1 2019 (2019-04-25 to 2019-07-19) | 13 | -20.1% | -25.9% to -14.3% | 0 | 0 | -39.9% | 13 |
| latest print Q2 2019 (2019-07-26 to 2019-10-18) | 13 | -12.8% | -22.7% to -2.4% | 0 | 0 | -33.4% | 13 |
| latest print Q3 2019 (2019-10-25 to 2019-12-27) | 10 | -3.2% | -6.6% to +1.9% | 0 | 0 | -25.1% | 10 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -11.3% to +19.9%
1y range -52.1 5.4 excess 2y -82.0 -51.2
drawdown -63.1 -58.9

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-03-06) | 10 | +12.8% | -3.4% to +37.5% | 2 | 0 | -14.0% | 8 |
| class CHEAP, legacy tier BUY (2020-03-13 to 2020-10-29) | 2 | +144.3% | +106.3% to +144.3% | 2 | 2 | +112.1% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-20 to 2020-03-27) | 2 | +91.3% | +78.7% to +91.3% | 2 | 0 | +56.8% | 2 |
| class CHEAP, legacy tier WATCHLIST (2020-04-03 to 2020-04-17) | 3 | +61.6% | +56.9% to +79.6% | 3 | 1 | +24.6% | 3 |
| class RICH, legacy tier ACCUMULATE (2020-04-24 to 2020-11-20) | 13 | +71.5% | +57.1% to +103.6% | 13 | 13 | +58.3% | 0 |
| class RICH, legacy tier WATCHLIST (2020-04-30 to 2020-12-30) | 17 | +67.7% | +36.8% to +84.5% | 17 | 17 | +44.7% | 0 |
| class RICH, legacy tier BUY (2020-09-25 to 2020-11-06) | 6 | +99.6% | +81.2% to +134.3% | 6 | 6 | +92.3% | 0 |
| FY19E €1.15 (2020-01-03 to 2020-02-21) | 8 | +11.6% | -3.4% to +16.9% | 0 | 0 | -14.8% | 8 |
| FY20E €1.15 (2020-02-28 to 2020-12-30) | 45 | +71.8% | +34.9% to +144.3% | 45 | 39 | +48.2% | 7 |
| latest print Q3 2019 (2020-01-03 to 2020-02-21) | 8 | +11.6% | -3.4% to +16.9% | 0 | 0 | -14.8% | 8 |
| latest print Q4 2019 (2020-02-28 to 2020-04-17) | 8 | +78.7% | +34.9% to +106.3% | 8 | 2 | +35.7% | 6 |
| latest print Q1 2020 (2020-04-24 to 2020-07-24) | 14 | +67.7% | +36.8% to +89.7% | 14 | 14 | +42.0% | 0 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | +71.5% | +57.1% to +107.6% | 13 | 13 | +65.1% | 0 |
| latest print Q3 2020 (2020-10-29 to 2020-12-30) | 10 | +84.5% | +67.5% to +144.3% | 10 | 10 | +49.8% | 1 |
3y (53 dates with one): 44 of 53 cleared, 45 beat SPY; range +12.5% to +199.6%
1y range -35.5 120.9 excess 2y -55.1 123.5
drawdown -58.9 -26.7

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2021-01-08 to 2021-02-12) | 6 | +83.5% | +70.3% to +89.6% | 6 | 6 | +49.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2021-02-19 to 2021-07-23) | 11 | +47.9% | +42.7% to +72.2% | 11 | 11 | +27.7% | 11 |
| class CHEAP, legacy tier WATCHLIST (2021-02-26 to 2021-06-25) | 12 | +45.2% | +34.7% to +55.4% | 12 | 12 | +26.3% | 12 |
| class CHEAP, legacy tier BUY (2021-07-30 to 2021-12-30) | 23 | +41.8% | +32.3% to +56.8% | 23 | 23 | +16.2% | 23 |
| FY20E €1.15 (2021-01-08 to 2021-02-12) | 6 | +83.5% | +70.3% to +89.6% | 6 | 6 | +49.9% | 0 |
| FY21E €1.15 (2021-02-19 to 2021-12-30) | 46 | +46.4% | +32.3% to +72.2% | 46 | 46 | +24.6% | 46 |
| latest print Q3 2020 (2021-01-08 to 2021-02-12) | 6 | +83.5% | +70.3% to +89.6% | 6 | 6 | +49.9% | 0 |
| latest print Q4 2020 (2021-02-19 to 2021-04-23) | 10 | +50.0% | +34.7% to +72.2% | 10 | 10 | +27.2% | 10 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | +46.7% | +37.7% to +59.1% | 13 | 13 | +25.1% | 13 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | +52.4% | +36.5% to +56.8% | 13 | 13 | +25.2% | 13 |
| latest print Q3 2021 (2021-10-29 to 2021-12-30) | 10 | +37.7% | +32.3% to +46.1% | 10 | 10 | +14.7% | 10 |
3y (52 dates with one): 38 of 52 cleared, 48 beat SPY; range +26.2% to +108.0%
1y range 0.7 70.5 excess 2y 31.4 80.7
drawdown -26.7 -26.7

Landing after two years, nearest scenario price: BASE 88, BEAR 63, BULL 58.

# ENI 2022-2026: findings (HINDSIGHT)

**Everything below is hindsight,** written after the 259 models of 2022-2026 were built, validated, firewalled, documented, committed and pushed (retro/README.md, "ENI 2022-2026"). Hypotheses only: none may feed
the fact sheet, the builder, the engine or any rule of any ticker. Tables: `python3 retro/generators/eni/findings_tables.py 2022,2023,2024`. The dates overlap heavily: they are about one flat stretch of three years and one steep rise from 2025.
Scored with closes to 2026-12-22, so 155 dates (to 2024-12-20) have two years, 207 have one, and the last 104 calls, all RICH, are not judged yet. Yahoo has no SPY close for 2026-12-22; a horizon that ends there takes the close of 2026-12-21.

**Dividends checked.** Yahoo's 20 dividends from 2022-05-23 to 2026-12-07 equal the amounts in Eni's documents, the extraordinary €0.46 included. Nothing was changed.

## What happened, in one paragraph

The share stood between €10.80 and €15.73 from 2022 to the end of 2024, touched €11.50 on 2025-04-11, rose to €27.65 (2026-10-23) and closed at €23.63 on 2026-12-18. The models said CHEAP on every date of 2022 and 2023, mostly FAIR in 2024 and RICH on every date from
2024-10-25. **That is the wrong order: the later and dearer the call, the better the return.** No CHEAP date of 2023 beat SPY or cleared the hurdle; every FAIR and RICH date of 2024 did both.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| CHEAP, 2022 | 52 | +26.1% | +8.2% to +48.2% | 21 | 19 | 34 |
| CHEAP, 2023 | 52 | +16.9% | -0.8% to +31.2% | 0 | 0 | 0 |
| CHEAP, 2024 | 7 | +27.7% | +19.6% to +83.0% | 1 | 2 | 2 |
| FAIR, 2024 | 34 | +72.4% | +42.3% to +98.7% | 34 | 34 | 4 |
| RICH, 2024 | 10 | +98.6% | +65.0% to +108.1% | 10 | 10 | 0 |
| every date | 155 | +26.3% | -0.8% to +108.1% | 66 | 65 | 40 |

## Observations (hypotheses)

1. **CHEAP on peak earnings failed again.** From 2023-02-24 to 2024-02-09 the price was 3.1x to 3.9x FY2022's €3.93 to €3.95, the lowest multiple of the whole series, and none of those calls held but the last. EPS then fell to €1.40 and €0.78. This is 2008 over again (36 dates to
   September 2008, none above zero), so it is the most repeated error of the ENI series.
2. **The distance to the EPP floor failed for the same reason.** Its rank correlation with the two-year return is +0.59, the wrong sign. The 45 dates more than 60% below the floor returned a median +17.8% and none cleared the hurdle; the 24 dates 10% to 40% above it
   returned +79.5% and all did. The floor is a multiple of the anchor EPS: when the anchor is a peak, a deep discount to the floor measures the peak.
3. **The 2024 classes stood on reported EPS that special charges had cut.** With the company's adjusted EPS the 34 FAIR dates of 2024 read CHEAP (the sensitivity run made before any outcome), and all 34 cleared the hurdle. It cuts both ways: the same figures call 2022 and
   2023 CHEAP too, which failed. The choice of EPS was made on the rule, in 2008, and stays.
4. **Volumes ranked the right way for once:** production +0.58 and gas sales +0.49, refinery runs -0.28, sales -0.08, the pre-tax margin +0.09. In 2018-2021 production had -0.68. A sign that turns from one range to the next is no signal.
5. **The price paid did not matter within the range** (rank correlation -0.07), unlike in every earlier one: the share moved sideways and what counted was how near the date was to the rise of 2025-2026. Any measure that drifted upwards with time looks good here.
6. **The rise came from outside the inputs.** Buybacks of €1.4 to €2.4 billion a year, the sale of minority stakes in Enilive and Plenitude at stated valuations, falling debt and, in 2026, higher prices: the models quote most of it and use none but the share count. Hypothesis for the live model: for a company that
   sells stakes in its parts, set the stated valuations beside the multiple of the group.
7. **The open calls are RICH, and so far the first half of them is wrong.** The 51 dates of 2025 with a full year returned a median +64.4%, 50 points more than SPY, and none lagged it. The 25 dates of 2026 with six months returned a median +15.0%. The test is over two years, so none of these calls is judged; the first is due on 2026-12-27.

**What a reader could take from it.** Ask first where in the cycle the anchor EPS stands. A multiple of 3x to 4x the best year on record was a warning, twice; a multiple of 10x a year cut by charges was no reason to stay away. One share cannot prove either.

## Tables

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | +26.5% | +8.2% to +48.2% | 19 | 21 | +8.8% | 34 |
| FY21E €1.15 (2022-01-07 to 2022-02-11) | 6 | +23.8% | +18.8% to +35.4% | 1 | 6 | +7.2% | 6 |
| FY22E €1.69 (2022-02-18 to 2022-03-11) | 4 | +25.3% | +16.4% to +25.8% | 0 | 3 | +8.8% | 3 |
| FY22E €1.6 (2022-03-18 to 2022-12-30) | 42 | +27.8% | +8.2% to +48.2% | 18 | 12 | +11.7% | 25 |
| latest print Q3 2021 (2022-01-07 to 2022-02-11) | 6 | +23.8% | +18.8% to +35.4% | 1 | 6 | +7.2% | 6 |
| latest print Q4 2021 (2022-02-18 to 2022-04-22) | 10 | +25.3% | +16.4% to +27.8% | 0 | 9 | +6.0% | 9 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +27.8% | +13.9% to +48.2% | 5 | 2 | +10.2% | 6 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +38.1% | +33.6% to +47.7% | 13 | 4 | +25.6% | 13 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +12.7% | +8.2% to +22.1% | 0 | 0 | +6.6% | 0 |
3y (52 dates with one): 9 of 52 cleared, 2 beat SPY; range +4.1% to +63.9%
1y range -1.7 49.4 excess 2y -50.7 32.2
drawdown -26.7 -18.0

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-29) | 52 | +17.1% | -0.8% to +31.2% | 0 | 0 | +0.2% | 0 |
| FY22E €1.6 (2023-01-06 to 2023-02-17) | 7 | +9.2% | +6.9% to +12.2% | 0 | 0 | -0.6% | 0 |
| FY23E €3.93 (2023-02-24 to 2023-03-10) | 3 | +17.1% | +15.5% to +20.6% | 0 | 0 | +5.7% | 0 |
| FY23E €3.95 (2023-03-17 to 2023-12-29) | 42 | +18.0% | -0.8% to +31.2% | 0 | 0 | +0.2% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-02-17) | 7 | +9.2% | +6.9% to +12.2% | 0 | 0 | -0.6% | 0 |
| latest print Q4 2022 (2023-02-24 to 2023-04-21) | 9 | +17.1% | -0.8% to +31.2% | 0 | 0 | +5.7% | 0 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +17.8% | +6.4% to +26.3% | 0 | 0 | +4.3% | 0 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +16.6% | +8.6% to +22.2% | 0 | 0 | -5.2% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +19.1% | +15.4% to +23.2% | 0 | 0 | -6.4% | 0 |
3y (51 dates with one): 44 of 52 cleared, 36 beat SPY; range +33.3% to +115.8%
1y range -10.4 26.8 excess 2y -54.9 -13.5
drawdown -28.6 -19.2

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2024-01-05 to 2024-02-09) | 6 | +27.7% | +19.6% to +38.9% | 1 | 0 | +0.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2024-02-16 to 2024-10-18) | 33 | +72.2% | +42.3% to +98.7% | 33 | 33 | +25.9% | 4 |
| class RICH, legacy tier WATCHLIST (2024-04-12 to 2024-12-13) | 9 | +98.2% | +65.0% to +108.1% | 9 | 9 | +53.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2024-06-07 to 2024-06-07) | 1 | +83.0% | +83.0% to +83.0% | 1 | 1 | +25.6% | 1 |
| class FAIR, legacy tier ACCUMULATE (2024-06-14 to 2024-06-14) | 1 | +87.1% | +87.1% to +87.1% | 1 | 1 | +31.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-12-20 to 2024-12-20) | 1 | +105.8% | +105.8% to +105.8% | 1 | 1 | +75.9% | 0 |
| FY23E €3.95 (2024-01-05 to 2024-02-09) | 6 | +27.7% | +19.6% to +38.9% | 1 | 0 | +0.1% | 1 |
| FY24E €1.4 (2024-02-16 to 2024-12-20) | 45 | +77.1% | +42.3% to +108.1% | 45 | 45 | +31.1% | 5 |
| latest print Q3 2023 (2024-01-05 to 2024-02-09) | 6 | +27.7% | +19.6% to +38.9% | 1 | 0 | +0.1% | 1 |
| latest print Q4 2023 (2024-02-16 to 2024-04-19) | 10 | +65.0% | +42.3% to +77.1% | 10 | 10 | +4.4% | 4 |
| latest print Q1 2024 (2024-04-25 to 2024-07-19) | 13 | +69.6% | +55.1% to +87.1% | 13 | 13 | +25.6% | 1 |
| latest print Q2 2024 (2024-07-26 to 2024-10-18) | 13 | +82.0% | +69.3% to +98.7% | 13 | 13 | +40.0% | 0 |
| latest print Q3 2024 (2024-10-25 to 2024-12-20) | 9 | +99.0% | +86.7% to +108.1% | 9 | 9 | +56.1% | 0 |
3y: none yet
1y range -20.7 33.0 excess 2y -30.4 80.1
drawdown -28.6 -22.4
### 2025 and 2026 (no two-year horizon yet)

| Dates | Horizon | Scored | Median return | Range | Median against SPY | Beat SPY |
|---|---|---:|---:|---|---:|---:|
| 2025 | one year | 51 | +64.4% | +24.3% to +117.3% | +50.2 points | 51 |
| 2025 | six months | 52 | +25.2% | +3.9% to +69.1% | +10.6 points | 43 |
| 2026 | six months | 25 | +15.0% | +0.2% to +41.8% | +12.2 points | 19 |

# ENI 2008-2026: across all years (HINDSIGHT)

**Hindsight only,** like everything in this file: hypotheses for the live model, never inputs. The figures and tables come from `python3 retro/tools/all_years_summary.py ENI` (`--check` proves that the tables below still match the archive).
990 weekly dates, 886 with a two-year outcome (2008-01-04 to 2024-12-20). They overlap, so they are about four oil cycles, not 886 observations. Returns are in euros with dividends; SPY is in dollars.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 261 | 109 (42%) | 27% | +20.3% | -10.9 | 31% |
| FAIR | 126 | 27 (21%) | 32% | +20.7% | -16.2 | 28% |
| RICH | 499 | 416 (83%) | 73% | +7.8% | -19.9 | 14% |
| All | 886 | 552 (62%) |  | +13.4% | -17.2 | 21% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 13.76-26.65 | 49/3/0 | -11.8% | -7.1 | 1 | 10 of 52 |
| 2009 | 12.30-18.04 | 31/5/17 | +6.0% | -33.2 | 4 | 22 of 53 |
| 2010 | 14.91-18.37 | 3/2/47 | +19.5% | -10.1 | 0 | 39 of 52 |
| 2011 | 12.37-18.33 | 9/30/13 | +21.8% | -9.6 | 12 | 35 of 52 |
| 2012 | 15.39-18.70 | 4/34/14 | +15.0% | -26.8 | 7 | 16 of 52 |
| 2013 | 15.48-19.33 | 1/5/47 | +0.9% | -27.4 | 0 | 47 of 53 |
| 2014 | 13.77-20.24 | 0/0/51 | -15.4% | -28.5 | 0 | 49 of 51 |
| 2015 | 13.50-17.23 | 0/0/53 | +2.2% | -22.8 | 0 | 50 of 53 |
| 2016 | 11.66-15.47 | 0/0/52 | +25.8% | -9.4 | 12 | 40 of 52 |
| 2017 | 12.96-15.72 | 0/0/52 | +12.8% | -10.3 | 0 | 52 of 52 |
| 2018 | 13.38-16.55 | 0/7/45 | -35.3% | -52.5 | 0 | 45 of 52 |
| 2019 | 13.04-15.85 | 0/6/46 | -18.8% | -69.5 | 0 | 46 of 52 |
| 2020 | 5.92-14.11 | 7/0/46 | +70.0% | +30.7 | 45 | 15 of 53 |
| 2021 | 8.35-12.67 | 46/0/6 | +47.9% | +45.0 | 52 | 46 of 52 |
| 2022 | 10.80-14.30 | 52/0/0 | +26.1% | -3.7 | 19 | 34 of 52 |
| 2023 | 12.16-15.51 | 52/0/0 | +16.9% | -31.0 | 0 | 0 of 52 |
| 2024 | 12.72-15.73 | 7/34/10 | +76.2% | +34.2 | 46 | 6 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 218 | +18.9% | -17.3 | 26% |
| tier ACCUMULATE | 66 | +20.2% | -5.0 | 45% |
| tier WATCHLIST | 171 | +37.2% | -4.8 | 47% |
| tier AVOID | 431 | +5.2% | -21.8 | 5% |
| price below the EPP floor | 267 | +30.8% | -6.4 | 42% |
| price above the EPP floor | 619 | +7.8% | -19.4 | 12% |
| CHEAP on the highest EPS of the history | 159 | +15.6% | -20.3 | 13% |
| CHEAP on a lower EPS | 102 | +39.7% | +22.7 | 59% |
| label holds in every robustness variant | 533 | +12.7% | -15.4 | 17% |
| label changes in some variant | 353 | +15.3% | -19.7 | 27% |

1. **The labels told little apart.** 552 of 886 calls held (62%), but calling RICH on every date would have held 73%. RICH did better than that baseline (83%) and so did CHEAP (42% against 27%); FAIR did worse (21% against 32%). The median CHEAP date returned +20.3%, the median FAIR one +20.7% and the median RICH one +7.8%.
2. **What RICH and AVOID were good for: staying out.** AVOID beat SPY on 20 of 431 dates and returned a median +5.2%. It held best in 2013-2015 and 2017-2019. It missed the two best entries: most of 2020 (RICH, though the tier never said AVOID there) and late 2024 onwards.
3. **CHEAP depends on the earnings under it. This is the clearest split in the file.** On the highest EPS of the history: 159 dates, median +15.6%, 13% beat SPY (2008 and early 2009, then 2022 to February 2024). On a lower EPS: 102 dates, median +39.7%, 59% beat SPY (mostly 2009, 2011, 2020 and 2021). Hypothesis for the live
   model: for a commodity producer, do not act on CHEAP while the EPS in use is a record; ask for CHEAP on ordinary or poor earnings. Test it on other producers first, on dates that did not suggest it.
4. **The plain price ranked the dates best:** rank correlation with the two-year return -0.63 over all dates, and the right sign within each of the 17 years. The P/E percentile and the distance to the EPP floor follow at -0.47 each. Much of this is built in: a share that traded between €6 and €20 for most of
   seventeen years pays whoever buys low, and nobody knew the range beforehand.
5. **The model's own summary scores added nothing.** The adjusted gap has the right sign in 8 of 17 years and the proxy composite in 6 of 17 (-0.06 over all dates). They carry the quarter's sales growth and volumes, which pointed one way in one range and the other way in the next.
6. **Below the EPP floor** the median was +30.8% against +7.8% above it, but it beat SPY only in 2020 and 2021 (90 of 96 dates), with little elsewhere (21 of 171). It needs observation 3 beside it: the floor is only as good as the anchor.
7. **Robust labels were not better labels.** Dates whose class holds in all eight variants held more often (69% against 52%), because most are RICH; their median return was lower (+12.7% against +15.3%) and they beat SPY less often (17% against 27%).
8. **SPY won most of the time:** 188 of 886 dates beat it, 157 of them entered in 2020, 2021, 2022 and 2024.

**Where it stands on the last date.** 2026-12-18: €23.63, RICH, AVOID, 30.3x FY2025's €0.78 against a 14.1x median. The 52 unscored dates with one year behind them, all RICH, returned a median +64.2% and all beat SPY. By the pattern above a RICH call on depressed earnings is the kind that failed in 2016, 2020 and
2024, while a high entry price went with a worse return within every year. The two disagree, so the file gives no clear answer, and its author says so.
