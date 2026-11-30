# WFC 2008-2009: hindsight findings

**HINDSIGHT.** Everything here is computed from `outcome.json` (labels: what the stock did after each date). These are hypotheses
for the live model, never inputs: nothing below may feed `retro/facts/WFC.json`, `retro/build_wfc.py`, the engine or any rule
(retro/README.md, "The one rule"). The models, validation outputs, README section and firewall result were committed and pushed before
any outcome was computed. Tables: `python3 retro/generators/wfc/findings_tables.py 2008,2009`. The 2-year hurdle is 15%/yr (+32.2%).

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY | Median m12-24 avg price |
|---|---|---|---|---|---|---|
| 2008, CHEAP and BUY | 49 | +5.9% | -23.2% to +29.5% | 0 | 34 | -5.5% |
| 2008, FAIR or CHEAP and ACCUMULATE (2008-09-19, 2008-09-26) | 2 | -30.5% | -32.2% to -28.8% | 0 | 0 | -26.6% |
| 2008, RICH and BUY (2008-10-16, 2008-10-31) | 2 | -24.1% | -27.6% to -20.6% | 0 | 0 | -17.7% |
| 2009, CHEAP and BUY (2009-01-09 to 2009-01-23) | 3 | +79.0% | +28.0% to +109.2% | 2 | 2 | +51.6% |
| 2009, RICH and AVOID (2009-01-29 to 2009-04-17) | 12 | +116.8% | +49.9% to +275.3% | 12 | 11 | +86.4% |
| 2009, FAIR, BUY or ACCUMULATE (2009-04-23 on) | 28 | +4.9% | -13.8% to +50.8% | 2 | 0 | +7.5% |
| 2009, RICH and ACCUMULATE (2009-05-08 on) | 9 | -10.2% | -14.2% to +12.5% | 0 | 0 | +2.2% |

## What stands out (hypotheses)

1. **The worst calls of the series are the 12 RICH/AVOID dates from the Q4 2008 print to the Q1 2009 print.** Every one cleared the
   hurdle (+50% to +275% in two years, the March 2009 low included). They rest on FY2008's GAAP $0.70 as the anchor: a year depressed by
   the credit reserve build sits as the current-year EPS, so the trough price reads as 12-29x and BEAR (FY07 to FY08, -70.6%/yr)
   dominates. The batch's largest judgement call (FY2008 kept, the reserve build read as a recurring credit cost) is the one that
   produced them: read as distorted, 49 classes move, 21 of them RICH to CHEAP. Hypothesis for the live model: for a bank, a year whose
   provision is mostly reserve build is a poor anchor; test on other banks and other credit cycles before any change, and never by
   re-reading this batch.
2. **CHEAP in 2008 was early, not wrong in relative terms, and wrong in absolute terms.** 0 of 49 CHEAP/BUY dates cleared the hurdle and
   every one went through a 73-80% drawdown, yet 34 beat SPY. The "under the EPP floor" signal (22 of 56 dates to 2009-01-23) did not
   mark a floor: the price fell a further 60-70% from late 2008. A trough multiple taken from a calm decade does not bound a bank in a
   credit crisis (hypothesis).
3. **BASE inflated by an acquisition did not mean much.** From the Q1 2009 print BASE was +97-117%/yr on Wachovia's revenue; the 37 dates
   after it returned a median +3% over two years, none beat SPY, 2 cleared the hurdle. The class there moved between FAIR and RICH with
   the price, and RICH (median -10.2%) did a little worse than FAIR (+4.9%).
4. **The three CHEAP dates of January 2009** (on the stale FY07 $2.38, before the delayed Q4 2008 release) did well (+28% to +109%), but
   for a reason the model did not see: they priced the trough, not FY2007's earnings.
5. **Scenario landing:** BEAR 50, BASE 43, XBULL 12 (the XBULL landings are the RICH/AVOID dates of early 2009). The profile drift
   field shows today's reading as CYCLICAL against DURABLE then (label only).

## Not concluded

One stock over two years mostly tests "buy lower" (retro/README.md, "Scoring a single stock"). Nothing here is evidence for or against the
bank signal set as a whole; testing it needs the other banks on the same dates.

# WFC 2010-2013: hindsight findings

