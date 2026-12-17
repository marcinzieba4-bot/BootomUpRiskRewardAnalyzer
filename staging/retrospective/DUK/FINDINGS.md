# DUK retrospective findings (hindsight)

Patterns seen in `outcome.json` for the DUK weekly dates: 105 from 2008-01-04 to 2009-12-31, all Duke Energy Corporation (NYSE: DUK). They
are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time
build, validation outputs, README section and firewall result were committed and pushed (4a74335643, 9ad423bd62, e8dbfea1f5, d1f56ac8d9),
on 2026-12-16. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`, from
`data/business_profiles.json`: today DURABLE, risk 1) was first seen there, after every model had been built, validated and committed.
Every date has its 6-month, 1-, 2- and 3-year horizons (the last ends 2012-12-31; Yahoo's 2012 reverse split is inside some horizons and
the returns are computed on the split-adjusted series). Total returns include the quarterly dividends. Medians of an even count take the
upper middle value. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the
benchmark (SPY), RICH should miss the hurdle and lag the benchmark. Tables: `python3 retro/generators/duk/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +6.1% | -6.6% to +35.4% | 4 | 40 | -7.8% | 44 |
| FY07E $1.15 (2008-01-04 to 2008-02-01) | 5 | -2.2% | -6.6% to +3.1% | 0 | 5 | -21.0% | 5 |
| FY08E $1.27 (2008-02-06 to 2008-04-25) | 12 | +0.8% | -3.6% to +6.9% | 0 | 12 | -13.9% | 12 |
| FY08E $1.24 (2008-05-02 to 2008-12-26) | 35 | +10.3% | -3.5% to +35.4% | 4 | 23 | -5.5% | 27 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -2.2% | -6.6% to +3.1% | 0 | 5 | -21.0% | 5 |
| latest print Q4 2007 (2008-02-06 to 2008-04-25) | 12 | +0.8% | -3.6% to +6.9% | 0 | 12 | -13.9% | 12 |
| latest print Q1 2008 (2008-05-02 to 2008-08-01) | 14 | +4.8% | -3.5% to +10.5% | 0 | 14 | -8.8% | 14 |
| latest print Q2 2008 (2008-08-06 to 2008-10-31) | 13 | +10.7% | +6.1% to +35.4% | 1 | 9 | -5.5% | 10 |
| latest print Q3 2008 (2008-11-06 to 2008-12-26) | 8 | +31.9% | +24.9% to +35.3% | 3 | 0 | +13.5% | 3 |

- **The CHEAP calls of January-September 2008 "held" only by beating a falling SPY**: -6.6% to +10.5% over two years, none over the
  hurdle, every one ahead of SPY (+6.9pp to +17.4pp), with 36-42% drawdowns inside the two years. The class rests on a window whose
  2004-2006 days are priced with Spectra Energy against Spectra-free EPS (a median of 29-31x against 14-17x on the dates): on a post-spin
  window the README's sensitivity turns 58 dates RICH. That the CHEAP label carried no absolute return here is a hypothesis about that
  reading's cost, never an input: changing the rule would be a new method version and a full re-run, with the reason recorded.
- **The 8 CHEAP dates of 2008-10-17 to 2008-12-05 failed**: +22.7% to +31.9% (none over the hurdle, by 0.3pp to 9.5pp) while SPY recovered
  faster from its lows (-2.5pp to -27.2pp).
- Over three years 6 of the 52 dates of 2008 cleared the hurdle (+1.3% to +70.4%) and 49 beat SPY.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-24) | 52 | +38.5% | +27.0% to +63.8% | 39 | 23 | +17.6% | 47 |
| class RICH, legacy tier BUY (2009-12-31 to 2009-12-31) | 1 | +39.2% | +39.2% to +39.2% | 1 | 1 | +10.3% | 0 |
| FY08E $1.24 (2009-01-02 to 2009-01-30) | 5 | +31.2% | +28.1% to +34.7% | 1 | 0 | +12.6% | 1 |
| FY09E $1.01 (2009-02-06 to 2009-12-31) | 48 | +39.8% | +27.0% to +63.8% | 39 | 24 | +17.9% | 46 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +31.2% | +28.1% to +34.7% | 1 | 0 | +12.6% | 1 |
| latest print Q4 2008 (2009-02-06 to 2009-05-01) | 13 | +45.7% | +27.0% to +63.8% | 12 | 0 | +23.9% | 12 |
| latest print Q1 2009 (2009-05-06 to 2009-07-31) | 13 | +44.3% | +32.7% to +55.2% | 13 | 2 | +24.4% | 13 |
| latest print Q2 2009 (2009-08-05 to 2009-10-23) | 12 | +34.8% | +28.5% to +42.7% | 8 | 12 | +17.1% | 12 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +38.1% | +28.1% to +41.7% | 6 | 10 | +11.9% | 9 |

