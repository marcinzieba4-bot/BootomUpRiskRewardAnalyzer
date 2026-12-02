# ADBE retrospective, 2008-2009: findings (HINDSIGHT)

Everything below is computed from `outcome.json` (market data after each date). These are hypotheses for the live model, never
inputs: no rule, parameter or encoding of the ADBE series (or any other ticker's) changes because of them (retro/README.md, "The one
rule", point 3). The outcomes were computed after every model was built, validated, committed and firewall-tested.

## The numbers

105 weekly dates, 2008-01-04 to 2009-12-31. Medians per group; returns are total returns (no dividends were paid), "vs SPY" the excess
over SPY's total return, "to avg m12-m24" the return to the average price of months 12-24, "call hit 2y" the share whose 2-year outcome
met the class's expectation (CHEAP: clear the 15%/yr hurdle or beat the benchmark; RICH: fall short of it).

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 102 | -14.4 | -2.8 | -3.7 | -19.1 | -1.0 | -33.5 | -5.8 | -40.1 | 40/102 |
| RICH | 3 | -17.0 | -31.7 | -23.8 | -40.1 | +1.0 | -32.7 | -18.4 | -39.8 | 3/3 |
| 2008 H1 | 26 | -36.6 | -2.4 | -5.3 | +7.4 | -7.6 | -9.4 | -14.5 | -65.2 | 17/26 |
| 2008 H2 | 27 | -4.0 | +1.0 | -17.3 | -21.2 | -21.0 | -35.8 | -2.3 | -52.6 | 6/27 |
| 2009 H1 | 25 | +47.9 | +5.6 | +39.7 | -17.6 | +37.0 | -30.8 | +28.0 | -32.4 | 17/25 |
| 2009 H2 | 27 | -15.9 | -29.3 | -22.9 | -40.6 | -0.8 | -42.9 | -7.9 | -40.1 | 3/27 |
| all | 105 | -15.0 | -3.4 | -4.8 | -20.2 | -0.5 | -33.5 | -6.3 | -40.1 | 43/105 |

2-year scenario landing by class: CHEAP BASE 50, CHEAP BEAR 52, RICH BASE 3

## What the series suggests (hypotheses)

- **CHEAP did not pay in this window.** The 102 CHEAP and BUY dates returned a median -3.7% over two years (-19.1 points against SPY)
  and hit their 2-year expectation on 40 of 102. The class rested on Adobe's own 1998-2007 multiples (median 31-34x current-year GAAP
  EPS) against 10-33x prices; the stock stayed near its 2008-2009 range for years after (3-year median -1.0%, -33.5 points against SPY).
  A window that holds a stock's own boom years may set the "normal" multiple too high for a maturing franchise: test the five-year
  window and the sector multiple on other tickers' matured franchises, never on ADBE's archive.
- **Timing within the cycle decided the outcome, not the class.** CHEAP dates of the first half of 2009 (the trough, BASE on -18% to
  -25% revenue targets) returned a median +39.7% over two years; those of the second half of 2008 -17.3%, those of the second half of
  2009 -22.9%. The class was the same; the entry price relative to the cycle was not.
- **The three RICH dates (FY2010 on FY09's $0.73) were right on the class** (3 of 3 below the hurdle, -40.1 points against SPY over two
  years), but they rest on a single depressed year with a large fourth-quarter tax provision; a hypothesis only: a year whose
  quarter carries a tax provision above its pre-tax income may deserve the one-off test even when the release lists it only as a
  reconciling line. Changing that would be a new method version, tested elsewhere first.
- **BEAR was the right scenario half the time** (52 of 102 CHEAP dates landed on BEAR at two years): the -30.3%/yr worst year of
  1998-2007 was close to what 2009 delivered (FY09 $0.73 against FY08 $1.59, -54%).

## Not concluded

Two years of one stock mostly test "buy lower" (retro/README.md, "Scoring a single stock"); none of the above is a rule.

# ADBE retrospective, 2010-2013: findings (HINDSIGHT)

