# DSV 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 101 models were built, validated, firewalled, committed and pushed (retro/README.md, "DSV"). These are hypotheses for the live model,
to be tested on other tickers and periods; none may feed `retro/facts/DSV.json`, `retro/build_dsv.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables:
`python3 retro/generators/dsv/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in kroner, dividends in; "call held" is `call_check_2y`). The benchmark is SPY in dollars, so
the excess returns mix the krone-dollar rate into the comparison (the owner's open question, as for NOV and BMW). Weekly dates overlap heavily: 101 dates are far fewer independent
observations, in one crash and one recovery. Four dates of October 2008 are missing.

**Third version.** The first findings (commit a4d84f6fe) described models whose current-year EPS ignored DSV's net profit outlooks, the second (469e78c79) models that used them only to April 2009. Both corrections apply a rule older than the series, but were made after outcomes had
been computed (retro/README.md, "DSV"), so **this series is not a clean blind test**: whoever compares it with others should know that. The share's returns are the same throughout; only the calls changed.

## What happened, in one paragraph

The share closed at DKK 101.50 on 2008-01-04, 125.25 at its high (2008-05-15), 37.00 at its low (2009-03-09) and 94.00 on 2009-12-30. Over two years, dividends in, the 48 dates of 2008 returned -26.7% to
+131.5% and the 53 of 2009 +9.9% to +230.4%. 46 of 101 dates cleared the 15%/yr hurdle: every date from 2008-10-31 to 2009-08-21, none of the 39 before, then 3 of the last 19. The models said CHEAP and BUY to 2009-07-24 but for two FAIR dates, then RICH and AVOID on the last 23. The call check held on 76 (67 of 76 CHEAP, 9 of 23 RICH, neither FAIR).

## Observations (hypotheses)

1. **One message for most of the crash.** CHEAP and BUY at DKK 125 and at 38, to July 2009. The 39 dates before the end of October 2008 lost up to 27% over two years, and none earned the hurdle, though 30 of them beat a falling SPY. The label carried no timing.
2. **The company's own forecast hid the peak.** From March to September 2008 the current-year EPS was DKK 7.76, from a budget holding a one-off gain of about DKK 440M (some 2.2 a share) that no rule takes out of an outlook. On the last full year's 5.4 the seven dates at the peak
   (30 April to 20 June, -14% to -27%) read RICH. That is an observation, not a reason to prefer the first build: hypothesis for the live model, strip an announced one-off from a net profit guide before using its multiple.
3. **The honest number gave the poorer call at the low.** The five dates of 2009-03-25 to 2009-04-24 used DSV's own depressed 2009 outlook (DKK 2.67); two of them turned FAIR just before +117% and +127%. An EPS at the bottom of a cycle makes a cheap share look fully priced.
4. **RICH on a trough EPS was mostly wrong, and not by much.** From 2009-07-31 the models set the price against DKK 1.98, then 1.41 (up to 66x) and said AVOID. Those 23 dates returned +10% to +63% over two years (median +17.8%): 7 cleared the hurdle, 16 did over three years, 14 beat SPY. The return was thinner than on the
   dates before, so the warning was not empty, but the reason given (an extreme multiple) was the cycle's low, not the price. Hypothesis: when an outlook's EPS is far below the last full year's, show the class on both and call neither firm.
5. **The floor may say more than the class.** Hypothesis: with one class to July 2009, the distance to the panic floor is what is left to rank entries. Not tested here.
6. **The gross margin misled.** It rose by 3 to 4 points in 2009 because ABX's air and sea business came in, scoring XBULL while profit fell. Hypothesis: a margin signal needs a note when a large purchase changes the mix.
7. **No conclusion here can choose between EPS readings** (reported, adjusted, outlook, 2004 in or out). Scoring them on this one recovery would be tuning on the outcome.

## Tables

### 2008 (48 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-23) | 48 | -3.1% | -26.7% to +131.5% | 9 | 39 | -15.4% | 39 |
| FY07E DKK 4.40 (2008-01-04 to 2008-02-29) | 9 | -5.2% | -12.1% to +5.8% | 0 | 9 | -25.3% | 9 |
| FY08E DKK 7.76 (2008-03-05 to 2008-09-26) | 30 | -4.3% | -26.7% to +30.4% | 0 | 21 | -15.4% | 21 |
| FY08E DKK 5.40 (2008-10-31 to 2008-12-23) | 9 | +116.0% | +57.2% to +131.5% | 9 | 9 | +81.7% | 9 |
| latest print Q3 2007 (2008-01-04 to 2008-02-29) | 9 | -5.2% | -12.1% to +5.8% | 0 | 9 | -25.3% | 9 |
| latest print Q4 2007 (2008-03-05 to 2008-04-25) | 8 | -3.1% | -6.4% to +4.3% | 0 | 8 | -22.3% | 8 |
| latest print Q1 2008 (2008-04-30 to 2008-07-25) | 13 | -17.5% | -26.7% to -2.3% | 0 | 4 | -27.0% | 4 |
| latest print Q2 2008 (2008-08-01 to 2008-09-26) | 9 | +2.8% | -4.6% to +30.4% | 0 | 9 | -5.2% | 9 |
| latest print Q3 2008 (2008-10-31 to 2008-12-23) | 9 | +116.0% | +57.2% to +131.5% | 9 | 9 | +81.7% | 9 |

3y (48 dates with one): 9 of 48 cleared, 46 beat SPY; range +0.6% to +106.7%

1y range -60.1 71.4 excess 2y -9.5 80.6

drawdown -70.5 -45.2

### 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-07-24) | 28 | +101.0% | +64.0% to +230.4% | 28 | 28 | +78.6% | 28 |
| class FAIR, legacy tier BUY (2009-04-17 to 2009-04-24) | 2 | +127.0% | +117.3% to +127.0% | 2 | 2 | +95.8% | 0 |
| class RICH, legacy tier AVOID (2009-07-31 to 2009-12-30) | 23 | +17.8% | +9.9% to +63.3% | 7 | 14 | +33.3% | 9 |
| FY08E DKK 5.40 (2009-01-02 to 2009-03-20) | 12 | +109.5% | +88.4% to +230.4% | 12 | 12 | +85.9% | 12 |
| FY09E DKK 2.67 (2009-03-25 to 2009-04-24) | 5 | +183.3% | +117.3% to +228.1% | 5 | 5 | +140.5% | 3 |
| FY09E DKK 6.60 (2009-04-30 to 2009-07-24) | 13 | +89.0% | +64.0% to +106.0% | 13 | 13 | +71.0% | 13 |
| FY09E DKK 1.98 (2009-07-31 to 2009-10-23) | 13 | +17.8% | +9.9% to +63.3% | 5 | 8 | +36.4% | 5 |
| FY09E DKK 1.41 (2009-10-30 to 2009-12-30) | 10 | +20.4% | +10.0% to +39.5% | 2 | 6 | +31.4% | 4 |
| latest print Q3 2008 (2009-01-02 to 2009-03-20) | 12 | +109.5% | +88.4% to +230.4% | 12 | 12 | +85.9% | 12 |
| latest print Q4 2008 (2009-03-25 to 2009-04-24) | 5 | +183.3% | +117.3% to +228.1% | 5 | 5 | +140.5% | 3 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +89.0% | +64.0% to +106.0% | 13 | 13 | +71.0% | 13 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +17.8% | +9.9% to +63.3% | 5 | 8 | +36.4% | 5 |
| latest print Q3 2009 (2009-10-30 to 2009-12-30) | 10 | +20.4% | +10.0% to +39.5% | 2 | 6 | +31.4% | 4 |

3y (53 dates with one): 46 of 53 cleared, 52 beat SPY; range +42.8% to +235.4%

1y range 11.1 153.9 excess 2y -5.5 161.5

drawdown -45.2 -22.8

Landing at two years:  {'BEAR': 44, 'BASE': 29, 'XBULL': 17, 'BULL': 11}
