# ABT retrospective findings (hindsight)

Patterns seen in `outcome.json` for the ABT weekly dates: 105 from 2008-01-04 to 2009-12-31, all Abbott Laboratories (NYSE: ABT).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (a0cb273fe2, c91e9263ee, 9a532a14f7,
d309238e1e), on 2026-12-21. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today
DURABLE, risk 1, "Abbott: diversified devices/diagnostics/nutrition") was first seen there, after every model had been built, validated
and committed. Every date has its 6-month, 1-, 2- and 3-year horizons; the latest 3-year horizon (2012-12-31) precedes the 2013 AbbVie
separation, so no horizon crosses Yahoo's 2013 factor. Dividends are in the total returns. The 15%/yr hurdle is +32.2% over two years.
"Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 50 | -2.0% | -12.6% to +12.5% | 0 | 32 | -8.0% | 32 |
| class FAIR, legacy tier ACCUMULATE (2008-01-11 to 2008-01-11) | 1 | -4.2% | -4.2% to -4.2% | 0 | 1 | -19.8% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2008-01-18 to 2008-01-18) | 1 | -1.5% | -1.5% to -1.5% | 0 | 1 | -18.2% | 1 |
| FY07E $2.39 (2008-01-04 to 2008-01-18) | 3 | -1.5% | -4.2% to +2.9% | 0 | 3 | -18.2% | 3 |
| FY08E $3.15 (2008-01-24 to 2008-07-11) | 25 | +0.9% | -10.1% to +12.4% | 0 | 24 | -8.0% | 24 |
| FY08E $3.18 (2008-07-17 to 2008-10-10) | 13 | -7.4% | -12.6% to +12.5% | 0 | 7 | -12.2% | 7 |
| FY08E $3.24 (2008-10-16 to 2008-12-26) | 11 | -1.6% | -5.8% to +2.8% | 0 | 0 | -3.2% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -1.5% | -4.2% to +2.9% | 0 | 3 | -18.2% | 3 |
| latest print Q4 2007 (2008-01-24 to 2008-04-11) | 12 | +4.9% | -2.0% to +12.4% | 0 | 12 | -10.1% | 12 |
| latest print Q1 2008 (2008-04-17 to 2008-07-11) | 13 | -5.6% | -10.1% to +8.7% | 0 | 12 | -6.9% | 12 |
| latest print Q2 2008 (2008-07-17 to 2008-10-10) | 13 | -7.4% | -12.6% to +12.5% | 0 | 7 | -12.2% | 7 |
| latest print Q3 2008 (2008-10-16 to 2008-12-26) | 11 | -1.6% | -5.8% to +2.8% | 0 | 0 | -3.2% | 0 |
3y (52 dates with one): 0 of 52 cleared, 12 beat SPY; range -13.7% to +17.1%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +14.3% | -13.4% to +33.6% | 1 | 4 | +5.3% | 5 |
| FY08E $3.24 (2009-01-02 to 2009-01-09) | 2 | +0.9% | -4.4% to +0.9% | 0 | 0 | -1.1% | 0 |
| FY08E $3.05 (2009-01-16 to 2009-01-16) | 1 | +0.7% | +0.7% to +0.7% | 0 | 0 | +1.1% | 0 |
| FY09E $3.67 (2009-01-22 to 2009-12-31) | 50 | +15.2% | -13.4% to +33.6% | 1 | 4 | +5.5% | 5 |
| latest print Q3 2008 (2009-01-02 to 2009-01-16) | 3 | +0.7% | -4.4% to +0.9% | 0 | 0 | -1.1% | 0 |
| latest print Q4 2008 (2009-01-22 to 2009-04-09) | 12 | +7.8% | -13.4% to +22.3% | 0 | 0 | +4.7% | 0 |
| latest print Q1 2009 (2009-04-16 to 2009-07-10) | 13 | +24.5% | +15.8% to +33.6% | 1 | 0 | +9.7% | 1 |
| latest print Q2 2009 (2009-07-16 to 2009-10-09) | 13 | +19.6% | +9.7% to +25.9% | 0 | 4 | +9.7% | 4 |
| latest print Q3 2009 (2009-10-15 to 2009-12-31) | 12 | +9.8% | +2.9% to +14.3% | 0 | 0 | -5.3% | 0 |
3y (53 dates with one): 18 of 53 cleared, 18 beat SPY; range +6.2% to +63.2%

## What the labels suggest (hypotheses only)

- **Every date was CHEAP but one (FAIR, 2008-01-11), and only one cleared the hurdle.** The 105 dates returned -13.4% to +33.6% over
  two years; only 2009-05-01's +33.6% cleared the 15%/yr hurdle. The call held on 39 dates, every one by beating SPY rather than by
  clearing the hurdle: 34 of 2008's 52 (to 2008-10-10, as SPY fell through the crisis while ABT, a low-beta stock (its 1-year beta 0.34-0.67 on these dates), held its price),
  5 of 2009's 53 (SPY's 2009-2011 rally outran ABT's +10% to +34%).