Computed from `outcome.json` after all 209 models of 2010-01-08 to 2013-12-31 were built, validated, committed and firewall-tested
(retro/README.md, "ADBE 2010-2013"). Hypotheses for the live model, never inputs: no rule, parameter or encoding changes because of them.

## The numbers

Medians by class and half-year (`retro/generators/adbe/findings_tables.py --from 2010-01-01 --to 2013-12-31`):

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 127 | +20.1 | +4.9 | +85.9 | +44.4 | +131.6 | +72.7 | +52.8 | -17.2 | 92/127 |
| FAIR | 22 | +57.5 | +34.3 | +88.1 | +48.2 | +124.2 | +87.9 | +74.6 | -17.2 | 0/22 |
| RICH | 60 | +25.1 | +10.1 | +59.5 | +38.0 | +83.7 | +54.7 | +39.7 | -17.2 | 24/60 |
| 2010 H1 | 25 | -0.1 | -19.4 | -3.6 | -27.5 | +23.7 | -23.9 | -12.2 | -37.4 | 24/25 |
| 2010 H2 | 27 | -5.8 | -10.7 | +15.9 | -10.1 | +84.9 | +33.4 | +8.3 | -36.7 | 4/27 |
| 2011 H1 | 25 | -3.9 | -8.9 | +25.4 | -0.9 | +90.3 | +39.9 | +2.4 | -36.7 | 12/25 |
| 2011 H2 | 27 | +27.7 | +5.8 | +95.9 | +47.6 | +160.8 | +89.7 | +62.8 | -15.1 | 27/27 |
| 2012 H1 | 26 | +31.9 | +13.2 | +100.7 | +56.7 | +133.5 | +73.7 | +61.0 | -14.1 | 26/26 |
| 2012 H2 | 27 | +57.9 | +28.0 | +110.7 | +64.8 | +156.2 | +100.9 | +88.9 | -16.1 | 23/27 |
| 2013 H1 | 25 | +54.4 | +33.7 | +83.4 | +46.1 | +117.4 | +79.8 | +67.1 | -17.2 | 0/25 |
| 2013 H2 | 27 | +30.6 | +13.3 | +64.0 | +42.5 | +102.4 | +69.3 | +46.1 | -17.2 | 0/27 |
| all | 209 | +25.5 | +7.8 | +70.0 | +41.9 | +112.3 | +70.3 | +52.1 | -17.2 | 116/209 |

2-year scenario landing by class: CHEAP BASE 94, CHEAP BULL 33, FAIR BASE 2, FAIR BULL 20, RICH BASE 19, RICH BULL 37, RICH XBULL 4

By class and year (2-year total return median, against SPY, call hits): 2010 RICH 24 dates -3.8% (-27.6 points), 24 of 24 hits; 2010
CHEAP 26 +16.7% (-9.4), 4 of 26; 2011 CHEAP 52 +47.5% (+21.5), 39 of 52; 2012 CHEAP 49 +104.1% (+62.1), 49 of 49; 2012 FAIR 4 +99.9%;
2013 FAIR 16 +87.2% (+49.7), 0 of 16; 2013 RICH 36 +66.2% (+42.2), 0 of 36 (32 landed on BULL, 4 on XBULL).

## What the series suggests (hypotheses)

- **The rollover rule was right in 2010 and wrong in 2013.** In 2010 FY09's depressed $0.73 stood with no FY2010 EPS target and called
  RICH on 24 dates, all correct (the stock went nowhere). In 2013 the unfiled-target weeks left FY12's $1.66 and the quarters' falling
  revenue (Creative Cloud moving perpetual revenue to ratable subscriptions) as the inputs, and every RICH and FAIR date of 2013 missed:
  the stock rose 66-87% over two years. GAAP EPS and reported revenue both fell during a business-model transition that the market priced
  on subscriptions and deferred revenue. Hypothesis: a model shift to ratable revenue depresses every input the method reads at once;
  whether a deferred-revenue or recurring-revenue override belongs in a later method version must be tested on other tickers' transitions,
  never fitted on ADBE.