**HINDSIGHT.** Computed from `outcome.json` after the 2010-2013 models, validation outputs, README section ("WFC 2010-2013") and
firewall result were committed and pushed. Hypotheses for the live model, never inputs: nothing here may feed `retro/facts/WFC.json`,
`retro/build_wfc.py`, the engine or any rule. Tables: `python3 retro/generators/wfc/findings_tables.py 2010,2011,2012,2013`. The
2-year hurdle is 15%/yr (+32.2%). Every date has its full 2- and 3-year horizon.

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY | Median 2-yr excess |
|---|---|---|---|---|---|---|
| CHEAP, all | 62 | +58.6% | +4.4% to +97.8% | 49 | 49 | +17.6pp |
| FAIR, all | 5 | +63.5% | +2.6% to +72.2% | 3 | 3 | +18.9pp |
| RICH, all | 142 | +39.0% | +0.8% to +74.2% | 93 | 109 | +10.6pp |
| 2010, CHEAP and BUY on the Q4 2009 print (2010-01-21 to 2010-04-16) | 13 | +11.5% | +4.4% to +16.3% | 0 | 0 | |
| 2010, RICH and AVOID (2010-04-22 on) | 37 | +26.0% | +0.8% to +48.8% | 14 | 18 | |
| 2011, CHEAP and WATCHLIST (under the 12x floor, 2011-06-10 to 2011-12-16) | 18 | +79.3% | +63.4% to +97.8% | 18 | 18 | |
| 2011, RICH and AVOID | 31 | +33.8% | +9.1% to +72.5% | 16 | 17 | |
| 2012, CHEAP | 13 | +60.1% to +64.5% (two tiers) | +51.3% to +75.8% | 13 | 13 | |
| 2012, RICH and AVOID | 39 | +57.7% | +46.4% to +74.2% | 39 | 39 | |
| 2013, CHEAP | 18 | +53.1% to +57.2% (two tiers) | +51.3% to +64.8% | 18 | 18 | |
| 2013, RICH and AVOID | 35 | +34.2% | +25.5% to +63.7% | 24 | 35 | |

## What stands out (hypotheses)

1. **The ordering held, the level did not.** CHEAP beat RICH in every year (median +58.6% against +39.0%, excess +17.6pp against
   +10.6pp), but RICH was wrong in absolute terms: 93 of its 142 dates cleared the hurdle, all 39 of 2012. RICH here is not "expensive
   against its history" (the price sat at 12-19x against a 14-15x median) but "a negative BASE": revenue shrank in most quarters of
   2010-2011 while the provision fell and the pre-tax margin widened, and method r2's BASE reads only revenue growth. Hypothesis: for a
   bank coming out of a credit cycle, revenue growth alone understates earnings growth; the falling credit cost is in the signals but not
   in BASE. Test on other banks and other cycles before any change.
2. **The worst CHEAP group is again the one on an acquisition's growth.** The 13 CHEAP/BUY dates on the Q4 2009 print rested on
   +139.5% revenue growth against a quarter without Wachovia; none cleared the hurdle or beat SPY (median +11.5%). With the 2009 finding
   (BASE +97-117% on Wachovia, median +3%), this is the second batch where a growth rate inflated by an acquisition gave a poor call
   (hypothesis: growth across an acquisition boundary is not organic growth; the rule "as published" is the cause).
3. **The 12x EPP floor marked good entries in 2011-2013.** Every CHEAP date of 2011-2013 (49, the price at or under 12x the last full
   year) cleared the hurdle; the 2011 ones returned +63% to +98%. In 2008 the same floor did not hold (the 2008-2009 findings). One
   stock, one up-cycle: the floor worked when earnings were rising, not when they were falling (hypothesis).
4. **Scenario landing:** BULL 190, BEAR 13, BASE 6 of 209; the BEAR landings are the Q4 2009 CHEAP dates. BEAR (FY07 to FY08, -70.6%/yr)
   never came close after 2009. The profile drift field shows today's reading as CYCLICAL against DURABLE then (label only, as in
   2008-2009).

## Not concluded

One stock over an up-cycle mostly rewards owning it; nothing here tests the bank signal set, which needs the other banks on the same
dates. The largest encoding call (FY2008 kept, 93 classes) would have made most RICH dates CHEAP; that it would have "helped" is
hindsight and is not a reason to re-read FY2008.

# WFC 2014-2017: hindsight findings

**HINDSIGHT.** Computed from `outcome.json` after the 2014-2017 models, validation outputs, README section ("WFC 2014-2017") and
firewall result were committed and pushed. Hypotheses for the live model, never inputs: nothing here may feed `retro/facts/WFC.json`,
`retro/build_wfc.py`, the engine or any rule. Tables: `python3 retro/generators/wfc/findings_tables.py 2014,2015,2016,2017`. The
2-year hurdle is 15%/yr (+32.2%). Every date has its full 2- and 3-year horizon.

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY | Median 2-yr excess |
|---|---|---|---|---|---|---|
| RICH, all (AVOID) | 200 | +3.7% | -13.7% to +38.3% | 3 | 8 | -19.1pp |
| FAIR, all (AVOID; 2016-06-24, 2016-09-16 to 2016-11-04) | 8 | +25.3% | +23.6% to +27.4% | 0 | 0 | -12.8pp |
| 2014, RICH | 51 | +3.7% | -10.2% to +17.0% | 0 | 8 | |
| 2015, RICH | 53 | +6.0% | -3.3% to +18.9% | 0 | 0 | |
| 2016, RICH | 44 | +21.6% | -13.7% to +38.3% | 3 | 0 | |
| 2017, RICH | 52 | -5.3% | -10.5% to +7.2% | 0 | 0 | |