- **Every date's two-year price landed at the BEAR scenario** (`scenario_landing_2y` BEAR on all 105): the stock's own multiple fell
  further while the dividends and modest price changes made the total returns. The CHEAP class rested on the 2007-2009 window the
  2006 reading leaves (2007's days at 21-26x FY07's $2.31 against 2008-2009's 11-19x the current-year guide); the window's own decline
  continued after AS_OF. That is a hypothesis about a short window anchored on one re-rated year, never a rule to fold back.
- **The 2009 CHEAP dates at 11-13x missed the hurdle by a wide margin less often than 2008's** (median +14.3% against -2.0%), but beat
  SPY on only 4 of 53, while 18 of 53 cleared the 3-year hurdle (+52.1%) against none of 2008's 52.
- The sensitivities measured before any outcome (the 2006 reading, the specified-items basis, BASE on reported growth, the Hospira
  distribution) moved at most 3 classes, all in January 2008; the signals at BEAR moved 10 (to RICH, 2008-01-04 to 2008-10-03), dates
  whose two-year returns were -12.6% to +12.5%.

# ABT 2010-2013 (hindsight)

Patterns seen in `outcome.json` for the 209 ABT weekly dates of 2010-01-08 to 2013-12-31, all Abbott Laboratories (NYSE: ABT). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The range was scored only after its point-in-time
set-up, build, validation outputs, index, README section and firewall result were committed and pushed (bcfdde7742, 6c2fbfff6d,
a292ed7355, a513b20a5d), on 2026-12-22; the 2008-2009 outcomes, `SERIES.md` and this file's earlier sections were first opened after
that. Every date has its 6-month, 1-, 2- and 3-year horizons. **Horizons that cross 2013-01-02 count the AbbVie distribution as Yahoo
books it, a split:** `retro_tool outcome` scores on Yahoo's split-adjusted closes, so the AbbVie shares a holder received are treated as
reinvested in Abbott at the distribution (every 2-year horizon from 2011-01-07 and every 3-year horizon crosses it); the 2013 dates
start after it. Dividends are in the total returns. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`.
`profile_drift` (today DURABLE, risk 1) was first seen in the outcomes.
## ABT 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-12-31) | 52 | +38.3% | +6.5% to +47.2% | 35 | 39 | +14.3% | 39 |
| FY09E $3.67 (2010-01-08 to 2010-01-22) | 3 | +8.0% | +6.5% to +9.0% | 0 | 0 | -7.0% | 0 |
| FY10E $3.94 (2010-01-28 to 2010-04-16) | 12 | +13.6% | +8.7% to +22.7% | 0 | 2 | -3.2% | 2 |
| FY10E $3.81 (2010-04-22 to 2010-07-16) | 13 | +38.3% | +24.5% to +47.2% | 11 | 13 | +16.6% | 13 |
| FY10E $3.6 (2010-07-22 to 2010-10-15) | 13 | +40.5% | +36.7% to +43.5% | 13 | 13 | +14.3% | 13 |
| FY10E $2.93 (2010-10-21 to 2010-12-31) | 11 | +42.6% | +32.6% to +46.3% | 11 | 11 | +29.9% | 11 |
| latest print Q3 2009 (2010-01-08 to 2010-01-22) | 3 | +8.0% | +6.5% to +9.0% | 0 | 0 | -7.0% | 0 |
| latest print Q4 2009 (2010-01-28 to 2010-04-16) | 12 | +13.6% | +8.7% to +22.7% | 0 | 2 | -3.2% | 2 |
| latest print Q1 2010 (2010-04-22 to 2010-07-16) | 13 | +38.3% | +24.5% to +47.2% | 11 | 13 | +16.6% | 13 |
| latest print Q2 2010 (2010-07-22 to 2010-10-15) | 13 | +40.5% | +36.7% to +43.5% | 13 | 13 | +14.3% | 13 |
| latest print Q3 2010 (2010-10-21 to 2010-12-31) | 11 | +42.6% | +32.6% to +46.3% | 11 | 11 | +29.9% | 11 |
3y (52 dates with one): 32 of 52 cleared, 34 beat SPY; range +33.9% to +80.9%

## ABT 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2011-01-07 to 2011-10-14) | 41 | +53.9% | +40.4% to +64.9% | 41 | 35 | +35.1% | 41 |
| class RICH, legacy tier AVOID (2011-10-20 to 2011-12-30) | 8 | +49.2% | +44.5% to +52.7% | 8 | 4 | +32.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-11-04 to 2011-11-25) | 3 | +53.7% | +50.5% to +58.9% | 3 | 2 | +35.9% | 3 |
| FY10E $2.93 (2011-01-07 to 2011-01-21) | 3 | +51.7% | +50.2% to +56.3% | 3 | 3 | +32.4% | 3 |
| FY11E $3.81 (2011-01-27 to 2011-04-15) | 12 | +57.8% | +51.9% to +64.9% | 12 | 12 | +37.2% | 12 |
| FY11E $3.75 (2011-04-21 to 2011-07-15) | 13 | +53.9% | +44.2% to +60.5% | 13 | 13 | +31.7% | 13 |
| FY11E $4.03 (2011-07-21 to 2011-10-14) | 13 | +47.8% | +40.4% to +57.9% | 13 | 7 | +40.0% | 13 |
| FY11E $3.11 (2011-10-20 to 2011-12-30) | 11 | +49.7% | +44.5% to +58.9% | 11 | 6 | +34.4% | 3 |
| latest print Q3 2010 (2011-01-07 to 2011-01-21) | 3 | +51.7% | +50.2% to +56.3% | 3 | 3 | +32.4% | 3 |
| latest print Q4 2010 (2011-01-27 to 2011-04-15) | 12 | +57.8% | +51.9% to +64.9% | 12 | 12 | +37.2% | 12 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +53.9% | +44.2% to +60.5% | 13 | 13 | +31.7% | 13 |
| latest print Q2 2011 (2011-07-21 to 2011-10-14) | 13 | +47.8% | +40.4% to +57.9% | 13 | 7 | +40.0% | 13 |
| latest print Q3 2011 (2011-10-20 to 2011-12-30) | 11 | +49.7% | +44.5% to +58.9% | 11 | 6 | +34.4% | 3 |
3y (52 dates with one): 52 of 52 cleared, 50 beat SPY; range +62.2% to +90.9%

## ABT 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 14 | +47.3% | +25.9% to +53.0% | 13 | 4 | +29.2% | 1 |
| class CHEAP, legacy tier BUY (2012-01-26 to 2012-06-01) | 17 | +41.6% | +32.9% to +50.0% | 17 | 9 | +28.8% | 17 |
| class CHEAP, legacy tier ACCUMULATE (2012-05-04 to 2012-07-13) | 8 | +37.7% | +33.7% to +41.6% | 8 | 0 | +24.1% | 8 |
| class FAIR, legacy tier WATCHLIST (2012-07-19 to 2012-10-12) | 12 | +37.6% | +29.3% to +40.0% | 11 | 0 | +19.6% | 12 |
| class RICH, legacy tier WATCHLIST (2012-11-16 to 2012-11-16) | 1 | +50.0% | +50.0% to +50.0% | 1 | 0 | +32.9% | 0 |
| FY11E $3.11 (2012-01-06 to 2012-01-20) | 3 | +52.7% | +51.8% to +52.9% | 3 | 3 | +34.4% | 0 |
| FY12E $4.65 (2012-01-26 to 2012-04-13) | 12 | +44.7% | +34.7% to +50.0% | 12 | 8 | +32.1% | 12 |
| FY12E $4.53 (2012-04-19 to 2012-07-13) | 13 | +37.6% | +32.9% to +42.9% | 13 | 1 | +24.1% | 13 |
| FY12E $4.34 (2012-07-19 to 2012-10-12) | 13 | +36.1% | +25.9% to +40.0% | 11 | 0 | +19.2% | 13 |
| FY12E $3.84 (2012-10-18 to 2012-12-28) | 11 | +46.3% | +32.3% to +53.0% | 11 | 1 | +28.7% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-20) | 3 | +52.7% | +51.8% to +52.9% | 3 | 3 | +34.4% | 0 |
| latest print Q4 2011 (2012-01-26 to 2012-04-13) | 12 | +44.7% | +34.7% to +50.0% | 12 | 8 | +32.1% | 12 |
| latest print Q1 2012 (2012-04-19 to 2012-07-13) | 13 | +37.6% | +32.9% to +42.9% | 13 | 1 | +24.1% | 13 |
| latest print Q2 2012 (2012-07-19 to 2012-10-12) | 13 | +36.1% | +25.9% to +40.0% | 11 | 0 | +19.2% | 13 |
| latest print Q3 2012 (2012-10-18 to 2012-12-28) | 11 | +46.3% | +32.3% to +53.0% | 11 | 1 | +28.7% | 0 |
3y (52 dates with one): 40 of 52 cleared, 36 beat SPY; range +26.1% to +83.4%

## ABT 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-01-18) | 3 | +40.1% | +39.3% to +40.6% | 3 | 0 | +24.0% | 3 |
| class RICH, legacy tier AVOID (2013-01-24 to 2013-12-31) | 50 | +36.1% | +18.5% to +48.6% | 29 | 39 | +23.7% | 6 |
| FY12E $3.84 (2013-01-04 to 2013-01-18) | 3 | +40.1% | +39.3% to +40.6% | 3 | 0 | +24.0% | 3 |
| FY13E $1.42 (2013-01-24 to 2013-10-11) | 38 | +37.0% | +27.7% to +48.6% | 29 | 29 | +24.2% | 4 |
| FY13E $1.49 (2013-10-17 to 2013-12-31) | 12 | +23.7% | +18.5% to +26.9% | 0 | 10 | +22.4% | 2 |
| latest print Q3 2012 (2013-01-04 to 2013-01-18) | 3 | +40.1% | +39.3% to +40.6% | 3 | 0 | +24.0% | 3 |
| latest print Q4 2012 (2013-01-24 to 2013-04-12) | 12 | +38.4% | +30.8% to +45.6% | 10 | 6 | +21.7% | 2 |
| latest print Q1 2013 (2013-04-18 to 2013-07-12) | 13 | +37.0% | +29.9% to +48.0% | 11 | 10 | +20.5% | 2 |
| latest print Q2 2013 (2013-07-18 to 2013-10-11) | 13 | +40.3% | +27.7% to +48.6% | 8 | 13 | +32.4% | 0 |
| latest print Q3 2013 (2013-10-17 to 2013-12-31) | 12 | +23.7% | +18.5% to +26.9% | 0 | 10 | +22.4% | 2 |
3y (53 dates with one): 0 of 53 cleared, 1 beat SPY; range +7.1% to +37.1%

## What the 2010-2013 labels suggest (hypotheses only)

- **The CHEAP calls held on 108 of 121 dates, the RICH calls on 7 of 73.** Every CHEAP date of 2011 (41) and of 2012 (25) and 35 of
  2010's 52 cleared the two-year hurdle (2010-2012 CHEAP returns +6.5% to +64.9%); the misses were 2010's first 15 dates (FY09E and FY10E
  $3.94, +6.5% to +22.7%) and 2 of the next 13. FAIR held on all 15.
- **The RICH calls rested on GAAP guides carrying one-off charges, and the stock did not care.** The late-2011 RICH dates (FY11E $3.11,
  with the $1.5 billion litigation reserve) returned +44.5% to +52.7% over two years, the late-2012 ones (FY12E $3.84, with the debt
  extinguishment costs) +32.3% to +53.0%; the call held on none of the 11 RICH dates of 2011-10-20 to 2012-01-20 and none of the 11 FY12E $3.84 ones. The
  pre-outcome sensitivity had already shown that the ongoing (specified-items) basis would have made 22 of these RICH dates CHEAP. A
  hypothesis for the live model only: a GAAP range depressed by one listed charge may read a quality compounder as RICH; never a rule to
  fold back into this archive.
- **2013: RICH on all 50 dates from the Q4 2012 print, held on 6.** At 23-25x FY13E against a window priced and earned with AbbVie
  (17.4-17.6x median), the new Abbott returned +18.5% to +48.6% over two years; 29 cleared the hurdle and 39 beat SPY. The window's
  mismatch (days with AbbVie against a company without it) is the likeliest reason, a hypothesis that the AbbVie-as-a-split sensitivity
  could not test (it moves only the 3 January dates) and that a window restarting at a large separation would test on another ticker.
  None of the 53 dates of 2013 cleared the three-year hurdle (+7.1% to +37.1%).
- **The 3 CHEAP dates of January 2013** (the price without AbbVie against FY12E with it, 8.6x) "held" by clearing the hurdle (+39.3% to
  +40.6%) for a reason unrelated to the 8.6x: the class was an artefact of the as-traded price against the published EPS, disclosed
  before the outcomes.
- Scenario landings at two years: BASE 101, BULL 48, XBULL 32, BEAR 28 (2008-2009: BEAR on all 105).

# ABT 2014-2017 (hindsight)

Patterns seen in `outcome.json` for the 209 ABT weekly dates of 2014-01-03 to 2017-12-29, all Abbott Laboratories (NYSE: ABT). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The range was scored only after its point-in-time
set-up, build, validation outputs, index, README section and firewall result were committed and pushed (a55415e1d8, 32ea1a2137,
b59bd203dd), on 2026-12-22; the 2008-2013 outcomes, `SERIES.md` and this file's earlier sections were first opened after that. Every
date has its 6-month, 1-, 2- and 3-year horizons. No distribution or split falls in any horizon (Yahoo books no ABT factor after
2013-01-02); the Mylan shares Abbott received in 2015 went to Abbott, not its holders. Dividends are in the total returns. The 15%/yr
hurdle is +32.2% over two years. "Call held" is `call_check_2y`. `profile_drift` (today DURABLE, risk 1) was first seen in the outcomes.

## ABT 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-03 to 2014-12-26) | 52 | +4.1% | -12.4% to +21.0% | 0 | 6 | +5.4% | 46 |
| FY13E $1.49 (2014-01-03 to 2014-01-17) | 3 | +7.7% | +7.4% to +21.0% | 0 | 2 | +17.2% | 1 |
| FY14E $1.18 (2014-01-23 to 2014-07-11) | 25 | +4.1% | -4.1% to +20.8% | 0 | 4 | +14.6% | 21 |
| FY14E $1.21 (2014-07-17 to 2014-10-17) | 14 | +6.5% | +0.1% to +12.7% | 0 | 0 | -0.5% | 14 |
| FY14E $1.23 (2014-10-23 to 2014-12-26) | 10 | -5.7% | -12.4% to +0.2% | 0 | 0 | -6.0% | 10 |
| latest print Q3 2013 (2014-01-03 to 2014-01-17) | 3 | +7.7% | +7.4% to +21.0% | 0 | 2 | +17.2% | 1 |
| latest print Q4 2013 (2014-01-23 to 2014-04-11) | 12 | +8.8% | +0.5% to +19.2% | 0 | 2 | +17.4% | 10 |
| latest print Q1 2014 (2014-04-17 to 2014-07-11) | 13 | +2.6% | -4.1% to +20.8% | 0 | 2 | +9.1% | 11 |
| latest print Q2 2014 (2014-07-17 to 2014-10-17) | 14 | +6.5% | +0.1% to +12.7% | 0 | 0 | -0.5% | 14 |
| latest print Q3 2014 (2014-10-23 to 2014-12-26) | 10 | -5.7% | -12.4% to +0.2% | 0 | 0 | -6.0% | 10 |
3y (52 dates with one): 0 of 52 cleared, 5 beat SPY; range +8.5% to +42.2%

## ABT 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-01-23) | 4 | -3.5% | -10.0% to -3.4% | 0 | 0 | -9.1% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2015-01-30 to 2015-08-14) | 3 | +1.8% | -3.9% to +2.5% | 0 | 0 | -13.4% | 0 |
| class FAIR, legacy tier ACCUMULATE (2015-02-06 to 2015-07-31) | 8 | +0.7% | -2.5% to +3.3% | 0 | 0 | -11.3% | 0 |
| class RICH, legacy tier WATCHLIST (2015-02-20 to 2015-07-17) | 17 | +0.2% | -6.6% to +2.5% | 0 | 0 | -13.8% | 17 |
| class RICH, legacy tier ACCUMULATE (2015-04-10 to 2015-04-10) | 1 | -3.3% | -3.3% to -3.3% | 0 | 0 | -12.2% | 1 |
| class CHEAP, legacy tier BUY (2015-08-21 to 2015-12-31) | 20 | +28.6% | +8.1% to +35.4% | 6 | 4 | +4.3% | 6 |
| FY14E $1.23 (2015-01-02 to 2015-01-23) | 4 | -3.5% | -10.0% to -3.4% | 0 | 0 | -9.1% | 4 |
| FY15E $1.38 (2015-01-30 to 2015-07-17) | 25 | -1.0% | -6.6% to +2.5% | 0 | 0 | -13.3% | 18 |
| FY15E $1.55 (2015-07-23 to 2015-10-16) | 13 | +23.6% | +1.8% to +35.4% | 4 | 3 | +1.3% | 4 |
| FY15E $1.6 (2015-10-22 to 2015-12-31) | 11 | +28.6% | +24.7% to +34.3% | 2 | 1 | +4.3% | 2 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | -3.5% | -10.0% to -3.4% | 0 | 0 | -9.1% | 4 |
| latest print Q4 2014 (2015-01-30 to 2015-04-17) | 12 | -1.0% | -3.9% to +1.4% | 0 | 0 | -11.7% | 6 |
| latest print Q1 2015 (2015-04-23 to 2015-07-17) | 13 | +0.5% | -6.6% to +2.5% | 0 | 0 | -13.8% | 12 |
| latest print Q2 2015 (2015-07-23 to 2015-10-16) | 13 | +23.6% | +1.8% to +35.4% | 4 | 3 | +1.3% | 4 |
| latest print Q3 2015 (2015-10-22 to 2015-12-31) | 11 | +28.6% | +24.7% to +34.3% | 2 | 1 | +4.3% | 2 |
3y (53 dates with one): 18 of 53 cleared, 24 beat SPY; range +27.9% to +86.1%

## ABT 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-10-14) | 27 | +60.3% | +39.7% to +75.3% | 27 | 26 | +34.6% | 27 |
| class RICH, legacy tier BUY (2016-04-21 to 2016-07-15) | 3 | +53.5% | +39.8% to +54.9% | 3 | 3 | +35.6% | 0 |
| class FAIR, legacy tier ACCUMULATE (2016-07-21 to 2016-10-07) | 3 | +58.8% | +52.1% to +71.6% | 3 | 3 | +37.0% | 0 |
| class RICH, legacy tier ACCUMULATE (2016-07-29 to 2016-08-19) | 2 | +51.2% | +50.7% to +51.2% | 2 | 2 | +32.4% | 0 |
| class RICH, legacy tier WATCHLIST (2016-08-05 to 2016-08-12) | 2 | +48.9% | +47.0% to +48.9% | 2 | 2 | +29.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2016-09-02 to 2016-09-30) | 4 | +68.8% | +63.9% to +78.6% | 4 | 4 | +42.7% | 4 |
| class RICH, legacy tier AVOID (2016-10-20 to 2016-12-30) | 11 | +85.1% | +71.3% to +101.1% | 11 | 11 | +60.4% | 0 |
| FY15E $1.6 (2016-01-08 to 2016-01-22) | 3 | +50.4% | +49.8% to +54.1% | 3 | 2 | +21.4% | 3 |
| FY16E $1.6 (2016-01-29 to 2016-04-15) | 12 | +60.1% | +39.7% to +72.9% | 12 | 12 | +29.5% | 12 |
| FY16E $1.41 (2016-04-21 to 2016-07-15) | 13 | +64.1% | +39.8% to +74.0% | 13 | 13 | +42.7% | 10 |
| FY16E $1.31 (2016-07-21 to 2016-10-14) | 13 | +63.9% | +47.0% to +78.6% | 13 | 13 | +40.7% | 6 |
| FY16E $0.6 (2016-10-20 to 2016-12-30) | 11 | +85.1% | +71.3% to +101.1% | 11 | 11 | +60.4% | 0 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +50.4% | +49.8% to +54.1% | 3 | 2 | +21.4% | 3 |
| latest print Q4 2015 (2016-01-29 to 2016-04-15) | 12 | +60.1% | +39.7% to +72.9% | 12 | 12 | +29.5% | 12 |
| latest print Q1 2016 (2016-04-21 to 2016-07-15) | 13 | +64.1% | +39.8% to +74.0% | 13 | 13 | +42.7% | 10 |
| latest print Q2 2016 (2016-07-21 to 2016-10-14) | 13 | +63.9% | +47.0% to +78.6% | 13 | 13 | +40.7% | 6 |
| latest print Q3 2016 (2016-10-20 to 2016-12-30) | 11 | +85.1% | +71.3% to +101.1% | 11 | 11 | +60.4% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +75.9% to +136.4%

## ABT 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 42 | +72.5% | +50.1% to +88.2% | 42 | 42 | +47.0% | 0 |
| class FAIR, legacy tier WATCHLIST (2017-04-20 to 2017-08-11) | 8 | +81.3% | +68.6% to +85.3% | 8 | 8 | +57.5% | 0 |
| class RICH, legacy tier WATCHLIST (2017-08-04 to 2017-08-18) | 2 | +79.0% | +78.8% to +79.0% | 2 | 2 | +54.4% | 0 |
| FY16E $0.6 (2017-01-06 to 2017-01-20) | 3 | +74.1% | +72.4% to +82.0% | 3 | 3 | +57.8% | 0 |
| FY17E $0.97 (2017-01-26 to 2017-07-14) | 25 | +77.9% | +68.6% to +88.2% | 25 | 25 | +52.0% | 0 |
| FY17E $1.08 (2017-07-21 to 2017-10-13) | 13 | +70.8% | +50.1% to +83.3% | 13 | 13 | +48.0% | 0 |
| FY17E $0.98 (2017-10-19 to 2017-12-29) | 11 | +56.9% | +51.8% to +60.8% | 11 | 11 | +41.2% | 0 |
| latest print Q3 2016 (2017-01-06 to 2017-01-20) | 3 | +74.1% | +72.4% to +82.0% | 3 | 3 | +57.8% | 0 |
| latest print Q4 2016 (2017-01-26 to 2017-04-13) | 12 | +79.2% | +71.6% to +88.2% | 12 | 12 | +52.2% | 0 |
| latest print Q1 2017 (2017-04-20 to 2017-07-14) | 13 | +77.7% | +68.6% to +85.3% | 13 | 13 | +52.0% | 0 |
| latest print Q2 2017 (2017-07-21 to 2017-10-13) | 13 | +70.8% | +50.1% to +83.3% | 13 | 13 | +48.0% | 0 |
| latest print Q3 2017 (2017-10-19 to 2017-12-29) | 11 | +56.9% | +51.8% to +60.8% | 11 | 11 | +41.2% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +63.7% to +131.1%

## What the 2014-2017 labels suggest (hypotheses only)

- **The calls split by era, not by class.** RICH held on 68 of 136 dates: 46 of 2014's 52 and all 22 of 2015's (2-year returns -12.4% to
  +21.0%, none clearing the hurdle), and none of the 62 RICH dates of 2016-2017 (+39.8% to +101.1%, every one clearing it).
  CHEAP held on 37 of 54: all 31 of 2016, 6 of the 23 of 2015 (the late-2015 CHEAP dates returned +8.1% to +35.4%). FAIR held on none of
  19. Scenario landings at two years: XBULL 103, BASE 69, BULL 29, BEAR 8.
- **The 2016-2017 RICH calls rested on GAAP guides carrying one-offs and the St. Jude Medical amortization, and the stock did not care**,
  the same pattern as the late-2011 and late-2012 RICH dates of the 2010-2013 section: FY16E $0.60 (with the Mylan adjustment) and FY17E
  $0.97-1.08 put the price at 40-60x against a window median near 29x, yet the next two years returned +50% to +101%. The pre-outcome
  sensitivity already showed the adjusted basis would have moved 100-137 classes, mostly RICH to CHEAP. A hypothesis for the live
  model only: a GAAP range depressed by acquisition amortization or a listed charge may read a compounding device maker as RICH; never a
  rule to fold back into this archive.
- **2014-2015's RICH calls held because the stock went nowhere** (2014 dates: median +4.1% over two years, 6 of 52 beat SPY), against a
  short window (2013 onwards, after the 2012 reading) whose median sat near 24-32x. Whether the short window or the GAAP basis did the
  work cannot be told apart here: the 2012-kept sensitivity (147 classes, mostly RICH to CHEAP) moved exactly these dates.
- **The 2017 FAIR dates** (BASE on the St. Jude Medical quarters' reported growth, +24-30%) returned +68.6% to +85.3%; the comparable
  (pro forma) growth would have made them RICH, which would have missed too.
- 3-year horizons: 0 of 52 cleared the hurdle for 2014 dates, 18 of 53 for 2015, all 52 for 2016 and all 52 for 2017.

# ABT 2018-2021 (hindsight)

Patterns seen in `outcome.json` for the 209 ABT weekly dates of 2018-01-05 to 2021-12-31, all Abbott Laboratories (NYSE: ABT). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The range was scored only after its point-in-time
set-up, build, validation outputs, index, README section and firewall result were committed and pushed (b1aa7774f4, e018f8c5cf,
aa9fe4216f), on 2026-12-22; the 2008-2017 outcomes, `SERIES.md` and this file's earlier sections were first opened after that. Every
date has its 6-month, 1-, 2- and 3-year horizons. Yahoo books no ABT factor in any horizon. Dividends are in the total returns. The
15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`.

## ABT 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 40 | +57.3% | +46.0% to +69.7% | 40 | 40 | +35.4% | 0 |
| class FAIR, legacy tier WATCHLIST (2018-01-25 to 2018-03-29) | 9 | +41.4% | +9.7% to +53.1% | 5 | 9 | +37.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2018-02-09 to 2018-04-13) | 3 | +50.5% | +48.0% to +58.0% | 3 | 3 | +43.7% | 3 |
| FY17E $0.98 (2018-01-05 to 2018-01-19) | 3 | +49.7% | +48.7% to +54.2% | 3 | 3 | +37.3% | 0 |
| FY18E $1.27 (2018-01-25 to 2018-04-13) | 12 | +46.9% | +9.7% to +58.0% | 8 | 12 | +38.8% | 3 |
| FY18E $1.28 (2018-04-19 to 2018-07-13) | 13 | +51.2% | +46.4% to +64.6% | 13 | 13 | +37.3% | 0 |
| FY18E $1.37 (2018-07-19 to 2018-10-12) | 13 | +58.4% | +46.0% to +69.7% | 13 | 13 | +32.3% | 0 |
| FY18E $1.34 (2018-10-18 to 2018-12-28) | 11 | +57.1% | +49.8% to +66.8% | 11 | 11 | +34.5% | 0 |
| latest print Q3 2017 (2018-01-05 to 2018-01-19) | 3 | +49.7% | +48.7% to +54.2% | 3 | 3 | +37.3% | 0 |
| latest print Q4 2017 (2018-01-25 to 2018-04-13) | 12 | +46.9% | +9.7% to +58.0% | 8 | 12 | +38.8% | 3 |
| latest print Q1 2018 (2018-04-19 to 2018-07-13) | 13 | +51.2% | +46.4% to +64.6% | 13 | 13 | +37.3% | 0 |
| latest print Q2 2018 (2018-07-19 to 2018-10-12) | 13 | +58.4% | +46.0% to +69.7% | 13 | 13 | +32.3% | 0 |
| latest print Q3 2018 (2018-10-18 to 2018-12-28) | 11 | +57.1% | +49.8% to +66.8% | 11 | 11 | +34.5% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +67.8% to +125.9%
1y range 13.2 39.9 excess 2y 0.7 53.9
drawdown -31.6 -11.7

