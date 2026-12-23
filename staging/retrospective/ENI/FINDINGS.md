# ENI 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed
(retro/README.md, "ENI"). These are hypotheses for the live model, to be tested on other tickers and periods; none may feed
`retro/facts/ENI.json`, `retro/build_eni.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate").
Tables: `python3 retro/generators/eni/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call
held" is `call_check_2y`). The benchmark is SPY in dollars, so the excess returns mix in the euro-dollar rate. `SERIES.md` prints "$" before
euro prices (the shared table's fixed sign). Weekly dates overlap heavily: 105 dates are about one fall and one partial recovery, not 105 observations.

## What happened, in one paragraph

The share fell from €25.17 (2008-01-04) to €12.30 (2009-03-06) and ended 2009 at €17.80. The models said CHEAP on 80 of 105 dates and never worse than ACCUMULATE.
It was not a good call: the median CHEAP date returned +2.6% over two years with dividends, 13 of 80 calls held, 6 beat SPY and 7 cleared the 15% a year hurdle.

| Class | Dates | Median 2-yr return | Range | Beat SPY | Cleared 15%/yr | Call held |
|---|---:|---:|---|---:|---:|---:|
| CHEAP | 80 | +2.6% | -34.1% to +63.6% | 6 | 7 | 13 |
| FAIR | 8 | +2.8% | -18.2% to +15.8% | 1 | 0 | 5 |
| RICH | 17 | -1.2% | -13.3% to +7.4% | 0 | 0 | 17 |
| every date | 105 | +1.9% | -34.1% to +63.6% | 7 | 7 | 35 |

## Observations (hypotheses)

1. **CHEAP failed because the multiple stood on peak earnings.** The 36 CHEAP dates to September 2008 returned a median -15.8%, none above zero. The price was 7.1x to 9.8x the
   standing EPS (€2.49, then €2.73), around or below its own median, while BASE carried sales growth of up to 39.5% forward. Earnings then halved. Hypothesis: for a commodity producer, a low
   multiple together with a high BASE rate that comes from prices is a warning, not a confirmation.
2. **The price paid did the work.** The 7 dates that cleared the hurdle were bought at €12.30 to €14.97, between 2008-10-10 and 2009-04-09, when the P/E on the standing EPS was 5.0x to
   6.2x. No date bought above €15 cleared it.
3. **RICH held 17 of 17,** the only class that separated anything: a median -1.2% against +7.1% for the 13 CHEAP dates mixed among them from May 2009. It came from falling sales in BASE, not from the
   multiple, which was about 7x. All 17 lie within five months, so this is one event.
4. **The class was lost at the wrong moment.** With the Q3 2009 release it went back to CHEAP on gas volumes and refinery runs, though earnings were down 58%; the eight dates returned a median
   of about +5% and none held. Hypothesis: volume signals say little about an oil group's profit when prices move this much.
5. **The dividend was most of the return.** Two-year returns include €1.80 to €2.51 a share of dividends, on prices of €12 to €27. The cut of the interim dividend in July 2009 was a
   plain signal the frozen rules do not read.
6. **BULL and XBULL were out of reach:** 53 dates landed nearest BASE and 52 nearest BEAR. The upper rates rest on 1999-2001, which starts from an oil-price trough and ends on a
   disposal gain. BEAR (-39.4% a year) looked extreme and was the better guide for 2008.
7. **SPY is a hard benchmark here:** from October 2008 no date beat it, by any class. The excess return also carries the dollar.

8. **Distance to the EPP floor ranked the outcomes better than the class did** (the same dates, so the same single cycle):

   | Price against the EPP floor | Dates | Median 2-yr return | Range |
   |---|---:|---:|---|
   | more than 15% below | 16 | +16.6% | -1.5% to +63.6% |
   | 0 to 15% below | 42 | +7.2% | -19.4% to +37.1% |
   | up to 10% above | 35 | -9.5% | -25.0% to +20.6% |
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
| latest print Q3 2008 (2008-10-31 to 2008-12-23) | 9 | +6.3% | +0.9% to +18.7% | 0 | 0 | -7.1% | 0 |

3y (52 dates with one): 0 of 52 cleared, 1 beat SPY; range -24.6% to +33.7%

1y range -39.6 32.8 excess 2y -40.4 7.8

drawdown -54.3 -31.0

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-10) | 21 | +25.0% | +7.1% to +63.6% | 6 | 0 | +2.8% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2009-02-13 to 2009-12-18) | 10 | +6.6% | +1.9% to +20.6% | 0 | 0 | -4.9% | 0 |
| class FAIR, legacy tier ACCUMULATE (2009-05-08 to 2009-12-30) | 3 | +3.3% | +2.2% to +15.8% | 0 | 0 | -10.0% | 2 |
| class FAIR, legacy tier BUY (2009-05-15 to 2009-05-29) | 2 | +15.5% | +9.6% to +15.5% | 0 | 0 | -3.1% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-06-05 to 2009-10-23) | 11 | +0.2% | -13.3% to +6.3% | 0 | 0 | -6.1% | 11 |
| class RICH, legacy tier BUY (2009-07-31 to 2009-09-04) | 6 | -2.9% | -10.2% to +7.4% | 0 | 0 | +1.7% | 6 |
| FY08E €2.73 (2009-01-02 to 2009-02-06) | 6 | +19.5% | +8.0% to +22.1% | 0 | 0 | -2.7% | 0 |
| FY09E €2.43 (2009-02-13 to 2009-12-30) | 47 | +6.6% | -13.3% to +63.6% | 6 | 0 | -3.4% | 25 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +19.5% | +8.0% to +22.1% | 0 | 0 | -2.7% | 0 |
| latest print Q4 2008 (2009-02-13 to 2009-04-17) | 10 | +34.7% | +20.6% to +63.6% | 6 | 0 | +11.1% | 6 |
| latest print Q1 2009 (2009-04-24 to 2009-07-24) | 14 | +11.8% | +2.0% to +26.3% | 0 | 0 | -1.7% | 4 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | -4.4% | -13.3% to +7.4% | 0 | 0 | -3.6% | 13 |
| latest print Q3 2009 (2009-10-30 to 2009-12-30) | 10 | +4.2% | +1.9% to +10.9% | 0 | 0 | -6.0% | 2 |

3y (53 dates with one): 3 of 53 cleared, 0 beat SPY; range +7.0% to +69.1%

1y range -9.9 50.7 excess 2y -58.4 -7.5

drawdown -34.4 -21.3
