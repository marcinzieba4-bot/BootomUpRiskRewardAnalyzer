# HLT 2014-2017: findings (HINDSIGHT)

Computed on 2026-12-23, after the 201 models, the README section and the firewall result were committed. These are labels and hypotheses,
**never inputs**: nothing here may change a rule, a fact or an HLT model (CLAUDE.md, "Outcomes"). Tables by
`python3 retro/generators/hlt/findings_tables.py`; "vs SPY" is total return less SPY's over the same span. Figures are medians. Returns across
2017-01-04 hold the value of the Park Hotels & Resorts and Hilton Grand Vacations shares once, through Yahoo's factor.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 168 | +24.8 | +9.1 | +29.4 | +6.5 | +47.7 | +9.1 | +17.1 | -33.2 | 87/168 |
| FAIR | 8 | +18.4 | +0.0 | +35.3 | +16.9 | +27.4 | -9.3 | +21.0 | -27.2 | 3/8 |
| RICH | 25 | +37.0 | +22.1 | +40.6 | +17.6 | +37.9 | +2.3 | +32.9 | -27.2 | 0/25 |
| 2014 H1 | 18 | +29.4 | +17.5 | -2.1 | -14.6 | +35.1 | +0.4 | +8.6 | -44.8 | 0/18 |
| 2014 H2 | 26 | -0.8 | -3.8 | -3.8 | -16.1 | +39.5 | +5.8 | -10.7 | -44.8 | 0/26 |
| 2015 H1 | 26 | -25.6 | -25.5 | +3.7 | -12.6 | +40.4 | +4.3 | -14.1 | -44.8 | 0/26 |
| 2015 H2 | 27 | -3.0 | -12.9 | +41.6 | +11.8 | +52.1 | +5.7 | +17.0 | -33.2 | 16/27 |
| 2016 H1 | 25 | +44.8 | +23.5 | +89.8 | +53.5 | +101.9 | +51.6 | +65.2 | -12.1 | 25/25 |
| 2016 H2 | 27 | +42.2 | +23.1 | +59.3 | +24.5 | +101.7 | +54.8 | +60.1 | -14.5 | 23/27 |
| 2017 H1 | 26 | +38.0 | +22.9 | +47.2 | +23.3 | +27.6 | +3.6 | +32.8 | -27.2 | 13/26 |
| 2017 H2 | 26 | +12.6 | -2.8 | +41.6 | +17.8 | +34.1 | -7.2 | +21.3 | -27.2 | 13/26 |
| all | 201 | +24.6 | +9.5 | +36.9 | +13.8 | +45.7 | +7.3 | +19.9 | -27.2 | 90/201 |

2-year scenario landing by class: CHEAP BASE 93, CHEAP BEAR 57, CHEAP BULL 18, FAIR BULL 8, RICH BASE 4, RICH BULL 21

**What happened**
- **The classes did not order the returns.** RICH dates returned +40.6% in two years (17.6 points ahead of SPY), FAIR +35.3% and CHEAP +29.4% (6.5 ahead).
  The check counts 87 of 168 CHEAP calls as right and none of the 25 RICH ones.
- **CHEAP covered three different years.** The 44 dates of 2014 returned -3.0%, 15.9 points behind SPY. The 53 of 2015 returned +14.2%, 5.9 behind. The
  48 of 2016, bought at $18 to $25, returned +74.7%, 40.0 ahead. The label was the same on all of them, so it separated nothing.
- **The entry price did the work.** The stock fell from $31 in the second quarter of 2015 to $16 in early 2016 and then recovered. The 81
  dates under the EPP floor returned +64.2% (28.9 points ahead of SPY), the 120 above it +18.7% (3.2 behind). In February to April 2016 the price
  sat 13% to 23% under it. But the 15 dates under it in 2014 returned only +1.3%.
- **RICH was early on a rising business.** The 11 RICH dates of February to April 2017 came from one weak quarter's fee guide (+2-4%) and returned +49.2%.
  The 10 from late October 2017, at $72 to $80, returned +37.5%.
- **57 of 168 CHEAP dates landed in BEAR after two years,** though BEAR assumed no fall in earnings. Earnings did not fall; the multiple did.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. A history made only of recovery years gives CHEAP by construction: BEAR is flat and BULL repeats the rebound. Read Ratio B with care until the
   window holds a bad year.
2. In such a stock the distance to the EPP floor may say more than the class: here the dates under the floor did better, except in 2014.
3. One quarter's guide moves BASE and with it the class; the year's guide would be steadier (it changed 2 classes here).

**Limits.** The 201 weekly dates overlap almost entirely: one stock, one fall and one recovery, close to a single observation and not a hit rate.

# HLT 2018-2021: findings (HINDSIGHT)