- **The deferred revenue signal saw it but carried little weight.** Deferred revenue grew 16-34% through 2013 while revenue fell; the
  signal sat at BASE under the 1997-2006 thresholds (a 141% XBULL from the Macromedia year). Every signal at XBULL moves 36 classes, all in
  2012-12 to 2013-09, toward the right side.
- **CHEAP paid from 2011.** The 101 CHEAP dates of 2011-2012 returned a median +47.5% and +104.1% over two years, 88 of 101 hits; the CHEAP
  dates of 2010 (on FY10's growth ranges) only +16.7%, under SPY.
- **The unfiled targets cost nothing measurable here,** but they were not read, so the comparison is open (0% BASE in those weeks moves 2
  classes).

## Not concluded

Four years of one stock, through one business-model transition; none of the above is a rule.

# ADBE retrospective, 2014-2017: findings (HINDSIGHT)

Computed from `outcome.json` after all 208 models of 2014-01-10 to 2017-12-29 were built, validated, committed and firewall-tested
(retro/README.md, "ADBE 2014-2017"). Hypotheses for the live model, never inputs: no rule, parameter or encoding changes because of them.

## The numbers

Medians by class and half-year (`retro/generators/adbe/findings_tables.py --from 2014-01-01 --to 2017-12-31`):

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 28 | +72.1 | +55.8 | +110.6 | +85.6 | +194.4 | +156.6 | +93.0 | -25.5 | 28/28 |
| FAIR | 12 | +72.5 | +55.0 | +96.5 | +73.7 | +199.8 | +161.6 | +77.8 | -25.5 | 0/12 |
| RICH | 168 | +25.4 | +20.6 | +76.2 | +54.8 | +170.1 | +130.1 | +46.5 | -22.7 | 0/168 |
| 2014 H1 | 25 | +17.9 | +5.7 | +47.6 | +35.7 | +98.0 | +64.6 | +32.3 | -22.7 | 0/25 |
| 2014 H2 | 27 | +22.6 | +21.3 | +41.8 | +28.9 | +127.0 | +88.1 | +30.7 | -22.7 | 0/27 |
| 2015 H1 | 25 | +21.6 | +23.1 | +71.9 | +53.5 | +188.0 | +153.9 | +38.1 | -22.7 | 0/25 |
| 2015 H2 | 27 | +19.8 | +14.5 | +86.5 | +57.4 | +197.3 | +155.1 | +50.0 | -22.7 | 0/27 |
| 2016 H1 | 25 | +40.8 | +21.5 | +142.3 | +103.3 | +186.1 | +140.8 | +82.8 | -10.2 | 0/25 |
| 2016 H2 | 27 | +52.5 | +36.7 | +144.9 | +109.8 | +185.7 | +143.5 | +105.2 | -10.2 | 3/27 |
| 2017 H1 | 26 | +73.0 | +56.2 | +108.6 | +83.0 | +181.1 | +148.0 | +91.6 | -25.5 | 24/26 |
| 2017 H2 | 26 | +67.0 | +50.0 | +83.5 | +61.8 | +196.9 | +156.9 | +71.3 | -25.5 | 1/26 |
| all | 208 | +29.5 | +23.2 | +85.8 | +61.0 | +175.3 | +135.2 | +53.3 | -22.7 | 28/208 |

2-year scenario landing by class: CHEAP BULL 28, FAIR BULL 12, RICH BULL 26, RICH XBULL 142

By class and year (2-year total return median, against SPY, call hits, 2-year landing): 2014 RICH 52 dates +43.7% (+30.9 points), 0 of
52, all XBULL; 2015 RICH 52 +76.9% (+55.0), 0 of 52 (XBULL 48, BULL 4); 2016 RICH 49 +143.4% (+105.5), 0 of 49; 2016 CHEAP 3 +116.7%
(+101.5), 3 of 3; 2017 CHEAP 25 +110.4% (+83.3), 25 of 25; 2017 FAIR 12 +96.5% (+73.7), 0 of 12; 2017 RICH 15 +76.4% (+53.9), 0 of 15.

## What the series suggests (hypotheses)

- **GAAP EPS through the subscription transition called RICH on 168 dates, and every one missed.** The models priced Adobe at 132-273x
  FY2014's $0.27 point and FY14's $0.53, then 62-88x FY15's $1.24, against a ten-year median of 26-35x; over the next two years the stock
  returned a median +76.2% (+54.8 points against SPY), and 142 of the 168 landed above XBULL. It is the 2013 pattern again, longer: the
  ratable model depressed GAAP EPS for three years while deferred revenue grew 23-39% a year. A recurring-revenue or deferred-revenue
  reading during a disclosed business-model change is a hypothesis for a later method version, to be tested on other tickers'
  transitions, never fitted on ADBE.
- **The one filed target was the turning point of the class.** From the Q4 FY16 release's exhibit 99.2 (FY2017 GAAP EPS ~$2.85) the
  multiple fell to 36x on the print, against a median the transition years had lifted to 35-40x, and the CHEAP dates that followed hit 28 of 28
  (+110.6% over two years). Without the exhibit, 30 of those classes would have been RICH (`sens_adbe_1417.py`). Whether Adobe's unfiled
  website targets of 2014-2016 would have turned the class earlier is unknown: they were not read.
- **The window's own transition years made the median rise.** A five-year P/E window moves 74 classes, all from 2015-12-31, 62 of them away
  from RICH; in hindsight that is the better side, but the five-year window has moved other tickers the other way. Not a rule.
- **BEAR was never close.** FY2013's -66.3%/yr fall set BEAR on every date; no date landed on BEAR or BASE at two years (BULL 66, XBULL
  142). The worst-year rule reads a transition year as a downside scenario; a hypothesis only.
