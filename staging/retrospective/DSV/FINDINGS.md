# DSV 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 101 models were built, validated, firewalled, committed and pushed (retro/README.md, "DSV"). These are hypotheses for the live model,
to be tested on other tickers and periods; none may feed `retro/facts/DSV.json`, `retro/build_dsv.py`, the engine or any rule of any ticker (CLAUDE.md, "Tickers are separate"). Tables:
`python3 retro/generators/dsv/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`, in kroner, dividends in; "call held" is `call_check_2y`). The benchmark is SPY in dollars, so
the excess returns mix the krone-dollar rate into the comparison (the owner's open question, as for NOV and BMW). Weekly dates overlap heavily: 101 dates are far fewer independent
observations, in one crash and one recovery. Four dates of October 2008 are missing.

**Second version.** The first findings (commit a4d84f6fe) described models whose current-year EPS ignored DSV's net profit outlooks, an oversight of an older rule. The models were corrected after those outcomes had been computed, so
this series is no longer a clean blind test: whoever compares it with others should know that. The correction followed the rule's wording. The share's returns are the same; only the calls changed.

## What happened, in one paragraph

The share closed at DKK 101.50 on 2008-01-04, 125.25 at its high (2008-05-15), 37.00 at its low (2009-03-09) and 94.00 on 2009-12-30. Over two years, dividends in, the 48 dates of 2008 returned -26.7% to
+131.5% and the 53 of 2009 +9.9% to +230.4%. 46 of 101 dates cleared the 15%/yr hurdle: every date from 2008-10-31 to 2009-08-21, none of the 39 before, then 3 of the last 19. The models said BUY on all 101 and CHEAP on 99. The call check held on 81 (42 of them in 2009).

## Observations (hypotheses)

1. **One message for every price.** CHEAP and BUY at DKK 125 and at 38. The 39 dates before the end of October 2008 lost up to 27% over two years, and none earned the hurdle, though 30 of them beat a falling SPY. The label carried no timing.
2. **The company's own forecast hid the peak.** From March to September 2008 the current-year EPS was DKK 7.76, from a budget holding a one-off gain of about DKK 440M (some 2.2 a share) that no rule takes out of an outlook. On the last full year's 5.4 the seven dates at the peak
   (30 April to 20 June, -14% to -27%) read RICH. That is an observation, not a reason to prefer the first build: hypothesis for the live model, strip an announced one-off from a net profit guide before using its multiple.
3. **The honest number gave the poorer call at the low.** The five dates of 2009-03-25 to 2009-04-24 used DSV's own depressed 2009 outlook (DKK 2.67); two of them turned FAIR just before +117% and +127%. An EPS at the bottom of a cycle makes a cheap share look fully priced.
4. **The second half of 2009 hangs on one reading.** 23 CHEAP dates stand on last year's DKK 6.6, because the reports of July and October gave net profit before minority interests. With it they would all read RICH; 7 of the 23 cleared the hurdle and 9 lagged SPY. Neither label would have been plainly right.
5. **The floor said more than the class.** Hypothesis: with one class throughout, the distance to the panic floor is what is left to rank entries. Not tested here.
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
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-30) | 51 | +77.5% | +9.9% to +230.4% | 35 | 42 | +62.4% | 42 |
| class FAIR, legacy tier BUY (2009-04-17 to 2009-04-24) | 2 | +127.0% | +117.3% to +127.0% | 2 | 2 | +95.8% | 0 |
| FY08E DKK 5.40 (2009-01-02 to 2009-03-20) | 12 | +109.5% | +88.4% to +230.4% | 12 | 12 | +85.9% | 12 |
| FY09E DKK 2.67 (2009-03-25 to 2009-04-24) | 5 | +183.3% | +117.3% to +228.1% | 5 | 5 | +140.5% | 3 |
| FY09E DKK 6.60 (2009-04-30 to 2009-12-30) | 36 | +35.6% | +9.9% to +106.0% | 20 | 27 | +51.4% | 27 |
| latest print Q3 2008 (2009-01-02 to 2009-03-20) | 12 | +109.5% | +88.4% to +230.4% | 12 | 12 | +85.9% | 12 |
| latest print Q4 2008 (2009-03-25 to 2009-04-24) | 5 | +183.3% | +117.3% to +228.1% | 5 | 5 | +140.5% | 3 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +89.0% | +64.0% to +106.0% | 13 | 13 | +71.0% | 13 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +17.8% | +9.9% to +63.3% | 5 | 8 | +36.4% | 8 |
| latest print Q3 2009 (2009-10-30 to 2009-12-30) | 10 | +20.4% | +10.0% to +39.5% | 2 | 6 | +31.4% | 6 |

3y (53 dates with one): 46 of 53 cleared, 52 beat SPY; range +42.8% to +235.4%

1y range 11.1 153.9 excess 2y -5.5 161.5

drawdown -45.2 -22.8

Landing at two years:  {'BEAR': 46, 'BASE': 50, 'XBULL': 5}