## ABT 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-01-18) | 3 | +63.8% | +59.8% to +64.2% | 3 | 3 | +39.5% | 0 |
| class CHEAP, legacy tier BUY (2019-01-24 to 2019-12-06) | 44 | +55.3% | +37.4% to +74.2% | 44 | 26 | +36.1% | 44 |
| class RICH, legacy tier BUY (2019-06-21 to 2019-12-27) | 5 | +59.5% | +34.6% to +65.6% | 5 | 3 | +38.5% | 0 |
| FY18E $1.34 (2019-01-04 to 2019-01-18) | 3 | +63.8% | +59.8% to +64.2% | 3 | 3 | +39.5% | 0 |
| FY19E $1.85 (2019-01-24 to 2019-04-12) | 12 | +59.4% | +51.5% to +74.2% | 12 | 12 | +32.7% | 12 |
| FY19E $2 (2019-04-18 to 2019-07-12) | 13 | +55.7% | +34.6% to +72.3% | 13 | 7 | +36.1% | 11 |
| FY19E $2.09 (2019-07-18 to 2019-10-11) | 13 | +50.7% | +37.4% to +57.4% | 13 | 2 | +34.6% | 13 |
| FY19E $2.07 (2019-10-17 to 2019-12-27) | 11 | +58.8% | +46.6% to +65.6% | 11 | 8 | +39.7% | 8 |
| latest print Q3 2018 (2019-01-04 to 2019-01-18) | 3 | +63.8% | +59.8% to +64.2% | 3 | 3 | +39.5% | 0 |
| latest print Q4 2018 (2019-01-24 to 2019-04-12) | 12 | +59.4% | +51.5% to +74.2% | 12 | 12 | +32.7% | 12 |
| latest print Q1 2019 (2019-04-18 to 2019-07-12) | 13 | +55.7% | +34.6% to +72.3% | 13 | 7 | +36.1% | 11 |
| latest print Q2 2019 (2019-07-18 to 2019-10-11) | 13 | +50.7% | +37.4% to +57.4% | 13 | 2 | +34.6% | 13 |
| latest print Q3 2019 (2019-10-17 to 2019-12-27) | 11 | +58.8% | +46.6% to +65.6% | 11 | 8 | +39.7% | 8 |
3y (52 dates with one): 20 of 52 cleared, 23 beat SPY; range +25.1% to +106.0%
1y range -11.1 39.1 excess 2y -12.9 29.8
drawdown -31.6 -31.6