- **The revised Q4 FY14 print and FY2014's standing point changed no class**: 2014-2015 were RICH on any of the EPS figures in reach.

## Not concluded

Four more years of one stock through one business-model transition (seven with 2013); none of the above is a rule.

# ADBE retrospective, 2018-2021: findings (HINDSIGHT)

Everything below reads the outcome.json files of the 209 dates built in `claude/adbe-retro-2018-2021` (labels, never inputs). The
models were built, validated (retro_tool run, controls, leak, forward-reference and self-text scans) and firewalled before any outcome
was computed, in a session that did not open the 2008-2017 outcomes, SERIES.md or the findings above. Nothing here may feed a rule,
a parameter or a later range; a change of rule would be a new method version and a full re-run.

## The numbers

Median outcomes by class and half-year (`python3 retro/generators/adbe/findings_tables.py --from 2018-01-01 --to 2021-12-31`; excess
is against SPY; the 3-year column of the 2020-2021 dates reaches into 2023-2024):

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 41 | +45.1 | +15.7 | +65.3 | +21.5 | +8.8 | -25.7 | +71.0 | -25.6 | 32/41 |
| FAIR | 74 | +27.8 | +22.6 | +75.3 | +29.9 | +27.1 | -9.7 | +51.5 | -25.6 | 5/74 |
| RICH | 94 | +16.6 | +2.6 | -6.5 | -9.7 | +21.2 | -15.2 | +21.4 | -47.6 | 52/94 |
| 2018 H1 | 26 | +21.8 | +13.2 | +58.2 | +45.4 | +123.9 | +67.7 | +36.4 | -25.6 | 0/26 |
| 2018 H2 | 27 | +17.0 | +7.4 | +88.6 | +62.2 | +152.7 | +83.2 | +41.0 | -25.6 | 4/27 |
| 2019 H1 | 25 | +40.2 | +23.1 | +83.8 | +37.8 | +64.0 | +5.5 | +67.8 | -25.6 | 6/25 |
| 2019 H2 | 27 | +57.8 | +41.1 | +117.5 | +62.9 | +13.7 | -17.6 | +79.9 | -25.6 | 11/27 |
| 2020 H1 | 25 | +33.2 | +0.0 | +24.1 | -31.0 | +4.8 | -37.5 | +60.7 | -40.2 | 16/25 |
| 2020 H2 | 27 | +35.5 | +2.7 | -28.5 | -42.6 | +17.8 | -21.7 | -1.3 | -60.0 | 23/27 |
| 2021 H1 | 25 | -7.6 | -18.5 | -24.5 | -28.6 | +3.9 | -26.3 | -24.5 | -60.0 | 2/25 |
| 2021 H2 | 27 | -44.6 | -33.5 | -15.0 | -14.1 | -16.3 | -49.3 | -36.8 | -60.0 | 27/27 |
| all | 209 | +25.0 | +6.6 | +47.6 | +21.5 | +21.4 | -13.8 | +35.9 | -25.6 | 89/209 |

