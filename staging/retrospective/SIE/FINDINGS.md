# SIE 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "SIE"). These are hypotheses
for the live model, to be tested on other tickers and periods. None may feed `retro/facts/SIE.json`, `retro/build_sie.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are
separate"). Tables: `python3 retro/generators/sie/findings_tables.py 2008` and `2009` (2-year total returns from `outcome.json`, in euros, dividends in; "call held" is `call_check_2y`).
The benchmark is SPY in dollars, so the excess returns mix the euro-dollar rate into the comparison. `SERIES.md` prints "$" before euro prices. Weekly dates overlap heavily:
105 dates are far fewer independent observations.

## What happened, in one paragraph

The share fell from €103.30 (2008-01-04) to a weekly close of €38.49 on 2009-03-06 and ended 2009 at €64.21. Over two years, dividends in, the 52 dates of 2008 returned -33.5% to +121.8% and the 53
of 2009 +8.6% to +159.0%. 46 of the 105 cleared the 15%/yr hurdle (12 in 2008, 34 in 2009) and 91 beat SPY. The call check held on 86: 86 of the 100 CHEAP dates and none of the 5 RICH.

## Observations (hypotheses)

1. **The class did not time the entry; the legacy tier did better.** CHEAP on every date to November 2009 covers both the 34% loss from January 2008 and the 159% gain from March 2009. Within CHEAP, the
   tier BUY (60 dates) returned a median +30.7% in 2008 and +100.9% in 2009, ACCUMULATE (39 dates) +0.6% and +19.5%. 45 of the 46 dates that cleared the hurdle were BUY. With FY2001's €0.10 in the
   history the adjusted gap is positive everywhere, so Ratio B carried what information there was. Hypothesis: when one year makes a scenario absurd, rank by Ratio B, not by the gap.
2. **The first eleven CHEAP dates were wrong outright.** From 2008-01-04 to 03-14 the stock stood at 20-26x FY2007's record €3.99 and lagged SPY over two years. The first date the call held is
   2008-03-20, the model after the release on the project charges and a 16% fall in a week.
3. **Keeping FY2007's €3.99 after the FY2008 charges matched what followed.** The seven dates of 2008 after the Q4 release returned +84% to +122%. At the reported €1.90 most of them, and of the winter
   dates, would read RICH or FAIR. The exclusion was made on the one-off test before any outcome. It is a near case and one event, so it confirms nothing about the rule.
4. **RICH was wrong on 5 of 5 against SPY's return, right against the hurdle.** The December 2009 dates returned +20.4% to +27.9% over two years: above SPY, under the 32.2% hurdle. RICH came from BASE
   carrying the trough quarter's -7% forward two years.
5. **The company's outlook lagged.** "€8.0 to €8.5 billion" of Total Sectors profit was given on 2008-07-30, called "more ambitious" twice and replaced on 2009-04-29. No model used it: it is another measure.
6. **One cycle.** The range is one fall and one recovery. The best entries were the weeks of the highest realized volatility, which no signal here identifies.

## Tables

### 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2008-01-04 to 2008-01-04) | 1 | -33.5% | -33.5% to -33.5% | 0 | 0 | -47.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-11 to 2008-09-26) | 25 | +0.6% | -27.6% to +23.5% | 0 | 15 | -14.2% | 15 |
| class CHEAP, legacy tier BUY (2008-03-20 to 2008-12-23) | 26 | +30.7% | -4.6% to +121.8% | 12 | 26 | +14.8% | 26 |
| FY08E €3.99 (2008-01-04 to 2008-11-07) | 45 | +4.1% | -33.5% to +112.6% | 5 | 34 | -12.1% | 34 |
| FY09E €3.99 (2008-11-14 to 2008-12-23) | 7 | +97.6% | +83.8% to +121.8% | 7 | 7 | +56.1% | 7 |
| latest print Q4 FY07 (2008-01-04 to 2008-01-18) | 3 | -27.6% | -33.5% to -23.9% | 0 | 0 | -43.9% | 0 |
| latest print Q1 FY08 (2008-01-25 to 2008-04-25) | 14 | -10.6% | -24.7% to +14.3% | 0 | 6 | -27.2% | 6 |
| latest print Q2 FY08 (2008-05-02 to 2008-07-25) | 13 | +5.1% | -4.6% to +11.1% | 0 | 13 | -10.9% | 13 |
| latest print Q3 FY08 (2008-07-31 to 2008-11-07) | 15 | +14.3% | -1.0% to +112.6% | 5 | 15 | +0.5% | 15 |
| latest print Q4 FY08 (2008-11-14 to 2008-12-23) | 7 | +97.6% | +83.8% to +121.8% | 7 | 7 | +56.1% | 7 |

3y (52 dates with one): 11 of 52 cleared, 50 beat SPY; range -6.1% to +99.8%

1y range -51.3 64.7 excess 2y -17.2 71.5

drawdown -65.7 -31.7

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-08-21) | 34 | +100.9% | +22.7% to +159.0% | 33 | 34 | +69.9% | 34 |
| class CHEAP, legacy tier ACCUMULATE (2009-08-28 to 2009-11-27) | 14 | +19.5% | +8.6% to +34.2% | 1 | 11 | +38.0% | 11 |
| class RICH, legacy tier AVOID (2009-12-04 to 2009-12-30) | 5 | +22.7% | +20.4% to +27.9% | 0 | 5 | +35.1% | 0 |
| FY09E €3.99 (2009-01-02 to 2009-11-27) | 48 | +83.3% | +8.6% to +159.0% | 34 | 45 | +59.8% | 45 |
| FY10E €3.4 (2009-12-04 to 2009-12-30) | 5 | +22.7% | +20.4% to +27.9% | 0 | 5 | +35.1% | 0 |
| latest print Q4 FY08 (2009-01-02 to 2009-01-23) | 4 | +118.2% | +72.8% to +129.1% | 4 | 4 | +76.8% | 4 |
| latest print Q1 FY09 (2009-01-28 to 2009-04-24) | 13 | +119.5% | +96.9% to +159.0% | 13 | 13 | +80.1% | 13 |
| latest print Q2 FY09 (2009-04-30 to 2009-07-24) | 13 | +90.1% | +73.3% to +113.2% | 13 | 13 | +65.8% | 13 |
| latest print Q3 FY09 (2009-07-31 to 2009-11-27) | 18 | +21.2% | +8.6% to +67.3% | 4 | 15 | +40.2% | 15 |
| latest print Q4 FY09 (2009-12-04 to 2009-12-30) | 5 | +22.7% | +20.4% to +27.9% | 0 | 5 | +35.1% | 0 |

3y (53 dates with one): 18 of 53 cleared, 21 beat SPY; range +27.3% to +107.5%

1y range 18.5 79.4 excess 2y -6.4 69.3

drawdown -35.1 -12.2