## ABT 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2020-01-03 to 2020-10-16) | 16 | +11.0% | -5.8% to +65.7% | 2 | 2 | +17.7% | 14 |
| class CHEAP, legacy tier BUY (2020-01-10 to 2020-12-31) | 31 | +27.6% | -9.8% to +85.0% | 14 | 9 | +36.2% | 14 |
| class FAIR, legacy tier BUY (2020-04-17 to 2020-11-06) | 6 | +26.2% | -11.1% to +30.9% | 0 | 0 | +30.5% | 2 |
| FY19E $2.07 (2020-01-03 to 2020-01-17) | 3 | +62.3% | +47.8% to +65.7% | 3 | 3 | +41.6% | 1 |
| FY20E $2.4 (2020-01-23 to 2020-04-09) | 12 | +49.5% | +37.4% to +85.0% | 12 | 7 | +50.3% | 12 |
| FY20E $2.06 (2020-04-17 to 2020-12-31) | 38 | +11.0% | -11.1% to +33.6% | 1 | 1 | +17.7% | 17 |
| latest print Q3 2019 (2020-01-03 to 2020-01-17) | 3 | +62.3% | +47.8% to +65.7% | 3 | 3 | +41.6% | 1 |
| latest print Q4 2019 (2020-01-23 to 2020-04-09) | 12 | +49.5% | +37.4% to +85.0% | 12 | 7 | +50.3% | 12 |
| latest print Q1 2020 (2020-04-17 to 2020-07-10) | 13 | +26.6% | +16.9% to +33.6% | 1 | 1 | +33.7% | 3 |
| latest print Q2 2020 (2020-07-17 to 2020-10-16) | 14 | +7.0% | -5.8% to +15.1% | 0 | 0 | +14.9% | 14 |
| latest print Q3 2020 (2020-10-22 to 2020-12-31) | 11 | +1.5% | -11.1% to +3.9% | 0 | 0 | +3.8% | 0 |
3y (53 dates with one): 0 of 53 cleared, 6 beat SPY; range -12.0% to +51.7%
1y range 8.8 79.1 excess 2y -33.6 15.8
drawdown -32.8 -19.4

