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
