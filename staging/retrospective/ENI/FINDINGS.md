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