## ABT 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 52 | -11.7% | -24.9% to +5.3% | 0 | 0 | -11.6% | 0 |
| FY20E $2.06 (2021-01-08 to 2021-01-22) | 3 | +3.9% | +3.3% to +5.3% | 0 | 0 | -0.3% | 0 |
| FY21E $2.49 (2021-01-28 to 2021-05-28) | 18 | -8.6% | -16.6% to -3.3% | 0 | 0 | -10.2% | 0 |
| FY21E $2.85 (2021-06-04 to 2021-10-15) | 20 | -8.7% | -19.3% to -0.3% | 0 | 0 | -11.9% | 0 |
| FY21E $3.6 (2021-10-21 to 2021-12-31) | 11 | -19.0% | -24.9% to -15.2% | 0 | 0 | -18.7% | 0 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | +3.9% | +3.3% to +5.3% | 0 | 0 | -0.3% | 0 |
| latest print Q4 2020 (2021-01-28 to 2021-04-16) | 12 | -11.7% | -16.6% to -5.6% | 0 | 0 | -10.1% | 0 |
| latest print Q1 2021 (2021-04-21 to 2021-07-16) | 13 | -4.0% | -8.6% to -0.3% | 0 | 0 | -10.2% | 0 |
| latest print Q2 2021 (2021-07-23 to 2021-10-15) | 13 | -14.8% | -19.3% to -2.2% | 0 | 0 | -14.2% | 0 |
| latest print Q3 2021 (2021-10-21 to 2021-12-31) | 11 | -19.0% | -24.9% to -15.2% | 0 | 0 | -18.7% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -15.5% to +8.5%
1y range -22.5 23.1 excess 2y -23.8 -1.0
drawdown -36.2 -32.8