- **The CHEAP calls of 2009 held on 47 of 52 dates**: +27.0% to +63.8% over two years, 39 over the hurdle, 23 ahead of SPY; the 5 misses
  are the dates of January to early February 2009 (+27.0% to +32.0%, just under the hurdle, behind SPY's rebound).
- **The one RICH call failed** (2009-12-31, the window's median having fallen to 20.3x as the post-spin days accumulated): +39.2% over two
  years, over the hurdle and 22.3pp ahead of SPY.
- Over three years 43 of the 53 dates of 2009 cleared the hurdle (+37.0% to +97.0%) and 41 beat SPY.

Scenario landing over two years (the price against the model's four scenario prices): BEAR 69, BASE 36.

What this batch does not show: one utility over one cycle, with one class on 104 of 105 dates. The class is almost wholly the Spectra
pricing of the window (the README's largest calls, 45-58 classes), so the batch tests that reading, not the stock selection: a CHEAP label
from a pre-spin window was worth only relative returns in 2008 and the market's rebound in 2009. A test of it needs other spin-offs and
other years, never this archive.


# DUK 2010-2013 (hindsight)

209 weekly dates from 2010-01-08 to 2013-12-31, Duke Energy Corporation (NYSE: DUK) on every date. Labels and hypotheses only: never feed
them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README section
and firewall result were committed and pushed (8f527869d2, 1e0d10ced6, bdd84a9baf, aaa4e31599), on 2026-12-16; the 2008-2009 findings
above, `SERIES.md` and the earlier `outcome.json` files were first opened after that. Every date has its 6-month, 1-, 2- and 3-year
horizons (the last ends 2016-12-30); Yahoo's 2012 reverse split is inside many horizons and the returns are computed on the split-adjusted
series. The 15%/yr hurdle is +32.2% over two years; "Call held" is `call_check_2y` as above. The current-year column labels each date's
anchor as its model printed it, so FY12E $1.28 (to 2012-06-29) and $3.84 (from 2012-07-06) are the same FY11 EPS before and after the
reverse split. Tables: `python3 retro/generators/duk/findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2010-01-08 to 2010-02-05) | 5 | +40.0% | +37.7% to +43.1% | 5 | 5 | +15.9% | 0 |
| class CHEAP, legacy tier BUY (2010-02-12 to 2010-07-02) | 15 | +42.9% | +38.3% to +57.3% | 15 | 15 | +22.7% | 15 |
| class CHEAP, legacy tier ACCUMULATE (2010-02-19 to 2010-12-31) | 29 | +35.9% | +24.9% to +51.8% | 22 | 27 | +21.7% | 29 |
| class FAIR, legacy tier ACCUMULATE (2010-09-24 to 2010-10-22) | 3 | +31.5% | +30.9% to +34.0% | 1 | 2 | +20.0% | 3 |
| FY09E $1.01 (2010-01-08 to 2010-02-05) | 5 | +40.0% | +37.7% to +43.1% | 5 | 5 | +15.9% | 0 |
| FY10E $0.82 (2010-02-12 to 2010-12-31) | 47 | +39.7% | +24.9% to +57.3% | 38 | 44 | +21.5% | 47 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | +40.0% | +37.7% to +43.1% | 5 | 5 | +15.9% | 0 |
| latest print Q4 2009 (2010-02-12 to 2010-04-30) | 12 | +40.1% | +37.7% to +43.7% | 12 | 12 | +20.1% | 12 |
| latest print Q1 2010 (2010-05-05 to 2010-07-30) | 13 | +46.1% | +40.4% to +57.3% | 13 | 13 | +23.1% | 13 |
| latest print Q2 2010 (2010-08-04 to 2010-10-22) | 12 | +34.6% | +30.9% to +43.9% | 10 | 9 | +21.8% | 12 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +30.1% | +24.9% to +33.7% | 3 | 10 | +21.5% | 10 |

- **The CHEAP calls of 2010 held on all 44 dates**: +24.9% to +57.3% over two years, 37 over the hurdle, 42 ahead of SPY; the 3 FAIR dates
  of late September and October (+30.9% to +34.0%) "held" too.
- **The 5 RICH dates of January 2010 failed**: +37.7% to +43.1%, every one over the hurdle and ahead of SPY.
- Over three years 30 of the 52 dates cleared the hurdle (+42.2% to +71.8%) and 23 beat SPY.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2011-01-07 to 2011-02-11) | 6 | +36.7% | +32.6% to +39.0% | 6 | 6 | +20.4% | 6 |
| class CHEAP, legacy tier BUY (2011-02-18 to 2011-10-28) | 24 | +37.7% | +21.5% to +45.2% | 14 | 12 | +20.2% | 14 |
| class RICH, legacy tier BUY (2011-05-04 to 2011-12-02) | 17 | +32.4% | +22.4% to +42.4% | 9 | 12 | +18.4% | 5 |
| class RICH, legacy tier ACCUMULATE (2011-11-11 to 2011-12-30) | 5 | +18.4% | +14.0% to +24.7% | 0 | 0 | +8.6% | 5 |
| FY10E $0.82 (2011-01-07 to 2011-02-11) | 6 | +36.7% | +32.6% to +39.0% | 6 | 6 | +20.4% | 6 |
| FY11E $1.00 (2011-02-18 to 2011-12-30) | 46 | +32.3% | +14.0% to +45.2% | 23 | 24 | +19.0% | 24 |
| latest print Q3 2010 (2011-01-07 to 2011-02-11) | 6 | +36.7% | +32.6% to +39.0% | 6 | 6 | +20.4% | 6 |
| latest print Q4 2010 (2011-02-18 to 2011-04-29) | 11 | +42.1% | +37.1% to +45.2% | 11 | 11 | +20.4% | 11 |
| latest print Q1 2011 (2011-05-04 to 2011-07-29) | 13 | +34.8% | +27.4% to +42.4% | 9 | 12 | +19.0% | 1 |
| latest print Q2 2011 (2011-08-03 to 2011-10-28) | 13 | +27.2% | +21.5% to +42.3% | 3 | 1 | +15.3% | 3 |
| latest print Q3 2011 (2011-11-04 to 2011-12-30) | 9 | +22.4% | +14.0% to +29.9% | 0 | 0 | +10.2% | 9 |

- **The CHEAP calls of January to April 2011 held** (17 dates, +32.6% to +45.2%, every one ahead of SPY); **those of August to October 2011
  (13 dates) mostly failed** (+21.5% to +42.3%, 3 over the hurdle, 1 ahead of SPY).
- **The RICH calls split**: 12 of the 13 of May-July 2011 failed (+27.4% to +42.4%, 9 over the hurdle, 12 ahead of SPY), the 9 of November-December
  2011 held (+14.0% to +29.9%, none over the hurdle, none ahead of SPY).
- Over three years none of the 52 dates cleared the hurdle (+39.0% to +50.1%) and 8 beat SPY.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2012-01-06 to 2012-02-10) | 6 | +17.8% | +14.8% to +19.3% | 0 | 0 | +8.6% | 6 |
| class RICH, legacy tier BUY (2012-02-17 to 2012-07-27) | 24 | +20.4% | +10.4% to +27.4% | 0 | 0 | +8.0% | 24 |
| class CHEAP, legacy tier BUY (2012-08-03 to 2012-12-28) | 22 | +29.4% | +14.9% to +46.1% | 10 | 0 | +10.8% | 10 |
| FY11E $1.00 (2012-01-06 to 2012-02-10) | 6 | +17.8% | +14.8% to +19.3% | 0 | 0 | +8.6% | 6 |
| FY12E $1.28 (2012-02-17 to 2012-06-29) | 20 | +21.5% | +10.4% to +27.4% | 0 | 0 | +9.8% | 20 |
| FY12E $3.84 (2012-07-06 to 2012-12-28) | 26 | +25.8% | +14.9% to +46.1% | 10 | 0 | +10.3% | 14 |
| latest print Q3 2011 (2012-01-06 to 2012-02-10) | 6 | +17.8% | +14.8% to +19.3% | 0 | 0 | +8.6% | 6 |
| latest print Q4 2011 (2012-02-17 to 2012-04-27) | 11 | +22.1% | +20.1% to +27.4% | 0 | 0 | +10.4% | 11 |
| latest print Q1 2012 (2012-05-04 to 2012-07-27) | 13 | +17.1% | +10.4% to +22.2% | 0 | 0 | +5.0% | 13 |
| latest print Q2 2012 (2012-08-03 to 2012-11-02) | 14 | +25.2% | +14.9% to +36.1% | 2 | 0 | +9.7% | 2 |
| latest print Q3 2012 (2012-11-09 to 2012-12-28) | 8 | +40.1% | +35.2% to +46.1% | 8 | 0 | +16.5% | 8 |

- **The 30 RICH calls of January to July 2012 held**: +10.4% to +27.4%, none over the hurdle, none ahead of SPY.
- **The 22 CHEAP calls of August to December 2012 split**: the 14 resting on the Q2 2012 print failed but 2 (+14.9% to +36.1%), the 8 resting on
  the Q3 2012 print (BASE carrying Progress's revenue) held by clearing the hurdle (+35.2% to +46.1%), none ahead of SPY.
- Over three years 1 of the 52 dates cleared the hurdle and none beat SPY.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-11-01) | 44 | +15.6% | +7.3% to +40.1% | 5 | 1 | +10.4% | 6 |
| class RICH, legacy tier AVOID (2013-11-07 to 2013-11-07) | 1 | +1.6% | +1.6% to +1.6% | 0 | 0 | +5.2% | 1 |
| class FAIR, legacy tier WATCHLIST (2013-11-15 to 2013-12-31) | 8 | +8.9% | +2.1% to +13.9% | 0 | 0 | +8.4% | 7 |
| FY12E $3.84 (2013-01-04 to 2013-02-08) | 6 | +38.8% | +29.5% to +40.1% | 5 | 0 | +11.7% | 5 |
| FY13E $3.01 (2013-02-14 to 2013-12-31) | 47 | +14.5% | +1.6% to +26.6% | 0 | 1 | +9.5% | 9 |
| latest print Q3 2012 (2013-01-04 to 2013-02-08) | 6 | +38.8% | +29.5% to +40.1% | 5 | 0 | +11.7% | 5 |
| latest print Q4 2012 (2013-02-14 to 2013-04-26) | 11 | +15.6% | +12.0% to +26.6% | 0 | 0 | +8.4% | 0 |
| latest print Q1 2013 (2013-05-03 to 2013-08-02) | 14 | +15.5% | +10.2% to +22.6% | 0 | 0 | +12.4% | 0 |
| latest print Q2 2013 (2013-08-08 to 2013-11-01) | 13 | +14.2% | +7.3% to +25.2% | 0 | 1 | +15.8% | 1 |
| latest print Q3 2013 (2013-11-07 to 2013-12-31) | 9 | +6.1% | +1.6% to +13.9% | 0 | 0 | +8.2% | 8 |

- **The 44 CHEAP calls of 2013 failed on 38**: +7.3% to +40.1% over two years, 5 over the hurdle (the January-February dates still on the Q3
  2012 print), 1 ahead of SPY. From the Q4 2012 print (2013-02-14) every CHEAP date rests on BASE carrying the Progress quarters' revenue
  growth (+62.5% to +69.1%) against FY12's $3.01: the README's sensitivity at 0% moves 38 of them to FAIR or RICH.
- **The RICH date (2013-11-07) held and the 8 FAIR dates of November-December 2013 held on 7** (+1.6% to +13.9%).
- Over three years none of the 53 dates cleared the hurdle and 7 beat SPY.

Totals: CHEAP 140 (call held 80, hurdle 72, ahead of SPY 61), RICH 58 (held 41), FAIR 11 (held 10). Scenario landing over two years: BASE 155,
BEAR 52, BULL 2.

What this batch does not show: one regulated utility through a slow recovery and a large merger, scored against a strong market. The CHEAP
calls that held did so in 2010 and early 2011, on a window still priced with Spectra before 2007 (99 classes move without it); the 2013
CHEAP calls rest on an acquisition's revenue read as growth, the BASE rule's "as published" reading, and mostly failed. These are
hypotheses about two readings (a pre-spin window; acquired revenue in BASE), never inputs: a change would be a new method version and a full
re-run, tested on other tickers and years, never on this archive.


# DUK 2014-2017 (hindsight)

208 weekly dates from 2014-01-10 to 2017-12-29, Duke Energy Corporation (NYSE: DUK) on every date. Labels and hypotheses only: never feed
them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README section
and firewall result were committed and pushed, on 2026-12-17; the 2008-2013 findings above, `SERIES.md` and the earlier `outcome.json`
files were first opened after that. Every date has its 6-month, 1-, 2- and 3-year horizons (the last ends 2020-12-29). The 15%/yr hurdle
is +32.2% over two years; "Call held" is `call_check_2y` as above. Tables: `python3 retro/generators/duk/findings_tables.py 2014,2015,2016,2017`.

**Across the range:** RICH 153 dates (2-year median +13.9%, 11 over the hurdle, 28 ahead of SPY, call held on 124), FAIR 37 (+21.4%, none
over the hurdle, 31 ahead of SPY), CHEAP 18 (+19.1%, none over the hurdle, 17 ahead of SPY, held on 17). No date of the range cleared the
hurdle over three years. The 2-year scenario landing was BASE on 109 dates and BULL on 99. The 2026 profile copied into each outcome
(`profile_drift`: today DURABLE, risk 1) was first seen there.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2014-01-10 to 2014-09-12) | 15 | +22.1% | +12.9% to +29.0% | 0 | 15 | +4.5% | 13 |
| class CHEAP, legacy tier BUY (2014-02-19 to 2014-06-13) | 13 | +19.1% | +12.9% to +24.4% | 0 | 13 | +3.8% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2014-04-25 to 2014-06-20) | 5 | +17.8% | +12.4% to +22.3% | 0 | 4 | +1.0% | 4 |
| class FAIR, legacy tier ACCUMULATE (2014-06-27 to 2014-06-27) | 1 | +22.8% | +22.8% to +22.8% | 0 | 1 | +1.0% | 0 |
| class FAIR, legacy tier AVOID (2014-08-29 to 2014-09-26) | 4 | +17.6% | +15.9% to +19.7% | 0 | 4 | +3.3% | 4 |
| class RICH, legacy tier AVOID (2014-10-03 to 2014-12-26) | 13 | +2.2% | -1.9% to +13.9% | 0 | 0 | -3.3% | 13 |
| FY13E $3.01 (2014-01-10 to 2014-02-14) | 6 | +15.7% | +12.9% to +22.1% | 0 | 6 | +8.3% | 6 |
| FY14E $3.74 (2014-02-19 to 2014-12-26) | 45 | +17.8% | -1.9% to +29.0% | 0 | 31 | +2.8% | 41 |
| latest print Q3 2013 (2014-01-10 to 2014-02-14) | 6 | +15.7% | +12.9% to +22.1% | 0 | 6 | +8.3% | 6 |
| latest print Q4 2013 (2014-02-19 to 2014-05-02) | 11 | +19.0% | +12.4% to +24.4% | 0 | 10 | +3.4% | 10 |
| latest print Q1 2014 (2014-05-08 to 2014-08-01) | 13 | +22.8% | +17.6% to +29.0% | 0 | 13 | +3.5% | 10 |
| latest print Q2 2014 (2014-08-08 to 2014-10-31) | 13 | +17.0% | +3.8% to +27.1% | 0 | 8 | +3.0% | 13 |
| latest print Q3 2014 (2014-11-06 to 2014-12-26) | 8 | +1.4% | -1.9% to +3.3% | 0 | 0 | -3.3% | 8 |

- **The CHEAP calls of February-June 2014 held on 17 of 18 dates**: +12.4% to +24.4% over two years, none over the hurdle but 17 ahead of SPY.
- **The 13 RICH dates of October-December 2014 held on all 13**: -1.9% to +13.9%, all behind SPY (the Q3 2014 print's dates: +1.4% median).
- The FAIR dates (+12.9% to +29.0%) all beat SPY; nothing in 2014 cleared the hurdle over two or three years.
- Over three years (51 dates with one): 0 of 51 cleared, 12 beat SPY; range +9.2% to +35.3%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +23.5% | -5.7% to +43.3% | 11 | 25 | +8.6% | 27 |
| FY14E $3.74 (2015-01-02 to 2015-02-13) | 7 | -2.0% | -5.7% to +5.8% | 0 | 0 | -7.1% | 7 |
| FY15E $3.46 (2015-02-19 to 2015-12-31) | 46 | +26.7% | +7.4% to +43.3% | 11 | 25 | +11.1% | 20 |
| latest print Q3 2014 (2015-01-02 to 2015-02-13) | 7 | -2.0% | -5.7% to +5.8% | 0 | 0 | -7.1% | 7 |
| latest print Q4 2014 (2015-02-19 to 2015-04-24) | 10 | +15.2% | +7.4% to +19.3% | 0 | 1 | +3.6% | 9 |
| latest print Q1 2015 (2015-05-01 to 2015-07-31) | 14 | +23.5% | +13.9% to +31.6% | 0 | 11 | +9.6% | 3 |
| latest print Q2 2015 (2015-08-07 to 2015-10-30) | 13 | +27.9% | +20.5% to +39.2% | 4 | 7 | +12.9% | 6 |
| latest print Q3 2015 (2015-11-06 to 2015-12-31) | 9 | +39.7% | +26.3% to +43.3% | 7 | 6 | +21.5% | 2 |

- **The RICH calls of 2015 held on only 27 of 53 dates**: +23.5% median, 11 over the hurdle (late 2015, from the Q2 and Q3 2015 prints, +26.3% to +43.3%) and 25 ahead of SPY; the 7 January-February dates on FY14E $3.74 (-5.7% to +5.8%) held.
- The class rests on FY14's GAAP $3.46 (the International tax adjustment and other one-offs in) against a window median near 19x; the dates that failed are mostly those of the Q1-Q3 2015 prints, priced near the year's lows.
- Over three years (53 dates with one): 0 of 53 cleared, 9 beat SPY; range -1.0% to +50.0%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-09-30) | 32 | +6.7% | -2.0% to +25.4% | 0 | 0 | +4.3% | 32 |
| class RICH, legacy tier WATCHLIST (2016-05-04 to 2016-10-28) | 11 | +11.5% | +3.7% to +15.5% | 0 | 0 | +3.8% | 11 |
| class FAIR, legacy tier WATCHLIST (2016-11-04 to 2016-12-30) | 9 | +26.3% | +16.0% to +30.3% | 0 | 6 | +5.4% | 8 |
| FY15E $3.46 (2016-01-08 to 2016-02-12) | 6 | +16.1% | +4.6% to +25.4% | 0 | 0 | +16.7% | 6 |
| FY16E $4.02 (2016-02-19 to 2016-04-29) | 11 | +6.8% | +2.9% to +14.6% | 0 | 0 | +5.7% | 11 |
| FY16E $4.60 (2016-05-04 to 2016-12-30) | 35 | +9.4% | -2.0% to +30.3% | 0 | 6 | +2.9% | 34 |
| latest print Q3 2015 (2016-01-08 to 2016-02-12) | 6 | +16.1% | +4.6% to +25.4% | 0 | 0 | +16.7% | 6 |
| latest print Q4 2015 (2016-02-19 to 2016-04-29) | 11 | +6.8% | +2.9% to +14.6% | 0 | 0 | +5.7% | 11 |
| latest print Q1 2016 (2016-05-04 to 2016-07-29) | 13 | +3.0% | -2.0% to +8.5% | 0 | 0 | -0.6% | 13 |
| latest print Q2 2016 (2016-08-05 to 2016-10-28) | 13 | +10.7% | +4.2% to +15.5% | 0 | 0 | +1.5% | 13 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | +26.3% | +16.0% to +30.3% | 0 | 6 | +5.4% | 8 |

- **The 43 RICH dates of January-October 2016 held on all 43**: -2.0% to +25.4%, none over the hurdle and none ahead of SPY, the usable FY16E $4.60 included (May-October, +3.0% to +15.5%).
- The 9 FAIR dates from the Q3 2016 print (+16.0% to +30.3%) beat SPY on 6; read as RICH (the 2016-2017 ranges display only, the 17-class sensitivity) the call would have failed on those 6.
- Over three years (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +14.3% to +40.7%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2017-01-06 to 2017-02-24) | 8 | +20.8% | +18.5% to +24.7% | 0 | 5 | +3.8% | 8 |
| class RICH, legacy tier AVOID (2017-03-03 to 2017-12-29) | 44 | +15.2% | +6.5% to +23.5% | 0 | 3 | +1.1% | 41 |
| FY16E $4.60 (2017-01-06 to 2017-02-10) | 6 | +20.8% | +18.8% to +24.7% | 0 | 5 | +3.8% | 6 |
| FY17E $4.60 (2017-02-17 to 2017-10-27) | 37 | +16.2% | +7.7% to +23.5% | 0 | 3 | +1.0% | 34 |
| FY17E $4.55 (2017-11-03 to 2017-12-29) | 9 | +10.3% | +6.5% to +16.9% | 0 | 0 | +1.4% | 9 |
| latest print Q3 2016 (2017-01-06 to 2017-02-10) | 6 | +20.8% | +18.8% to +24.7% | 0 | 5 | +3.8% | 6 |
| latest print Q4 2016 (2017-02-17 to 2017-05-05) | 12 | +18.5% | +17.2% to +20.9% | 0 | 1 | +0.8% | 11 |
| latest print Q1 2017 (2017-05-10 to 2017-07-28) | 12 | +12.9% | +7.7% to +16.2% | 0 | 0 | +1.1% | 12 |
| latest print Q2 2017 (2017-08-04 to 2017-10-27) | 13 | +16.0% | +10.3% to +23.5% | 0 | 2 | +1.0% | 11 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | +10.3% | +6.5% to +16.9% | 0 | 0 | +1.4% | 9 |

- **The 44 RICH dates from 2017-03-03 held on 41**: +6.5% to +23.5%, none over the hurdle, 3 ahead of SPY.
- The 8 FAIR dates of January-February 2017 (+18.5% to +24.7%) beat SPY on 5.
- Over three years (52 dates with one): 0 of 52 cleared, 2 beat SPY; range -0.6% to +43.2%.

## What it suggests (hypotheses only)

- In a range where Duke's total return ran far below a 15%/yr hurdle, the RICH class mostly held (124 of 153) because it asks only for a
  miss of the hurdle and SPY; it failed where the price fell in the second half of 2015 and then rebounded, the window's own low weeks.
- The cheap and fair calls beat SPY on 48 of 55 dates without clearing the hurdle: a regulated utility's two-year returns of +12% to +30%
  sit between the benchmark and a 15%/yr hurdle, so the hurdle half of `call_check_2y` decides little here.
- The usable 2016-2017 ranges changed 17 classes (FAIR rather than RICH from the Q3 2016 print); those dates did beat SPY on 6 of 9 in
  2016 and 5 of 8 in 2017. One utility over four years is no test of the measure-change reading; it would need other tickers and years,
  never this archive.

# DUK 2018-2021 (hindsight)

209 weekly dates from 2018-01-05 to 2021-12-31, Duke Energy Corporation (NYSE: DUK) on every date. Labels and hypotheses only: never feed
them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README section
and firewall result were committed and pushed, on 2026-12-17; the 2008-2017 findings above, `SERIES.md` and the earlier `outcome.json`
files were first opened after that. Every date has its 6-month, 1-, 2- and 3-year horizons (the last ends 2024-12-30). The 15%/yr hurdle
is +32.2% over two years; "Call held" is `call_check_2y` as above. Tables: `python3 retro/generators/duk/findings_tables.py 2018,2019,2020,2021`.

**Across the range:** RICH 164 dates (2-year median +14.3%, 22 over the hurdle, 52 ahead of SPY, call held on 107), FAIR 33 (+22.0%, 4
over the hurdle, 13 ahead of SPY, held on 16), CHEAP 12 (+42.5%, 9 over the hurdle, 8 ahead of SPY, held on 12). Over three years 4 of 209
dates cleared the hurdle and 5 beat SPY. The 2-year scenario landing was BASE on 160 dates and BULL on 49. The 2026 profile copied into each
outcome (`profile_drift`: today DURABLE, risk 1) was first seen there.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 19 | +19.3% | +7.3% to +41.7% | 3 | 6 | +5.7% | 13 |
| class CHEAP, legacy tier WATCHLIST (2018-02-21 to 2018-06-15) | 5 | +27.1% | -4.8% to +45.8% | 2 | 5 | +21.1% | 5 |
| class FAIR, legacy tier WATCHLIST (2018-03-09 to 2018-07-27) | 17 | +13.5% | +7.0% to +34.0% | 1 | 11 | +15.9% | 14 |
| class CHEAP, legacy tier ACCUMULATE (2018-06-08 to 2018-06-08) | 1 | +35.9% | +35.9% to +35.9% | 1 | 1 | +23.1% | 1 |
| class RICH, legacy tier WATCHLIST (2018-08-03 to 2018-10-26) | 10 | +13.0% | +7.4% to +25.8% | 0 | 0 | +9.3% | 9 |
| FY17E $4.55 (2018-01-05 to 2018-02-16) | 7 | +31.6% | +19.3% to +41.7% | 3 | 6 | +17.4% | 1 |
| FY18E $4.70 (2018-02-21 to 2018-10-26) | 36 | +14.0% | -4.8% to +45.8% | 4 | 17 | +13.0% | 32 |
| FY18E $4.75 (2018-11-02 to 2018-12-28) | 9 | +13.6% | +8.8% to +22.7% | 0 | 0 | +0.9% | 9 |
| latest print Q3 2017 (2018-01-05 to 2018-02-16) | 7 | +31.6% | +19.3% to +41.7% | 3 | 6 | +17.4% | 1 |
| latest print Q4 2017 (2018-02-21 to 2018-05-04) | 11 | +17.0% | -4.8% to +45.8% | 3 | 11 | +17.7% | 8 |
| latest print Q1 2018 (2018-05-11 to 2018-07-27) | 12 | +16.3% | +7.0% to +35.9% | 1 | 6 | +16.2% | 12 |
| latest print Q2 2018 (2018-08-03 to 2018-10-26) | 13 | +12.9% | +7.3% to +25.8% | 0 | 0 | +9.0% | 12 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | +13.6% | +8.8% to +22.7% | 0 | 0 | +0.9% | 9 |

- **The CHEAP calls of February-June 2018 held on all 6**: -4.8% to +45.8% over two years, 3 over the hurdle and all 6 ahead of SPY.
- The FAIR dates of March-July 2018 (+7.0% to +34.0%) beat SPY on 11 of 17; the RICH dates held on 22 of 29, failing mostly on the 7 dates of January-February 2018 on FY17E $4.55 (+19.3% to +41.7%, 3 over the hurdle).
- Over three years (52 dates with one): 3 of 52 cleared, 0 beat SPY; range +22.5% to +54.3%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-11-01) | 16 | +14.7% | +9.4% to +21.3% | 0 | 0 | +2.2% | 16 |
| class RICH, legacy tier WATCHLIST (2019-02-15 to 2019-08-02) | 25 | +21.5% | +5.7% to +29.2% | 0 | 0 | +1.4% | 25 |
| class FAIR, legacy tier WATCHLIST (2019-08-07 to 2019-12-27) | 11 | +22.9% | +21.3% to +29.0% | 0 | 0 | +9.0% | 0 |
| FY18E $4.75 (2019-01-04 to 2019-02-08) | 6 | +14.7% | +12.0% to +17.0% | 0 | 0 | +2.5% | 6 |
| FY19E $5.00 (2019-02-15 to 2019-11-01) | 38 | +20.1% | +5.7% to +29.2% | 0 | 0 | +2.1% | 35 |
| FY19E $5.05 (2019-11-08 to 2019-12-27) | 8 | +22.4% | +21.3% to +23.9% | 0 | 0 | +9.6% | 0 |
| latest print Q3 2018 (2019-01-04 to 2019-02-08) | 6 | +14.7% | +12.0% to +17.0% | 0 | 0 | +2.5% | 6 |
| latest print Q4 2018 (2019-02-15 to 2019-05-03) | 12 | +15.5% | +5.7% to +21.5% | 0 | 0 | -2.7% | 12 |
| latest print Q1 2019 (2019-05-10 to 2019-08-02) | 13 | +25.8% | +19.5% to +29.2% | 0 | 0 | +3.7% | 13 |
| latest print Q2 2019 (2019-08-07 to 2019-11-01) | 13 | +16.5% | +9.4% to +29.0% | 0 | 0 | +2.3% | 10 |
| latest print Q3 2019 (2019-11-08 to 2019-12-27) | 8 | +22.4% | +21.3% to +23.9% | 0 | 0 | +9.6% | 0 |

- **Every 2019 date missed the hurdle and lagged SPY**: the 41 RICH dates held on all 41; the 11 FAIR dates from 2019-08-07 (+21.3% to +29.0%) held on none, as FAIR asks a return between the two.
- Over three years (52 dates with one): 0 of 52 cleared, 3 beat SPY; range +5.4% to +47.2%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2020-01-03 to 2020-01-10) | 2 | +24.1% | +23.0% to +24.1% | 0 | 0 | +10.1% | 0 |
| class RICH, legacy tier AVOID (2020-01-17 to 2020-12-31) | 22 | +14.1% | +2.5% to +23.6% | 0 | 5 | +12.8% | 17 |
| class RICH, legacy tier WATCHLIST (2020-03-13 to 2020-09-25) | 17 | +36.3% | +28.6% to +42.7% | 16 | 13 | +23.9% | 0 |
| class CHEAP, legacy tier BUY (2020-03-20 to 2020-03-20) | 1 | +64.9% | +64.9% to +64.9% | 1 | 0 | +48.9% | 1 |
| class CHEAP, legacy tier ACCUMULATE (2020-03-27 to 2020-06-26) | 4 | +45.8% | +42.3% to +58.6% | 4 | 2 | +32.5% | 4 |
| class CHEAP, legacy tier WATCHLIST (2020-05-01 to 2020-05-01) | 1 | +42.7% | +42.7% to +42.7% | 1 | 0 | +25.3% | 1 |
| class FAIR, legacy tier ACCUMULATE (2020-05-13 to 2020-07-10) | 3 | +43.5% | +39.8% to +44.2% | 3 | 2 | +27.9% | 2 |
| class RICH, legacy tier ACCUMULATE (2020-08-21 to 2020-09-04) | 3 | +46.2% | +41.8% to +49.5% | 3 | 3 | +30.1% | 0 |
| FY19E $5.05 (2020-01-03 to 2020-02-07) | 6 | +19.2% | +14.6% to +24.1% | 0 | 0 | +6.5% | 4 |
| FY20E $5.25 (2020-02-14 to 2020-10-30) | 38 | +38.9% | +2.5% to +64.9% | 28 | 20 | +25.3% | 17 |
| FY20E $5.12 (2020-11-06 to 2020-12-31) | 9 | +17.8% | +7.4% to +23.6% | 0 | 5 | +13.9% | 4 |
| latest print Q3 2019 (2020-01-03 to 2020-02-07) | 6 | +19.2% | +14.6% to +24.1% | 0 | 0 | +6.5% | 4 |
| latest print Q4 2019 (2020-02-14 to 2020-05-08) | 13 | +36.3% | +5.0% to +64.9% | 9 | 1 | +18.4% | 9 |
| latest print Q1 2020 (2020-05-13 to 2020-08-07) | 13 | +39.8% | +28.6% to +44.2% | 12 | 12 | +26.7% | 3 |
| latest print Q2 2020 (2020-08-11 to 2020-10-30) | 12 | +37.4% | +2.5% to +49.5% | 7 | 7 | +27.0% | 5 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +17.8% | +7.4% to +23.6% | 0 | 5 | +13.9% | 4 |

- **The 6 CHEAP dates of March-June 2020 held on all 6**: +42.3% to +64.9% over two years, all over the hurdle (2 ahead of SPY, which rebounded harder).
- **The RICH dates of 2020 held on only 17 of 42**: from the COVID low the stock's two-year returns ran +28.6% to +49.5% on the dates from 2020-03-13 to 2020-09-25 (19 over the hurdle); the RICH dates of late 2020 (+2.5% to +23.6%) held.
- Over three years (53 dates with one): 1 of 53 cleared, 2 beat SPY; range +3.1% to +59.5%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 48 | -0.4% | -9.2% to +25.6% | 0 | 21 | -3.2% | 27 |
| class RICH, legacy tier WATCHLIST (2021-02-12 to 2021-03-05) | 4 | +21.5% | +16.7% to +22.5% | 0 | 4 | +17.8% | 0 |
| FY20E $5.12 (2021-01-08 to 2021-02-05) | 5 | +21.5% | +14.5% to +25.6% | 0 | 5 | +13.3% | 0 |
| FY21E $5.15 (2021-02-12 to 2021-10-29) | 38 | -1.8% | -9.2% to +22.5% | 0 | 17 | -1.8% | 21 |
| FY21E $5.22 (2021-11-05 to 2021-12-31) | 9 | +0.2% | -4.6% to +1.9% | 0 | 3 | -6.7% | 6 |
| latest print Q3 2020 (2021-01-08 to 2021-02-05) | 5 | +21.5% | +14.5% to +25.6% | 0 | 5 | +13.3% | 0 |
| latest print Q4 2020 (2021-02-12 to 2021-05-07) | 13 | +10.2% | +4.9% to +22.5% | 0 | 13 | +7.8% | 0 |
| latest print Q1 2021 (2021-05-11 to 2021-07-30) | 12 | -2.3% | -3.8% to +2.5% | 0 | 1 | -1.8% | 11 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | -5.6% | -9.2% to +3.5% | 0 | 3 | -7.1% | 10 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +0.2% | -4.6% to +1.9% | 0 | 3 | -6.7% | 6 |

- **The RICH dates of 2021 held on 27 of 52**: two-year returns of -9.2% to +25.6% (none over the hurdle) beat a falling SPY on 25, so the benchmark half of the call failed from the Q4 2020 print to early 2021.
- Over three years (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +4.2% to +30.3%.

## What it suggests (hypotheses only)

- The CHEAP class was right on all 12 dates, every one at a market low (early 2018, March-June 2020); one utility's 12 dates are no test.
- The RICH class held on 107 of 164: it failed where a broad sell-off made the next two years' rebound large (2020) or where SPY itself fell
  (2021-2023), the benchmark half of `call_check_2y` then deciding the result rather than the valuation.
- Reading the 2017-2020 years at the company's adjusted EPS moved 36-41 classes (the sensitivity), all before August 2020; whether that
  reading helps would need other utilities and years, never this archive.

# DUK 2022-2026 (hindsight)

258 weekly dates from 2022-01-07 to 2026-12-11, Duke Energy Corporation (NYSE: DUK) on every date. Labels and hypotheses only: never feed
them back into the method or the fact sheet. The batch was scored only after its point-in-time build, validation outputs, README section
and firewall result were committed and pushed, on 2026-12-17; the 2008-2021 findings above, `SERIES.md` and the earlier `outcome.json`
files were first opened after that. The outcomes are cut at the data available on 2026-12-17: 154 dates (2022-01-07 to 2024-12-13) have a
two-year horizon, 102 a three-year one, 206 a one-year one and 232 a six-month one; the 2025 and 2026 dates are scored only partly or not at
all. The 15%/yr hurdle is +32.2% over two years; "Call held" is `call_check_2y` as above. Tables: `python3
retro/generators/duk/findings_tables.py 2022,2023,2024`.

**Across the dates with a two-year horizon:** CHEAP 89 dates (2-year median +31.3%, 43 over the hurdle, 14 ahead of SPY, call held on 45),
RICH 59 (+18.9%, 15 over the hurdle, 4 ahead of SPY, held on 41), FAIR 6 (+12.4%, none over the hurdle or ahead of SPY, held on 1). Over three
years 16 of 102 dates cleared the hurdle and none beat SPY. The 2-year scenario landing was BASE on 69 dates, BULL on 47 and BEAR on 38. The
2025 dates (RICH 50, FAIR 2) have one-year horizons only: RICH median +9.6%, 5 of 48 ahead of SPY. The 2026 profile copied into each outcome
(`profile_drift`: today DURABLE, risk 1) was first seen there.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-02-04) | 5 | +0.6% | -0.8% to +2.4% | 0 | 0 | -10.2% | 5 |
| class CHEAP, legacy tier BUY (2022-02-11 to 2022-12-02) | 28 | +14.1% | -5.7% to +44.8% | 5 | 0 | -6.7% | 5 |
| class RICH, legacy tier ACCUMULATE (2022-04-01 to 2022-05-27) | 2 | -3.6% | -7.7% to -3.6% | 0 | 0 | -17.6% | 2 |
| class RICH, legacy tier WATCHLIST (2022-04-08 to 2022-04-22) | 3 | -9.5% | -10.3% to -7.1% | 0 | 0 | -19.1% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2022-04-29 to 2022-08-19) | 2 | +6.7% | -3.0% to +6.7% | 0 | 0 | -14.7% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-05-06 to 2022-05-06) | 1 | -2.5% | -2.5% to -2.5% | 0 | 0 | -16.6% | 0 |
| class RICH, legacy tier BUY (2022-05-10 to 2022-12-30) | 9 | +2.7% | -2.0% to +13.4% | 0 | 0 | -13.3% | 9 |
| class FAIR, legacy tier BUY (2022-12-09 to 2022-12-16) | 2 | +19.6% | +15.2% to +19.6% | 0 | 0 | +4.2% | 0 |
| FY21E $5.22 (2022-01-07 to 2022-02-04) | 5 | +0.6% | -0.8% to +2.4% | 0 | 0 | -10.2% | 5 |
| FY22E $5.45 (2022-02-11 to 2022-10-28) | 38 | +2.7% | -10.3% to +44.8% | 5 | 0 | -11.7% | 17 |
| FY22E $5.25 (2022-11-04 to 2022-12-30) | 9 | +23.7% | +12.5% to +28.9% | 0 | 0 | +4.2% | 2 |
| latest print Q3 2021 (2022-01-07 to 2022-02-04) | 5 | +0.6% | -0.8% to +2.4% | 0 | 0 | -10.2% | 5 |
| latest print Q4 2021 (2022-02-11 to 2022-05-06) | 13 | -3.0% | -10.3% to +0.6% | 0 | 0 | -14.8% | 4 |
| latest print Q1 2022 (2022-05-10 to 2022-07-29) | 12 | +2.7% | -3.6% to +11.3% | 0 | 0 | -12.9% | 8 |
| latest print Q2 2022 (2022-08-05 to 2022-10-28) | 13 | +18.6% | +6.7% to +44.8% | 5 | 0 | -7.2% | 5 |
| latest print Q3 2022 (2022-11-04 to 2022-12-30) | 9 | +23.7% | +12.5% to +28.9% | 0 | 0 | +4.2% | 2 |
- **No date of 2022 beat SPY over two years** (excess -48.5% to -1.2%): the RICH calls of January and spring 2022 held, the CHEAP calls from the Q4 2021 print to December 2022 cleared the hurdle on 5 of 28 (the autumn 2022 low), and the two FAIR dates of December did best (+15-20%).
- Over three years (52 dates with one): 3 of 52 cleared, 0 beat SPY; range +11.1% to +61.5%; the worst drawdown within two years -19% to -26%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2023-01-06 to 2023-12-29) | 22 | +39.2% | +8.9% to +57.7% | 12 | 1 | +24.8% | 10 |
| class CHEAP, legacy tier BUY (2023-02-10 to 2023-12-01) | 30 | +35.2% | +20.5% to +48.7% | 22 | 3 | +23.2% | 24 |
| FY22E $5.25 (2023-01-06 to 2023-02-03) | 5 | +15.4% | +8.9% to +20.7% | 0 | 0 | +3.6% | 5 |
| FY23E $5.65 (2023-02-10 to 2023-10-27) | 38 | +36.5% | +20.5% to +57.7% | 29 | 4 | +23.4% | 20 |
| FY23E $5.60 (2023-11-03 to 2023-12-29) | 9 | +39.4% | +28.7% to +48.7% | 5 | 0 | +27.8% | 9 |
| latest print Q3 2022 (2023-01-06 to 2023-02-03) | 5 | +15.4% | +8.9% to +20.7% | 0 | 0 | +3.6% | 5 |
| latest print Q4 2022 (2023-02-10 to 2023-05-05) | 13 | +30.6% | +20.5% to +36.5% | 5 | 2 | +12.8% | 7 |
| latest print Q1 2023 (2023-05-10 to 2023-08-04) | 13 | +35.7% | +29.7% to +48.1% | 12 | 1 | +23.7% | 13 |
| latest print Q2 2023 (2023-08-09 to 2023-10-27) | 12 | +48.6% | +37.3% to +57.7% | 12 | 1 | +32.0% | 0 |
| latest print Q3 2023 (2023-11-03 to 2023-12-29) | 9 | +39.4% | +28.7% to +48.7% | 5 | 0 | +27.8% | 9 |
- **2023 was the range's best year for the stock** (two-year returns +8.9% to +57.7%): the CHEAP dates cleared the hurdle on 22 of 30 and the RICH dates on 12 of 22, yet only 4 dates beat SPY.
- Over three years (50 dates with one): 13 cleared, 0 beat SPY; range +23.7% to +60.3%.

## 2024 (50 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2024-01-05 to 2024-02-02) | 5 | +32.6% | +27.0% to +33.5% | 3 | 0 | +24.4% | 2 |
| class CHEAP, legacy tier BUY (2024-02-09 to 2024-08-23) | 26 | +37.3% | +14.2% to +53.3% | 16 | 11 | +23.6% | 16 |
| class FAIR, legacy tier BUY (2024-07-26 to 2024-07-26) | 1 | +28.6% | +28.6% to +28.6% | 0 | 0 | +15.0% | 1 |
| class RICH, legacy tier WATCHLIST (2024-08-02 to 2024-11-22) | 6 | +17.5% | +7.6% to +20.6% | 0 | 1 | +7.8% | 5 |
| class CHEAP, legacy tier ACCUMULATE (2024-08-07 to 2024-11-01) | 3 | +17.4% | +13.0% to +20.6% | 0 | 0 | +9.5% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-09-06 to 2024-12-13) | 6 | +22.7% | +5.1% to +25.5% | 0 | 2 | +10.2% | 4 |
| class FAIR, legacy tier ACCUMULATE (2024-10-04 to 2024-10-11) | 2 | +9.6% | +7.5% to +9.6% | 0 | 0 | +8.6% | 0 |
| class RICH, legacy tier AVOID (2024-11-29 to 2024-11-29) | 1 | +20.0% | +20.0% to +20.0% | 0 | 0 | +5.8% | 1 |
| FY23E $5.60 (2024-01-05 to 2024-02-02) | 5 | +32.6% | +27.0% to +33.5% | 3 | 0 | +24.4% | 2 |
| FY24E $5.97 (2024-02-09 to 2024-12-13) | 45 | +26.6% | +5.1% to +53.3% | 16 | 14 | +17.6% | 27 |
| latest print Q3 2023 (2024-01-05 to 2024-02-02) | 5 | +32.6% | +27.0% to +33.5% | 3 | 0 | +24.4% | 2 |
| latest print Q4 2023 (2024-02-09 to 2024-05-03) | 13 | +46.6% | +36.6% to +53.3% | 13 | 10 | +27.9% | 13 |
| latest print Q1 2024 (2024-05-08 to 2024-08-02) | 13 | +29.3% | +17.5% to +37.3% | 3 | 1 | +19.6% | 5 |
| latest print Q2 2024 (2024-08-07 to 2024-11-01) | 13 | +10.4% | +5.1% to +20.6% | 0 | 0 | +8.3% | 6 |
| latest print Q3 2024 (2024-11-08 to 2024-12-13) | 6 | +22.7% | +20.0% to +25.5% | 0 | 3 | +10.2% | 3 |
- **The CHEAP dates of February to August 2024 were the range's one spell ahead of SPY** (11 of 26 beat it, 16 over the hurdle; the Q4 2023 print's 13 dates +36.6% to +53.3%); the RICH dates from August 2024 returned +5% to +26% and held on 10 of 13.
- No 2024 date has a three-year horizon yet; the 2 dates after 2024-12-13 have no two-year one.
no 2-year horizon yet: 2 ['2024-12-20'] ['2024-12-27']

## What it suggests (hypotheses only)

- The CHEAP class returned more than the RICH class (+31% against +19% over two years) and cleared the hurdle twice as often, but it beat
  SPY on only 14 of 89 dates: in a strong market the regulated utility's two-year return rarely matched the index whatever the class.
- The RICH class held on 41 of 59, mostly on the benchmark half of `call_check_2y`: its two-year returns ran from -10% (spring 2022) to
  +58% (2023), so outside 2022 "RICH" here meant "behind SPY", not "losing money".
- The guided EPS anchored every date (the adjusted ranges' midpoints), and the classes moved mainly with the price against an 18-19x window
  median; reading the years at GAAP moved 97 classes (the sensitivity), so whether the adjusted reading helps would need other utilities and
  years, never this archive.