## What stands out (hypotheses)

1. **The AVOID call held on every date.** No date cleared the hurdle but the three of 2016-01-15 to 2016-01-29 (+34% to +38%); WFC beat
   SPY over two years on only 8 of 208 dates (all early 2014), with a median excess of -19pp. After 2010-2013, where RICH was wrong in
   absolute terms, here RICH was right: revenue was flat to falling (BASE -6% to +4%/yr), and the stock did about as little.
2. **The FAIR dates were the best entries, but not good enough.** The 8 FAIR dates of mid- and late 2016 (10.7-11.2x, the lows of the
   window) returned +24% to +27%, the best group, yet none cleared 15%/yr or beat SPY. The EPP floor marked relative value, not an
   absolute buy, in a period when earnings did not grow (compare 2011-2013's rising earnings, where every date under the floor cleared).
3. **The 2016-2017 events landed after the window's anchors.** The sales practices settlement (September 2016) came after the FAIR
   dates' lows; the 2017 dates, all RICH, returned -5% over two years. Nothing in the signals of 2016 (the expense gap at +4.9pp, the
   pre-tax margin falling) separated those dates from earlier ones; the class rested on BASE and the floor, as before.
4. **Scenario landing:** BASE 189, BULL 19 of 208; BEAR (FY07 to FY08, -70.6%/yr) never came close. The profile drift field shows
   today's reading as CYCLICAL against DURABLE then (label only, as in 2008-2013).

## Not concluded

One stock over a flat period; the ENERGY_TRANSITION reading (a lender secured by reserves read as out of scope) is not tested by these
outcomes, as the oil and gas losses reached the signals as credit costs either way. The largest encoding call (FY2008 kept, 60 classes)
would have made 24 RICH dates CHEAP; whether that "helped" is hindsight and no reason to re-read FY2008.

# WFC 2018-2021: hindsight findings

**HINDSIGHT.** Computed from `outcome.json` after the 2018-2021 models, validation outputs, README section ("WFC 2018-2021") and
firewall result were committed and pushed. Hypotheses for the live model, never inputs: nothing here may feed `retro/facts/WFC.json`,
`retro/build_wfc.py`, the engine or any rule. Tables: `python3 retro/generators/wfc/findings_tables.py 2018,2019,2020,2021`. The
2-year hurdle is 15%/yr (+32.2%). Every date has its full 2- and 3-year horizon.

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY | Median 2-yr excess |
|---|---|---|---|---|---|---|
| CHEAP, all | 147 | +0.1% | -52.7% to +123.1% | 51 | 52 | -13.2pp |
| FAIR, all | 19 | -15.7% | -50.8% to +9.9% | 0 | 2 | -17.4pp |
| RICH, all | 43 | -6.9% | -52.5% to +34.5% | 1 | 1 | -40.1pp |
| 2018, CHEAP / FAIR / RICH | 29 / 9 / 14 | -43.5% / -46.8% / -22.1% | | 0 | 0 | |
| 2019, CHEAP / RICH | 41 / 11 | -2.0% / -3.9% | | 0 | 0 | |
| 2020, CHEAP / RICH | 44 / 9 | +77.5% / +19.9% | | 44 / 1 | 41 / 0 | |
| 2021, CHEAP / FAIR / RICH | 33 / 10 / 9 | -0.6% / -7.5% / -10.7% | | 7 / 0 / 0 | 11 / 2 / 1 | |

## What stands out (hypotheses)