## What the 2018-2021 labels suggest (hypotheses only)

- **Calls held: CHEAP 61 of 130, RICH 14 of 64, FAIR 2 of 15.** Scenario landings at two years: XBULL 78, BASE 58, BEAR 49, BULL 24.
- **2018's 40 RICH dates all missed** (+46% to +70% over two years, every one beating SPY), the same pattern as the 2016-2017 RICH dates
  of the section above: GAAP guides carrying the St. Jude Medical and Alere amortization (FY17E $0.98, then FY18E $1.27-1.37) put the price at 45-60x
  against a window of 2013-2015's days. The pre-outcome sensitivities had already shown these dates are the ones the EPS-basis readings
  move (2017 kept at GAAP: 53 RICH to CHEAP; the adjusted ranges as current-year EPS: 47). A hypothesis for the live model only, as
  before: a GAAP figure depressed by recurring acquisition amortization may read a compounding device maker as RICH; never a rule to
  fold back into this archive.
- **2019's 44 CHEAP dates all held** (+37% to +74%), on the window that starts with 2018 after the 2017 reading: the short window put
  the price at its own low percentiles. The "gaps only" sensitivity (91 classes, 67 CHEAP to RICH, 2019-01-24 to 2021-04-16) moved exactly
  these dates, so the 2017 reading did the work; it cannot be told whether that is method or luck.
