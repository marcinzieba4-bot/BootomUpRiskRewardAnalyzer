# AMGN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 AMGN weekly dates from 2008-01-04 to 2009-12-31, all Amgen Inc. (Nasdaq: AMGN). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time
build, checks, README section and firewall result were committed and pushed (41eadeb, 7581eae, 0002efb); the outcomes were computed on
2026-12-01, with the price caches checked to parse before and after the serial outcome run. Every date has its 6-month, 1-, 2- and
3-year horizons (the last ends 2012-12-31). Amgen paid no dividend until 2011, so the 2-year returns are price only; the 3-year
horizons of late-2008 and 2009 dates include the first quarterly dividends. No split falls in any horizon. Medians take the upper
middle value (`statistics.median_high`). The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear
the hurdle or beat the benchmark (SPY). Every date was CHEAP and BUY, so the table tests that one call against the calendar.

| Group | Dates | Median 1-yr | Median 2-yr total return | 2-yr range | Cleared hurdle | Beat SPY (2 yr) | Median m12-24 avg price | Median 3-yr | Call held |
|---|---|---|---|---|---|---|---|---|---|
| 2008 H1 | 26 | +15.3% | +24.4% | +15.7% to +49.6% | 7 | 26 | +29.6% | +27.0% | 26 of 26 |
| 2008 H2 | 27 | -0.7% | -5.7% | -18.2% to +16.1% | 0 | 4 | -3.9% | -0.3% | 4 of 27 |
| 2009 H1 | 25 | +7.3% | +8.9% | -7.8% to +25.6% | 0 | 0 | +9.4% | +39.6% | 0 of 25 |
| 2009 H2 | 27 | -5.5% | -4.8% | -17.8% to +14.5% | 0 | 0 | -5.3% | +46.5% | 0 of 27 |
| 2008 | 53 | +11.2% | +15.7% | -18.2% to +49.6% | 7 | 30 | +14.0% | +13.0% | 30 of 53 |
| 2009 | 52 | +0.4% | +4.4% | -17.8% to +25.6% | 0 | 0 | -0.0% | +42.0% | 0 of 52 |
| All | 105 | +2.9% | +4.8% | -18.2% to +49.6% | 7 | 30 | +3.5% | +30.1% | 30 of 105 |

What the labels suggest (hypotheses only):
- **The call held where the entry was low, not where the multiple was low.** The CHEAP read was the same on every date (10.5-17.3x the
  GAAP guide against a 25-29x window median), but it held on all 26 dates of 2008 H1 (entries at $40-47, the 2008 lows) and on 4 of 79
  afterwards. The 2-year price landed near the starting level on most dates: the multiple stayed low; it did not revert to the
  2003-2007 median. Every date's 2-year landing is in the BEAR scenario band (`scenario_landing_2y`), which says the window's
  post-Immunex growth multiples were not a guide to the next decade's.
- **The window of a growth company's own past may be the wrong anchor once growth stops.** The window here holds only 2003-2007 (2002
  excluded with the years before it); the ten-year alternative moved no class point in time, so the result is not about that call.
  Test on other ex-growth large caps whether a CHEAP call against its own boom-era multiple needs a growth signal above BEAR to hold.
- **Beating SPY is a 2008 artefact.** 30 of the 53 2008 dates beat SPY through the crash; none of the 2009 dates did, as the market
  rebounded and AMGN stayed flat.
- **The 3-year returns of 2009 (+42% median) came after the 2-year horizon**, in 2011-2012: a patient holder was paid, a two-year test
  says no. This is one stock and one regime; it says nothing about stock selection on its own.

## AMGN 2010-2013 (209 dates): HINDSIGHT — hypotheses, never inputs

Written after the 2010-2013 build, validation outputs, README section ("AMGN 2010-2013") and firewall result were committed and
pushed, from `outcome.json` (`retro/generators/amgn/findings_tables_1013.py`). Nothing here may feed a fact sheet, a builder or a rule.
Horizons run to 2015-12-31, so every date has a full two-year horizon.

| Class | Dates | Median 2-yr total return | Call held (2 yr) | Cleared the 15%/yr hurdle | Beat SPY | Median return to the months 12-24 average price |
|---|---|---|---|---|---|---|
| CHEAP | 203 | +66.2% | 189 | 179 | 189 | +44.3% |
| FAIR | 6 | +47.5% | 3 | 6 | 6 | +34.4% |
| all | 209 | +65.3% | 192 | 185 | 195 | +43.7% |

By year: 2010 +45.5% median (38 of 52 held), 2011 +93.7% (52 of 52), 2012 +75.2% (52 of 52), 2013 +55.0% (50 of 53). Legacy tier
BUY on all 209. The scenario landing was BASE on 180 dates and BEAR on 29. The lowest two-year return was +10.6% (2010-04-16), the
highest +122.3% (2011-08-12, the series' cheapest multiple, 10.7x FY11E).

- **The 14 misses are January-April 2010** (CHEAP on the FY2009E and FY2010E guides): AMGN returned +10.6% to +23.9% over two years
  while SPY returned +15.7% to +30.7%; the stock stayed flat through mid-2011 while the market rose. Every CHEAP call from 2010-04-23
  to 2013-12-31 held.
- **The 6 FAIR dates of 2013 all returned +33% to +51%** and all beat SPY; three of them "missed" upward (FAIR expects no clearing).
  FAIR appeared only as the 2003-2007 boom years left the ten-year window and the median fell toward the price.

Hypotheses (for the owner to test across tickers, never to fold back):
1. **The own-history anchor finally paid.** The same rule that said CHEAP through the flat 2008-2010 stretch kept saying it through
   2011-2013 at 10.7-17.5x the GAAP guide against a 15-25x window median, and the re-rating came in 2011-2013. Read with the 2008-2009
   section: a CHEAP call against an ex-growth company's boom-era multiple can be early by two to three years; a two-year test scores it
   a miss, a longer one a hit.
2. **The frozen growth signals did not stop a good call.** U.S. and total revenue growth sat at or near BEAR in 2010-2011 against the
   1997-2006 thresholds, yet the price against the window decided the class; at BEAR every signal would have turned 31 dates of
   2012-2013 RICH, all of which returned well over the hurdle. A growth decade's rule-T bands may be too strict for a mature company.
3. **The GAAP guide with one-offs in was harmless here.** The Q3 2011 GAAP range with the legal settlement reserve ($3.89-4.05) made the
   anchor lower and the class still CHEAP; the adjusted or derived alternatives move at most 6 classes, all in 2013.

One stock, one regime (a mature biotech re-rated by buybacks, dividends from 2011 and new products): it says nothing about stock
selection on its own.