1. **CHEAP was right once, in the crash.** The 44 CHEAP dates from 2020-03-06 (5.7-7.9x FY19's $4.05, the bottom of the window) all
   cleared the hurdle (median +77.5%, 41 beat SPY). The 70 CHEAP dates of 2018-2019 at 10-12x, just under the 12x floor, lost
   (2018 median -43.5%, through the 2020 crash; 2019 -2.0%): the EPP floor marked relative value while earnings and revenue were flat
   to falling, as in 2014-2017.
2. **The FY2020 exclusion did not help.** It kept FY19's $4.05 as the anchor through 2021, so 33 dates of 2021 were CHEAP and 10 FAIR;
   their median 2-year return was about 0% to -8% and only 7 cleared. Kept at GAAP $0.41 (sensitivity: 42 classes to RICH), most of 2021
   would have been RICH, which would have scored better from April 2021 on. The call was made on the AAPL test before any outcome; this
   is no reason to re-read it, and it is the opposite of what a hindsight-tuned choice would have made.
3. **RICH dates mostly held (median -6.9%, one cleared)** but were few and scattered (early 2018 at 15x, late 2019, early 2020 before
   the crash, late 2021).
4. **The signals' 2020 swings** (credit cost past BEAR in Q1-Q2 2020, nonperforming assets worse than BASE by Q4 2020) did not move the
   class off CHEAP: the price was far under the floor.

## Not concluded

One stock across a crash and a recovery, with a regulatory asset cap throughout. The CRYPTO watch-list entry is text only and is not
tested. Whether a bank's reserve builds should ever be read as one-offs (the 2008 call, still standing) is not answered by these dates.

# WFC 2022-2026: hindsight findings

**HINDSIGHT.** Computed from `outcome.json` after the 2022-2026 models, validation outputs, README section ("WFC 2022-2026") and
firewall result were committed and pushed. Hypotheses for the live model, never inputs: nothing here may feed `retro/facts/WFC.json`,
`retro/build_wfc.py`, the engine or any rule. Tables: `python3 retro/generators/wfc/findings_tables.py 2022,2023,2024,2025,2026`. The
2-year hurdle is 15%/yr (+32.2%). Only the 152 dates to 2024-11-29 have their 2-year horizon; 52 dates of 2025 have a 1-year horizon
at most (48 of them), and the 48 of 2026 none.

## The calls

| Group | Dates | Median 2-yr total return | Range | Cleared hurdle | Beat SPY | Median 2-yr excess |
|---|---|---|---|---|---|---|
| CHEAP, to 2024-11-29 | 54 | +51.0% | -14.2% to +114.8% | 40 | 36 | +10.2pp |
| FAIR, to 2024-11-29 | 20 | +88.5% | +43.2% to +99.5% | 20 | 19 | +44.9pp |
| RICH, to 2024-11-29 | 78 | +54.0% | -4.5% to +132.5% | 66 | 56 | +16.5pp |
| 2022, CHEAP / RICH / FAIR | 41 / 10 / 1 | +43.1% / +30.4% (9 BUY) / +43.2% | | 27 / 4 / 1 | 23 / 1 / 0 | |
| 2023, RICH / FAIR / CHEAP | 26 / 16 / 10 | +96.8% / +88.6% / about +105% | | all 52 | all 52 | |
| 2024, RICH / CHEAP / FAIR (to 2024-11-29) | 42 / 3 / 3 | +46.9% / +103.7% / +81.3% | | 36 / 3 / 3 | 29 / 3 / 3 | |
| 2025, RICH (1-year horizon, 48 dates) | 52 | 1-yr median +10.0% | -3.1% to +39.6% | | 9 of 48 | |

## What stands out (hypotheses)

1. **RICH was wrong for two years.** From the Q4 2022 print BEAR is FY21 to FY22 (-36.6%/yr, then -35.6% revised), and with the
   last full year's EPS as the anchor the stock was RICH or FAIR on most dates of 2023-2024 while it roughly doubled (2023's 26 RICH
   dates: median +96.8% over two years, all cleared). The worst year of the decade was set by FY2021's reserve releases (an EPS lifted by
   the provision) against FY2022's listed accruals (about $(1.32) a share kept in, under half the year): both read before any outcome as
   recurring credit cost and as under the one-off test. A hypothesis, not a rule change: BEAR on one adjacent pair of years made a
   bank's credit-cycle swing the bear case; the 2008-2021 batches did not test whether BEAR should look past a release-then-charge pair.
2. **CHEAP in 2022 cleared on the second year.** The 41 CHEAP dates of 2022 (FY21's $4.95 under the window's median) lost over one year
   (median -7.4%, 2 beat SPY) and gained over two (median +43.1%, 27 cleared). The 13 dates on the Q4 2021 print's +12.8% BASE (the
   CTS and WFAM gains) did worst (+4.2%, none cleared).
3. **The FY2020 gap mattered little here** (36 classes at GAAP, mostly 2022 CHEAP to FAIR); its days only widen the window.
4. **2025's RICH calls** (11.4-17.7x the last full year, 52 dates) have a 1-year median of +10.0% with 9 of 48 beating SPY: too early
   to score.

## Not concluded

One bank through a rate cycle and the end of its asset cap (2025-06-03), which no rule reads. The 2-year horizons of 2025-2026 have not
ended. The CRYPTO watch-list entry is text only and is not tested; GENAI is read as out of scope by its registered scope, as for JPM.
Whether BEAR should use more than one year-on-year change is a method question for every ticker, not WFC's alone.