- **2020 split at the suspension.** The CHEAP dates to 2020-04-09 (FY20E $2.40) returned +37% to +85%; from the suspension, FY19's $2.06
  stood and the classes moved with BASE on each quarter's organic growth, and returns fell to -11% to +34% (1 of 38 cleared the hurdle).
- **All 52 CHEAP dates of 2021 missed** (median -11.7% over two years, none beating SPY): BASE took the COVID-19 testing quarters'
  +28% to +35% organic growth as forward growth. A hypothesis for the live model only: a quarter's organic growth inflated by a
  temporary product (testing) is a poor proxy for forward growth where no fiscal-year sales guide is given.
- 3-year horizons: all 52 of 2018 cleared the hurdle, 20 of 52 for 2019, none of 2020's 53 or 2021's 52.

# ABT 2022-2026 (hindsight)

Patterns seen in `outcome.json` for the 259 ABT weekly dates of 2022-01-07 to 2026-12-18, all Abbott Laboratories (NYSE: ABT). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The range was scored only after its point-in-time
set-up, build, validation outputs, index, README section and firewall result were committed and pushed (bfe092ecad, a75c912a65,
8f8f40e0d9), on 2026-12-22; the 2008-2021 outcomes, `SERIES.md` and this file's earlier sections were first opened after that. The 155
dates to 2024-12-20 have a 2-year horizon, the 102 of 2022-2023 a 3-year one; the 104 dates from 2024-12-27 have none yet (2025's have a
1-year one to 2025-12-19). Yahoo books no ABT factor in any horizon. Dividends are in the total returns. The 15%/yr hurdle is +32.2%
over two years. "Call held" is `call_check_2y`.

## ABT 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2022-01-07 to 2022-12-30) | 52 | +1.0% | -15.4% to +29.8% | 0 | 0 | -3.1% | 0 |
| FY21E $3.6 (2022-01-07 to 2022-01-21) | 3 | -8.0% | -15.4% to -5.7% | 0 | 0 | -18.6% | 0 |
| FY22E $3.94 (2022-01-27 to 2022-10-14) | 38 | -0.1% | -10.5% to +22.1% | 0 | 0 | -4.2% | 0 |
| FY22E $3.78 (2022-10-20 to 2022-12-30) | 11 | +14.4% | +6.6% to +29.8% | 0 | 0 | +4.1% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-01-21) | 3 | -8.0% | -15.4% to -5.7% | 0 | 0 | -18.6% | 0 |
| latest print Q4 2021 (2022-01-27 to 2022-04-14) | 12 | -3.7% | -10.5% to +8.9% | 0 | 0 | -13.4% | 0 |
| latest print Q1 2022 (2022-04-21 to 2022-07-15) | 13 | -2.3% | -9.7% to +4.9% | 0 | 0 | -3.5% | 0 |
| latest print Q2 2022 (2022-07-21 to 2022-10-14) | 13 | +14.6% | -4.1% to +22.1% | 0 | 0 | +2.8% | 0 |
| latest print Q3 2022 (2022-10-20 to 2022-12-30) | 11 | +14.4% | +6.6% to +29.8% | 0 | 0 | +4.1% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -11.8% to +45.1%
1y range -19.2 5.5 excess 2y -52.1 -13.4
drawdown -33.5 -21.3

