# AXP retrospective findings (hindsight)

Patterns seen in `outcome.json` for the AXP weekly dates: 105 from 2008-01-04 to 2009-12-31, all American Express Company (NYSE: AXP).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker (CLAUDE.md,
"Tickers are separate"). The batch was scored only after its point-in-time build, validation outputs, README section and firewall
result were committed and pushed (7d9e0fbf3, 61d8ae2a0, df874c17f, 6eeb13885), on 2026-11-30. The one-line 2026 profile that
`retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 2, "Closed-loop premium card network with fee
flywheel; credit cycle is the swing") was first seen there, after every model had been built, validated and committed. Every date has
its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends ($0.15, then $0.18 a quarter). The 15%/yr hurdle is +32.2%
over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Tables:
`python3 retro/generators/axp/findings_tables.py`.

Every date is CHEAP, so the series tests one call against time, not the classes against each other.

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| 2008-01-04 to 2008-01-25 (FY06's $3.01, then the FY2007 range) | 4 | -8.1% | -14.2% to +0.5% | 0 | 4 | -37.6% | 4 |
| 2008-01-30 to 2008-07-18 (FY08E $3.56, the 4-6% guide) | 25 | -6.1% | -17.4% to +16.0% | 0 | 23 | -24.9% | 23 |
| 2008-07-23 to 2009-01-23 (the guide withdrawn, FY07's $3.39) | 27 | +70.3% | +6.0% to +196.5% | 17 | 27 | +63.7% | 27 |
| 2009-01-28 to 2009-12-31 (FY08's $2.42, then $2.48) | 49 | +81.9% | +13.7% to +340.2% | 40 | 49 | +59.4% | 49 |
| tier BUY | 90 | +47.5% | -17.4% to +340.2% | 52 | 88 | +40.5% | 88 |
| tier ACCUMULATE | 8 | +38.7% | -14.2% to +53.7% | 5 | 8 | +32.2% | 8 |
| tier WATCHLIST | 7 | +19.3% | +13.7% to +28.4% | 0 | 7 | +16.1% | 7 |
| all (class CHEAP) | 105 | +42.1% | -17.4% to +340.2% | 57 | 103 | +32.8% | 103 |

3y (105 dates): median +73.9%, beat SPY 102; 2-yr scenario landing: BEAR 56, BASE 49, BULL 0, XBULL 0

Hypotheses (hindsight; to be tested on other tickers and periods, never folded back):
- **The CHEAP call held on 103 of 105 dates against SPY, but the hurdle only from July 2008.** The 29 dates to 2008-07-18 (FY06's $3.01,
  the FY2007 range and the 4-6% FY2008 guide, at 12x-16x) returned -17% to +16% over two years and none cleared the hurdle; the two
  misses (2008-01-30, 2008-03-20) lagged SPY by under 1pp. A multiple of the last full year's or the guided EPS at the bottom of its own
  range did not anticipate a year in which EPS fell by a quarter and the price by 80% (maximum drawdown -78.9% median for 2008-01 to 09).
- **Once the 2008 guide was withdrawn the same reading paid**: 2008-07-23 on, a median of +70% to +82% over two years and 57 of 76 dates
  above the hurdle, the best from the March 2009 low (+340% from 2009-03-06). The scenario landed at BEAR on 56 dates (all of 2008's
  early dates included) and BASE on 49: the price paths ran through the BEAR case before recovering.
- **The legacy tier ranks the returns**: BUY +47.5% median, ACCUMULATE +38.7%, WATCHLIST +19.3% (the late-2009 dates, where BASE turned
  negative on the 2009 revenue declines and the window's 10th percentile fell); a tier that falls with BASE while the class stays CHEAP
  matched the smaller gains that followed.
- **The signals at their BEAR values** (22 classes to RICH, all from 2009-08-07) would have cost the late-2009 dates, which beat SPY
  (+31pp median for April-December 2009): a hypothesis that credit-cost and revenue signals at the trough read late for a card issuer.

## 2010-2013 (hindsight)

Patterns seen in `outcome.json` for the 209 AXP weekly dates of 2010-01-08 to 2013-12-31. They are **labels and hypotheses**: never
feed them back into the method or the fact sheet, and never into another ticker. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (a8f1daac4, f2a197f65, 72703df8a), on
2026-11-30, in a session that had not opened the 2008-2009 outcomes or findings before then. Every date has its 6-month, 1-, 2- and
3-year horizons. Total returns include the dividends ($0.18, $0.20, then $0.23 a quarter); the 15%/yr hurdle is +32.2% over two years.
"Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, FAIR land within +/-15pp of SPY, RICH lag it. Tables:
`python3 retro/generators/axp/findings_tables_1013.py`.

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| 2010 (FY09's $1.54 from 2010-01-22) | 52 | +38.2% | +18.5% to +58.8% | 44 | 52 | +25.1% | 1 of 52 |
| 2011 (FY10's $3.35 from 2011-01-26) | 52 | +52.8% | +33.3% to +93.4% | 52 | 52 | +30.2% | 49 of 52 |
| 2012 (FY11's $4.09 from 2012-01-20) | 52 | +62.6% | +47.5% to +88.9% | 52 | 52 | +48.3% | 52 of 52 |
| 2013 (FY12's $4.40 from 2013-01-18) | 53 | +9.4% | -20.4% to +58.8% | 7 | 6 | +14.4% | 21 of 53 |
| class CHEAP | 114 | +58.3% | +18.5% to +93.4% | 108 | 108 | +44.4% | 109 of 114 |
| class FAIR | 30 | +9.4% | +0.8% to +49.2% | 1 | 1 | +14.5% | 2 of 30 |
| class RICH | 65 | +35.5% | -20.4% to +58.8% | 46 | 53 | +23.4% | 12 of 65 |
| tier BUY | 102 | +60.0% | +29.6% to +93.4% | 101 | 101 | +45.2% | 101 of 102 |
| tier ACCUMULATE | 18 | +27.5% | +13.4% to +58.8% | 7 | 6 | +34.8% | 9 of 18 |
| tier WATCHLIST | 24 | +7.6% | +0.8% to +20.8% | 0 | 2 | +12.2% | 1 of 24 |
| tier AVOID | 65 | +35.6% | -20.4% to +58.8% | 47 | 53 | +23.6% | 12 of 65 |
| all | 209 | +45.6% | -20.4% to +93.4% | 155 | 162 | +29.9% | 123 of 209 |

3y (209 dates): median +59.7%, beat SPY 110; 2-yr scenario landing: BEAR 0, BASE 153, BULL 56, XBULL 0

By class and year: RICH 2010 (50 dates) median +38.2% over two years, +12.0pp over SPY, held on none; RICH 2013 (12 dates, from
2013-10-18) median -12.7%, -32.1pp, held on all 12; FAIR 2013 (29) median +9.4%, -20.4pp, held on 2; CHEAP 2013 (12, January to
April) median +35.9%, -4.5pp, held on 7.

Hypotheses (hindsight; to be tested on other tickers and periods, never folded back):
- **The CHEAP call held on 109 of 114 dates**, all but one of them 2011-2012 (FY10's $3.35 and FY11's $4.09 at 12x-16x against an
  18x-21x ten-year median): median +58.3% over two years, 108 cleared the hurdle and 108 beat SPY.
- **RICH in 2010 was wrong on all 50 dates.** With no guide in any filing, the current year rested on FY2009's trough EPS ($1.54, after
  the credit losses and the preferred accretion), so a recovering earner looked 25x-31x; the stock beat SPY on every 2010 date (FY2010
  printed $3.35). The rollover rule's last full year is a poor anchor in the first year out of a trough when the company gives no guide;
  the 2008-2009 batch's CHEAP calls on the same series rested on the year before the trough. A hypothesis about the rollover rule, not
  a rule.
- **2013 was the year the multiple caught up.** From March the price reached the ten-year median on FY12's $4.40: FAIR (29 dates)
  lagged SPY by a median 20pp, which the FAIR call (within +/-15pp) missed on 27; the RICH calls from the day after the Q3 2013 print
  (20x against 17x) held on all 12, the stock -13% over two years while SPY rose.
- **The BULL scenario was reached on 56 dates and BEAR never** (BASE 153): the 2-year landings sat in BASE-BULL for a franchise whose
  multiple re-rated from 12x to 20x over the four years.
- **What carries the classes:** the ten-year window (a five-year one moves 114 classes), the signals (64 at BEAR), FY2012's adjusted
  EPS (33, all 2013). FY2012 at GAAP $3.89 would have made 23 of the FAIR dates RICH (which held on 2013's weak returns) and 10 CHEAP
  dates FAIR; the adjusted figure was decided before scoring, and the comparison is hindsight.

## 2014-2017 (hindsight)

Labels, never inputs: computed after the 209 models, their validation, the README section and the firewall were committed and pushed,
from the `outcome.json` files (`python3 retro/generators/axp/findings_tables_1417.py`). Written in the session that built 2014-2017,
which did not open the 2008-2013 outcomes or findings above. Hypotheses only: nothing here may feed a model, a rule or a later batch.

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| 2014 (FY12's $4.40, then FY13's $4.91) | 52 | -25.6% | -38.4% to -16.6% | 0 | 0 | -24.2% | 49 of 52 |
| 2015 (FY14's $5.56, then the FY2015 range from 2015-10-22) | 53 | +8.7% | -17.9% to +50.6% | 10 | 10 | -7.2% | 36 of 53 |
| 2016 (the FY2016 ranges from 2016-01-22) | 52 | +62.0% | +25.5% to +90.6% | 50 | 52 | +47.7% | 32 of 52 |
| 2017 (the FY2017 ranges from 2017-01-20) | 52 | +40.8% | +25.5% to +58.8% | 40 | 52 | +29.0% | 0 of 52 |
| class CHEAP | 31 | +66.7% | +53.8% to +90.6% | 31 | 31 | +51.0% | 31 of 31 |
| class FAIR | 67 | +14.7% | -35.5% to +62.5% | 24 | 24 | -1.8% | 34 of 67 |
| class RICH | 111 | +26.6% | -38.4% to +60.1% | 45 | 59 | +17.1% | 52 of 111 |
| tier BUY | 9 | +81.6% | +58.9% to +90.6% | 9 | 9 | +58.4% | 9 of 9 |
| tier ACCUMULATE | 36 | +62.0% | +50.6% to +78.1% | 36 | 36 | +47.4% | 24 of 36 |
| tier WATCHLIST | 60 | +14.6% | -6.9% to +60.1% | 18 | 20 | -2.0% | 32 of 60 |
| tier AVOID | 104 | -17.0% | -38.4% to +58.8% | 37 | 49 | -12.9% | 52 of 104 |
| all | 209 | +30.1% | -38.4% to +90.6% | 100 | 114 | +17.1% | 117 of 209 |

3-year and scenario view, and class medians:

    3y (209 dates): median +28.1%, beat SPY 79; 2-yr scenario landing: BEAR 6, BASE 99, BULL 104, XBULL 0
    CHEAP 2y excess median +29.5pp 3y median +93.0%
    FAIR 2y excess median -10.6pp 3y median +39.1%
    RICH 2y excess median +4.2pp 3y median +13.8%

What the outcomes suggest (hypotheses):
- **The 31 CHEAP dates (2016, at 9.5x-11.9x the FY2016 EPS ranges) all cleared the 15%/yr hurdle and beat SPY**, median +66.7% over two
  years; the 9 BUY dates did best (+81.6%). The low multiple on the guided year was the signal that worked in this batch.
- **RICH did not mean poor returns here.** RICH 2014 lost (median -25.6% for the year's dates, the Costco loss and the stronger dollar
  ahead), but RICH 2017 (all 52 dates, 13x-17x against a 13.4x-13.8x median) returned +40.8% and beat SPY on every date: the ten-year
  window's median had fallen with 2004-2007's multiples leaving it, so a price near or just above it read RICH while earnings resumed growth.
  The call was held on 0 of 52 2017 dates.
- **FAIR 2015 was mixed** (+14.7% median for class FAIR; 24 of 67 cleared the hurdle), the price drifting lower into the 2016 trough.
- Which of these rest on the judgement calls: the CHEAP 2016 calls move with the signals at BEAR (21 CHEAP to RICH) and the guide reading
  (6 CHEAP to FAIR with no EPS guide); of the RICH 2017 calls only some early-2017 dates move, with the signals at XBULL (to 2017-04-13). The adjusted-EPS readings
  move at most 3 classes, so they do not explain the results.

## 2018-2021 (hindsight)

Labels, never inputs: computed after the 209 models, their validation, the README section and the firewall were committed and pushed,
from the `outcome.json` files (`python3 retro/generators/axp/findings_tables_1821.py`). Written in the session that built 2018-2021,
which did not open the 2008-2017 outcomes or findings above before the build was committed. Hypotheses only: nothing here may feed a
model, a rule or a later batch.

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| 2018 (the FY2017 range, then the FY2018 ranges) | 52 | +1.1% | -20.3% to +47.1% | 6 | 11 | +13.7% | 32 of 52 |
| 2019 (the FY2019 ranges) | 52 | +36.0% | +16.8% to +57.1% | 40 | 5 | +3.2% | 37 of 52 |
| 2020 (the FY2020 range, then FY19's $8.20 from the 2020-03-17 withdrawal) | 53 | +53.5% | +20.2% to +162.0% | 45 | 48 | +64.1% | 23 of 53 |
| 2021 (FY20's $3.77 from 2021-01-27) | 52 | +4.5% | -22.0% to +54.4% | 4 | 29 | -1.2% | 23 of 52 |
| class CHEAP | 64 | +40.1% | -20.3% to +162.0% | 56 | 25 | +23.4% | 56 of 64 |
| class FAIR | 41 | +16.8% | -13.5% to +43.6% | 11 | 8 | +15.4% | 16 of 41 |
| class RICH | 104 | +13.4% | -22.0% to +72.5% | 28 | 60 | +3.8% | 43 of 104 |
| tier BUY | 73 | +51.1% | +23.8% to +162.0% | 68 | 43 | +50.4% | 49 of 73 |
| tier ACCUMULATE | 20 | +36.7% | +20.2% to +47.0% | 16 | 5 | +19.9% | 10 of 20 |
| tier WATCHLIST | 42 | +23.0% | -20.3% to +47.1% | 7 | 16 | +18.6% | 13 of 42 |
| tier AVOID | 74 | +2.8% | -22.0% to +54.4% | 4 | 29 | -0.8% | 43 of 74 |
| all | 209 | +29.7% | -22.0% to +162.0% | 95 | 93 | +14.0% | 115 of 209 |

3-year and scenario view, and class medians:

    3y (209 dates): median +58.4%, beat SPY 144; 2-yr scenario landing: BEAR 1, BASE 65, BULL 91, XBULL 52
    CHEAP 2y excess median -9.3pp 3y median +50.5%
    FAIR 2y excess median -16.6pp 3y median +58.3%
    RICH 2y excess median +4.8pp 3y median +59.7%

What the outcomes suggest (hypotheses):
- **CHEAP worked on the absolute hurdle, not against the market.** 56 of the 64 CHEAP dates cleared the 15%/yr hurdle (median +40.1%
  over two years), but only 25 beat SPY. The 39 CHEAP dates of 2019 (12x-16x the FY2019 ranges against a 13.2x-13.4x median) returned a
  median +36.2% and cleared the hurdle on 34, yet beat SPY on only 5: the stock rose with a strong market into the 2020 crash.
- **The CHEAP dates of the COVID-19 trough were the batch's best calls.** The 13 CHEAP dates of March to May 2020 (FY19's $8.20 after the
  withdrawal, the price 9x-11x) returned a median +97.5% and beat SPY on all 13; the 22 CHEAP dates of 2020 a median +77.8%.
- **RICH was not a sell signal here either.** The 24 RICH dates from 2020-07-24 (on FY19's $8.20 with BASE at the 2020 revenue
  declines) returned a median +43.8% and beat SPY on all 24: the revenue collapse BASE extrapolated reversed in 2021. The call held on
  none of them.
- **The 2021 RICH calls (FY20's $3.77, 30x-50x) were mixed:** the 28 dates to mid-July 2021 returned +12.7% and beat SPY on 21, the 24
  from the Q2 2021 print +0.0% (the call held on 16). The current year resting on a year of reserve builds made every 2021 date RICH; the
  two-year results neither confirm nor clearly refute it.
- **2018 (FAIR and RICH on the FY2018 ranges)** returned little (+1.1% median), mostly ending in the 2020 drawdown: RICH 2018 held on 20
  of 22 dates.
- Which of these rest on the judgement calls: the CHEAP 2019 calls move with the signals at BEAR (52 CHEAP to RICH across the batch) and
  with FY2017 at GAAP (48 CHEAP to FAIR, the 2017-2018 days of the window repriced); the trough's CHEAP calls do not depend on the
  withdrawal reading (it moves only later 2020 dates, RICH to CHEAP); the late-2020 RICH calls are the 23 that reading the Investor Update
  as no withdrawal would make CHEAP; the 2021 RICH calls rest on FY2020 at GAAP (19 of the later ones move with FY2020 excluded).

## 2022-2026 (hindsight)

256 dates, 2022-01-07 to 2026-11-27. HINDSIGHT, computed 2026-11-30 after the build, the README section, the controls and the firewall
were committed (`retro/generators/axp/findings_tables_2226.py`). Labels, never inputs: nothing here enters a model, and any rule it
suggests needs a new method version and a full re-run.

Horizons end at 2026-11-30, so only the earlier dates have them: 6 months on 230 dates, 1 year on 204, 2 years on 152 (to 2024-11-29),
3 years on 99 (benchmark SPY, total returns with dividends; "beat" = excess over SPY above 0; the 2-year call check is `retro_tool
outcome`'s: CHEAP should clear the hurdle or beat SPY, RICH should miss both).

| Group | Dates | 6m total / excess (median), beat | 1y total / excess (median), beat | 2y total / excess (median), beat | 3y total / excess (median), beat | 2y call hit |
|---|---|---|---|---|---|---|
| class CHEAP | 33 | +17.8% / +4.4pp, 25 of 33 | +42.9% / +13.3pp, 24 of 33 | +104.6% / +47.5pp, 33 of 33 | +119.3% / +40.5pp, 33 of 33 | 33 of 33 |
| class FAIR | 50 | +7.4% / +0.9pp, 27 of 50 | +24.2% / +4.3pp, 28 of 50 | +78.6% / +34.8pp, 50 of 50 | +106.2% / +36.9pp, 45 of 45 | 3 of 50 |
| class RICH | 173 | +2.4% / +0.8pp, 77 of 147 | +15.5% / +1.7pp, 63 of 121 | +34.5% / +3.4pp, 39 of 69 | +65.2% / +23.2pp, 21 of 21 | 18 of 69 |
| 2022 | 52 | +0.8% / -1.4pp, 24 of 52 | +2.2% / -4.6pp, 15 of 52 | +61.3% / +19.9pp, 48 of 52 | +104.4% / +44.4pp, 52 of 52 | 18 of 52 |
| 2023 | 52 | +12.3% / +0.9pp, 29 of 52 | +46.5% / +24.1pp, 44 of 52 | +92.3% / +46.0pp, 52 of 52 | +108.0% / +31.9pp, 47 of 47 | 22 of 52 |
| 2024 | 52 | +18.8% / +7.1pp, 45 of 52 | +27.6% / +11.2pp, 52 of 52 | +36.9% / -2.1pp, 22 of 48 | - | 14 of 48 |
| 2025 | 52 | +9.1% / +2.1pp, 27 of 52 | +10.5% / -11.6pp, 4 of 48 | - | - | 0 of 0 |
| 2026 | 48 | +0.3% / -11.6pp, 4 of 22 | - | - | - | 0 of 0 |
| 2022-2023 CHEAP | 33 | +17.8% / +4.4pp, 25 of 33 | +42.9% / +13.3pp, 24 of 33 | +104.6% / +47.5pp, 33 of 33 | +119.3% / +40.5pp, 33 of 33 | 33 of 33 |
| 2022-2023 FAIR | 48 | +6.2% / +0.6pp, 25 of 48 | +23.6% / +2.8pp, 26 of 48 | +78.4% / +33.0pp, 48 of 48 | +106.2% / +36.9pp, 45 of 45 | 3 of 48 |
| 2022-2023 RICH | 23 | -14.5% / -5.8pp, 3 of 23 | -6.4% / -3.2pp, 9 of 23 | +24.0% / +5.8pp, 19 of 23 | +65.2% / +23.2pp, 21 of 21 | 4 of 23 |
| tier ACCUMULATE | 11 | +21.2% / +9.0pp, 10 of 11 | +65.5% / +37.3pp, 6 of 11 | +105.8% / +60.7pp, 11 of 11 | +131.6% / +43.8pp, 11 of 11 | 11 of 11 |
| tier WATCHLIST | 68 | +8.2% / +1.1pp, 39 of 68 | +30.2% / +7.0pp, 43 of 68 | +83.2% / +36.8pp, 68 of 68 | +109.0% / +37.4pp, 66 of 66 | 25 of 68 |
| tier AVOID | 177 | +2.9% / +0.8pp, 80 of 151 | +15.8% / +2.2pp, 66 of 125 | +36.0% / +5.1pp, 43 of 73 | +66.7% / +25.9pp, 22 of 22 | 18 of 73 |
| all | 256 | +8.1% / +1.6pp, 129 of 230 | +20.9% / +3.8pp, 115 of 204 | +63.6% / +23.1pp, 122 of 152 | +106.8% / +35.9pp, 99 of 99 | 54 of 152 |

- **The CHEAP calls held, all 33.** Every CHEAP date (2022-07-01 to 2023-11-10, on the FY2022 and FY2023 ranges at 12.6x-16x against a
  14.5x-15.0x median) cleared the 15%/yr hurdle and beat SPY at two years (median +104.6%, +47.5pp) and three years (+119.3%, +40.5pp).
  The legacy ACCUMULATE dates (11: autumn 2022, one in May 2023, autumn 2023) did best (+105.8% at two years).
- **FAIR was too cautious.** The 50 FAIR dates (almost all of 2022-2023) beat SPY on all 50 at two years (+78.6%, +34.8pp); the call
  check counts only 3 as held, as FAIR's expectation is a middle result and the stock doubled.
- **RICH was right only late.** The 23 RICH dates of 2022-2023 (FY20's $3.77 in January 2022, the FY2022 range at 17.6x-20.6x in the
  spring, the last weeks of 2023) fell 14.5% in six months but beat SPY by 5.8pp at two years and 23.2pp at three. RICH on every date
  of 2024 missed: the stock rose another 36.9% in two years (22 of 48 beat SPY; median excess +7.9pp on the first half of 2024, -11.1pp
  on the second). From 2025 the RICH calls look right so far (2025 dates' 1-year excess -11.6pp, 4 of 48 beat SPY; 2026's 6 months
  -11.6pp, 4 of 22), on short horizons.
- **The 2-year scenario landing** was BULL on 127 of 152 dates, XBULL 13, BASE 12, BEAR 0: the guided EPS growth (FY2022 $9.85 to FY2025
  $15.38, each year at or above its range) and the multiple's rise from 15x to 20x+ both came through, which the ten-year window's 14.5x-16x
  median could not anticipate.
- **Profile drift (a 2026 label, not an input):** the registry's current profile reads American Express as DURABLE, risk 2 ("Closed-loop
  premium card network with fee flywheel; credit cycle is the swing"), the same as every built date: no drift.

Hypotheses (to test elsewhere, never to fold back here):
- An own-history median from a decade of 13-16x multiples reads a sustained re-rating as RICH for years (2024 here): a premium franchise
  that compounds EPS at mid-teens may need a growth-adjusted reference before the class turns RICH.
- The credit-cost signal, at BEAR or near it through 2022-2023 on the year-ago reserve releases, cost nothing here (the sensitivity moved
  83 classes with every signal at BEAR); a signal read against a year-ago reserve release may need the releases' own reserve
  build/release split before it can score credit (a method change, a new version, a full re-run).
- None of the batch's own EPS readings (FY2024 without the Accertify gain, the gain in the 2024 ranges, the FY2026 adjusted range, the
  Q3 2022 bound) moved more than 4 classes: the 2022-2026 results were decided by the window, the guides read as the current year and the
  signals, not by the readings of the filings.