2-year scenario landing by class: CHEAP BASE 22, CHEAP BULL 19, FAIR BASE 33, FAIR BULL 41, RICH BASE 51, RICH BULL 43

By tier (median excess over SPY, 1 and 2 years): BUY 5 dates +15.1% and +67.2%; ACCUMULATE 47 +28.2% and +36.7%; WATCHLIST 69 -8.0%
and -17.7%; AVOID 88 +2.6% and -10.1%.

The three RICH runs differ: the 42 RICH dates of 2018 (FY17's $3.38 standing, no target filed) beat SPY by a median +9.3% in a year and
+55.8% in two; the 26 RICH dates of the FY2020 withdrawal (FY19's $6.00 standing) by +2.2% in a year, then trailed it by -43.0% in two;
the 26 RICH dates from 2021-06-18 (FY2021's ~$9.13) trailed it by -33.9% in a year and -18.3% in two.

## What the series suggests (hypotheses)

- **A stale EPS is a weak RICH call for a fast grower.** In 2018 the rollover rule priced Adobe on FY17's $3.38 while FY2018 came in at
  $5.20; the class said RICH and the stock beat SPY by a wide margin. The RICH calls that preceded underperformance came in 2020 and
  2021, when the EPS in use was the last full year's (after the withdrawal) or a filed target. Hypothesis only: the 2-year windows of
  the later dates contain the 2022 drawdown of software multiples, which no model could see.
- **The classes ranked the two-year outcomes in the right order on the medians** (FAIR +29.9%, CHEAP +21.5%, RICH -9.7% excess), but
  CHEAP did not beat FAIR, and the 3-year medians are negative for every class.
- **The filed targets set the classes.** The sensitivity (no outcome read) showed the fiscal-year EPS points and the next-quarter
  revenue points move 73 and 62 classes; the outcomes do not show whether reading them helped, since the same years carry the
  macro swings of 2020 and 2022.

## Not concluded

Whether GAAP or non-GAAP EPS would have served better (93 classes move between them), whether a five-year P/E window would (127 move),
and whether the withdrawal reading mattered (1 class) are not answered by 209 overlapping weekly dates of one stock; nor is any rule
changed by them.

# ADBE retrospective, 2022-2026: findings (HINDSIGHT)

Everything below reads the outcome.json files of the 256 dates built in `claude/adbe-retro-2022-2026` (labels, never inputs). The
models were built, validated (retro_tool run, controls, leak, forward-reference and self-text scans) and firewalled before any outcome
was computed, in a session that did not open the 2008-2021 outcomes, SERIES.md or the findings above. Nothing here may feed a rule,
a parameter or a later range; a change of rule would be a new method version and a full re-run. The outcomes are truncated: the 1-year
horizon ends with the dates of late 2025, the 2-year with those of late 2024, the 3-year with those of late 2023 (prices to 2026-12-01).

## The numbers

Median outcomes by class and half-year (`python3 retro/generators/adbe/findings_tables.py --from 2022-01-01 --to 2026-11-27`; excess
is against SPY):

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 249 | -20.4 | -32.8 | -20.9 | -63.3 | -16.5 | -80.7 | -28.9 | -46.4 | 31/145 |
| FAIR | 7 | -26.1 | -21.7 | +10.6 | +5.3 | -18.9 | -54.4 | -8.9 | -48.7 | 4/7 |
| 2022 H1 | 25 | -15.9 | -12.8 | +18.9 | -5.0 | -4.8 | -45.8 | +19.6 | -41.3 | 11/25 |
| 2022 H2 | 27 | +75.1 | +51.3 | +48.9 | +1.4 | -1.8 | -71.6 | +56.4 | -30.8 | 23/27 |
| 2023 H1 | 26 | +35.4 | +3.9 | +10.4 | -34.5 | -30.1 | -106.3 | +32.9 | -42.8 | 1/26 |
| 2023 H2 | 26 | -1.9 | -36.5 | -35.9 | -87.8 | -54.2 | -129.3 | -22.2 | -47.4 | 0/26 |
| 2024 H1 | 26 | -23.4 | -33.3 | -50.1 | -91.9 | n/a | n/a | -33.1 | -60.0 | 0/26 |
| 2024 H2 | 26 | -33.9 | -49.5 | -52.3 | -89.8 | n/a | n/a | -46.2 | -65.0 | 0/22 |
| 2025 H1 | 26 | -36.8 | -59.8 | n/a | n/a | n/a | n/a | -39.5 | -54.0 | 0/0 |
| 2025 H2 | 26 | -27.3 | -45.0 | n/a | n/a | n/a | n/a | -30.9 | -46.3 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -29.4 | 0/0 |
| 2026 H2 | 22 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -19.5 | 0/0 |
| all | 256 | -20.4 | -32.8 | -19.9 | -61.0 | -16.9 | -79.8 | -28.8 | -46.4 | 35/152 |

2-year scenario landing by class: CHEAP BASE 45, CHEAP BEAR 100, CHEAP None 104, FAIR BASE 4, FAIR BEAR 3

By tier (median excess over SPY, 1 and 2 years): BUY 242 dates -37.5% and -76.4%; ACCUMULATE 14 -17.4% and +4.7%. The price as traded
went from $510.70 (2022-01-07) to $288.77 (2022-10-07), back to $612.47 (2023-12-01), then down to $204.02 (2026-06-12) and $234.79 on
the last date.

## What the series suggests (hypotheses)

- **CHEAP against its own history failed when the history's multiple was the subscription transition's.** The class rests on the
  ten-year window's median P/E (47x in 2022, 41x in 2026), which still holds FY2014-FY2016's low earnings; the price fell from about 50x
  to about 11-13x the guided EPS while the window kept calling it cheap. The CHEAP dates of 2022 H2 (after the Figma drawdown) beat SPY
  by a median +51.3% in a year; the half-years from 2023 H2 (almost all CHEAP) trailed it by a median -36.5% to -59.8% in a year and up to
  -91.9% in two, and no 2-year call check from 2023 H2 on was a hit (0 of 100). The
  sensitivity (no outcome read) showed a five-year window moves 49 classes, mostly to FAIR, all before 2024-09; it would not have
  changed a class in 2025-2026, when the multiple fell under every window's range.
- **The earnings did not fall; the multiple did.** GAAP EPS rose every year (FY22 $10.10 to FY25 $16.70) and the targets were met or
  raised, so the BASE growth inputs were close to the prints; the loss came from the P/E, which the method holds to its own window's
  percentiles. A theme the market priced (GENAI on the watch list from 2024-01-17, its 150 dates trailing SPY by a median -48.3% in a
  year) is the obvious candidate, but the method's own rule (re-file only on dated evidence of market pricing) was not met by anything
  in Adobe's filings, and the factor pair nets to zero by design.
- **The few FAIR dates did better than CHEAP** (2-year excess +5.3% against -63.3%), but there are 7 of them, all in early 2022 and late
  2023, and the comparison mostly separates years, not classes.

## Not concluded

Whether a theme reading with a market-pricing step (GENAI as DISRUPTION_EXPOSED from some dated market evidence) would have served,
whether a shorter P/E window would (it moves only the 2022-2024 dates), and whether GAAP or non-GAAP targets matter (3 classes) are not
answered by 256 overlapping weekly dates of one stock with truncated horizons; nor is any rule changed by them.