## ABT 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-11-10) | 8 | +38.8% | +3.0% to +48.9% | 5 | 0 | +33.4% | 5 |
| class RICH, legacy tier BUY (2023-01-26 to 2023-12-29) | 43 | +28.5% | +12.8% to +46.1% | 14 | 0 | +14.2% | 29 |
| class FAIR, legacy tier BUY (2023-11-17 to 2023-11-17) | 1 | +35.2% | +35.2% to +35.2% | 1 | 0 | +28.8% | 0 |
| FY22E $3.78 (2023-01-06 to 2023-01-20) | 3 | +4.4% | +3.0% to +4.4% | 0 | 0 | -1.2% | 0 |
| FY23E $3.15 (2023-01-26 to 2023-07-14) | 25 | +28.5% | +16.5% to +46.1% | 8 | 0 | +10.9% | 17 |
| FY23E $3.12 (2023-07-21 to 2023-10-13) | 13 | +33.3% | +12.8% to +48.9% | 7 | 0 | +21.5% | 7 |
| FY23E $3.16 (2023-10-19 to 2023-12-29) | 11 | +28.1% | +17.3% to +41.9% | 5 | 0 | +24.8% | 10 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +4.4% | +3.0% to +4.4% | 0 | 0 | -1.2% | 0 |
| latest print Q4 2022 (2023-01-26 to 2023-04-14) | 12 | +33.5% | +16.5% to +46.1% | 6 | 0 | +10.7% | 6 |
| latest print Q1 2023 (2023-04-20 to 2023-07-14) | 13 | +28.5% | +21.2% to +35.5% | 2 | 0 | +11.3% | 11 |
| latest print Q2 2023 (2023-07-21 to 2023-10-13) | 13 | +33.3% | +12.8% to +48.9% | 7 | 0 | +21.5% | 7 |
| latest print Q3 2023 (2023-10-19 to 2023-12-29) | 11 | +28.1% | +17.3% to +41.9% | 5 | 0 | +24.8% | 10 |
3y (50 dates with one): 0 of 52 cleared, 0 beat SPY; range -17.5% to +25.1%
1y range -8.8 29.6 excess 2y -52.5 -2.7
drawdown -21.3 -17.3

## ABT 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2024-01-05 to 2024-01-19) | 3 | +12.9% | +10.2% to +18.2% | 0 | 0 | +13.9% | 3 |
| class CHEAP, legacy tier BUY (2024-01-25 to 2024-12-20) | 47 | -4.3% | -15.0% to +7.8% | 0 | 0 | +7.9% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2024-03-08 to 2024-03-08) | 1 | -5.6% | -5.6% to -5.6% | 0 | 0 | +5.4% | 0 |
| FY23E $3.16 (2024-01-05 to 2024-01-19) | 3 | +12.9% | +10.2% to +18.2% | 0 | 0 | +13.9% | 3 |
| FY24E $3.3 (2024-01-25 to 2024-04-12) | 12 | -0.3% | -5.6% to +3.5% | 0 | 0 | +13.1% | 0 |
| FY24E $3.33 (2024-04-18 to 2024-07-12) | 13 | -11.0% | -15.0% to -3.6% | 0 | 0 | +15.3% | 0 |
| FY24E $3.35 (2024-07-19 to 2024-10-11) | 13 | -0.6% | -10.1% to +7.8% | 0 | 0 | -1.5% | 0 |
| FY24E $3.37 (2024-10-17 to 2024-12-20) | 10 | -4.9% | -8.4% to -1.5% | 0 | 0 | -8.8% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-01-19) | 3 | +12.9% | +10.2% to +18.2% | 0 | 0 | +13.9% | 3 |
| latest print Q4 2023 (2024-01-25 to 2024-04-12) | 12 | -0.3% | -5.6% to +3.5% | 0 | 0 | +13.1% | 0 |
| latest print Q1 2024 (2024-04-18 to 2024-07-12) | 13 | -11.0% | -15.0% to -3.6% | 0 | 0 | +15.3% | 0 |
| latest print Q2 2024 (2024-07-19 to 2024-10-11) | 13 | -0.6% | -10.1% to +7.8% | 0 | 0 | -1.5% | 0 |
| latest print Q3 2024 (2024-10-17 to 2024-12-20) | 10 | -4.9% | -8.4% to -1.5% | 0 | 0 | -8.8% | 0 |
3y: none yet
1y range 0.0 33.0 excess 2y -59.4 -23.1
drawdown -41.1 -17.3

## What the 2022-2026 labels suggest (hypotheses only)

- **Calls held: CHEAP 5 of 108, RICH 32 of 46, FAIR 0 of 1** (the dates with a 2-year horizon). Scenario landings at two years: BEAR
  80, BASE 75; none reached BULL or XBULL.
- **All 52 CHEAP dates of 2022 missed** (median +1.0% over two years, none beating SPY, drawdowns of 21-34%): FY21's $3.94 and FY22E,
  both carrying the COVID-19 testing boom, set the P/E at 25-38x against a window whose 2020-2021 days were priced on the same boom, and
  BASE took the testing quarters' organic growth. This repeats the 2021 finding of the section above (a quarter's organic growth
  inflated by testing as forward growth); a hypothesis for the live model only.
- **2023's 43 RICH dates mostly held** (29 of 43 under the hurdle, the 3 of January 2024 too, median +28.5%, none beating SPY): BASE took the negative organic
  growth of the testing run-off quarters (-14.5% to -1.5%). The 5 CHEAP dates of October-November 2023 returned +34% to +49% and
  cleared; the 3 of January 2023 did not.
- **All 48 CHEAP dates of 2024 missed** (median about -4% over two years, -15% to +8%, none beating SPY): FY24E's $3.30-3.37 at 30-35x read as cheap
  against a window still holding 2020-2022's high multiples. A hypothesis only: a seven-year window that spans a one-off demand boom
  (testing) may keep the median high after it ends; the five-year window sensitivity (73 classes, 29 CHEAP to FAIR from 2023-10-13)
  moved some of these dates before any outcome was seen.
- **2025 (1-year labels only):** the 43 FAIR dates fell 10-35% over one year and the 4 RICH dates 27-36%, none beating SPY; the
  FAIR reading rests on FY23's $3.26 standing while 2024 is excluded and the 2025 guides are adjusted only. Too early for a 2-year call.
- **2026 (no horizon yet):** the CHEAP dates from the Q4 2025 print rest on the one-year window that the 2024 reading leaves; nothing can
  be said of them yet.
- 3-year horizons: none of 2022's 52 or 2023's 50 cleared the hurdle or beat SPY.