Computed on 2026-12-23, after the 209 models, the README part and the firewall result were committed. Labels and hypotheses, **never inputs**. Tables by
`python3 retro/generators/hlt/findings_tables.py --from 2018-01-01 --to 2021-12-31`; medians, "vs SPY" is total return less SPY's.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 52 | +3.4 | +11.2 | +25.9 | +10.1 | +74.4 | +32.6 | +9.4 | -32.7 | 47/52 |
| FAIR | 85 | +6.7 | -1.5 | +32.2 | -11.2 | +51.6 | +1.2 | +18.4 | -50.9 | 47/85 |
| RICH | 72 | +31.1 | +9.4 | +31.9 | +17.9 | +69.4 | +36.5 | +20.6 | -32.7 | 2/72 |
| 2018 H1 | 26 | +7.9 | +0.7 | -3.8 | -11.8 | +52.7 | -4.3 | +15.1 | -50.5 | 8/26 |
| 2018 H2 | 26 | +26.7 | +18.4 | +20.7 | -3.6 | +75.0 | +10.9 | +17.9 | -50.9 | 15/26 |
| 2019 H1 | 26 | -11.6 | -12.0 | +43.0 | -1.0 | +72.0 | +12.2 | +9.8 | -50.9 | 21/26 |
| 2019 H2 | 26 | -5.5 | -20.9 | +36.1 | -16.5 | +35.5 | -0.4 | +20.2 | -50.9 | 12/26 |
| 2020 H1 | 26 | +59.1 | +14.3 | +64.5 | +30.6 | +79.9 | +29.9 | +76.2 | -26.2 | 17/26 |
| 2020 H2 | 27 | +46.4 | +14.1 | +39.0 | +25.2 | +71.4 | +37.4 | +54.5 | -32.7 | 0/27 |
| 2021 H1 | 25 | +20.7 | +12.4 | +15.1 | +11.2 | +68.3 | +37.2 | +9.0 | -32.7 | 0/25 |
| 2021 H2 | 27 | -3.4 | +8.2 | +18.0 | +15.5 | +69.7 | +40.0 | +4.8 | -32.7 | 23/27 |
| all | 209 | +12.2 | +8.1 | +31.6 | +6.4 | +65.7 | +25.2 | +16.9 | -32.7 | 96/209 |

2-year scenario landing by class: CHEAP BASE 20, CHEAP BEAR 23, CHEAP BULL 9, FAIR BASE 66, FAIR BULL 19, RICH BULL 72

**What happened**
- **The classes again did not order the returns.** Over two years CHEAP dates returned +25.9%, FAIR +32.2% and RICH +31.9%. Against SPY the order is RICH +17.9 points,
  CHEAP +10.1 and FAIR -11.2. The check counts 47 of 52 CHEAP calls as right and 2 of 72 RICH ones.
- **The 10 CHEAP dates of March to May 2020 were the best of the range:** bought at $56 to $90, +113.7% in two years, 48.3 points ahead of SPY. The class rested on the
  price falling to the EPP floor, not on a view of the pandemic.
- **RICH from 2020-07-02 to 2021-07-23 was the costly label.** The 56 dates ($75 to $129) returned +28.3% in two years, 18.8 points ahead of SPY, and none counts as right. BASE read
  the collapse of fees as a rate that would go on for two years.
- **The CHEAP dates from 2021-07-30 are right by accident.** All 23 count as right (+17.9%, 15.5 ahead), on a BASE of +220% and then +93% a year. The 13 RICH dates before
  them, at $120 to $129, did about the same (+15.1%, 10.9 ahead). The flip carried no information.
- **2018 and 2019 lagged SPY** by 5.9 and 10.9 points: every two-year window from March 2018 to December 2019 ends in or after the fall of 2020.
- **The floor helped again.** The 28 dates at or under the EPP floor returned +60.9% (29.9 ahead), the 181 above it +30.4% (4.9 ahead). The floor's distance ranks the raw two-year
  return at -0.45, but SPY's excess at +0.09, so much of that is the market's own rebound in 2020.
- **BEAR never came close.** At $16 to $23 it assumed a halving of earnings a year, which is the spin-off seam. The lowest close of the range, $55.94 on 2020-04-03, was more than twice
  that. The 23 CHEAP dates listed as BEAR landings are those of 2021-07-30 on: BASE stood at $382 to $1,040, so BEAR was the nearest scenario.

**Hypotheses for the live model** (to test on other tickers, not to apply here)
1. Without a guide, one quarter's growth against a shutdown is not a two-year rate. A comparison with the last normal year, or a cap, would be steadier: it moves
   23 classes here, all of them the late-2021 flip.
2. A change of perimeter in the EPS history should not set BEAR. A history on one perimeter would move 98 to 100 of the 209 classes.
3. When a cyclical company withdraws its outlook, the distance to a floor on the last normal year's EPS said more than the class.

**Limits.** The 209 weekly dates overlap almost entirely: one stock, one shock and one recovery. The CHEAP hit rate is mostly two episodes.
