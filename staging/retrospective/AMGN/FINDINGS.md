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

## AMGN 2014-2017 (209 dates): HINDSIGHT — hypotheses, never inputs

Written after the 2014-2017 build, validation outputs, README section ("AMGN 2014-2017") and firewall result were committed and
pushed, from `outcome.json` (`retro/generators/amgn/findings_tables_1417.py`). Nothing here may feed a fact sheet, a builder or a rule.
Horizons run to 2019-12-31, so every date has a full two-year horizon.

| Class | Dates | Median 2-yr total return | Call held (2 yr) | Cleared the 15%/yr hurdle | Beat SPY | Median return to the months 12-24 average price |
|---|---|---|---|---|---|---|
| CHEAP | 22 | +35.8% | 17 | 16 | 13 | +26.5% |
| FAIR | 55 | +25.6% | 32 | 11 | 19 | +16.5% |
| RICH | 132 | +15.8% | 91 | 23 | 41 | +5.7% |
| all | 209 | +22.0% | 140 | 50 | 73 | +11.0% |

By year: 2014 +28.9% median (18 of 52 held), 2015 +13.1% (50 of 53), 2016 +25.9% (41 of 52), 2017 +17.3% (31 of 52). By current-year
anchor: FY2014E +27.6%, FY2015E +14.4%, FY2016E +26.4%, FY2017E +16.9%. Legacy tiers BUY 27, ACCUMULATE 64, WATCHLIST 55, AVOID 63. The
scenario landing was BASE on 169 dates and BULL on 40, never BEAR. The lowest two-year return was -9.9% (2014-12-05), the highest +51.5%
(2016-12-02, a CHEAP date after the Q3 2016 print); the median maximum drawdown inside two years was -23.0%.

- **The classes ranked in order:** CHEAP +35.8%, FAIR +25.6%, RICH +15.8% median; return to the months 12-24 average price +26.5%,
  +16.5%, +5.7%. Only CHEAP cleared the 15%/yr hurdle on most dates (16 of 22).
- **RICH was right in level more than in sign.** The 132 RICH dates still made +15.8% (only 23 cleared the hurdle, 41 beat SPY); the
  91 "held" are mostly the 2015 dates (50 of 53 held), bought at 17-20x the GAAP guide against a 15.4-15.7x median, which went sideways
  for two years while SPY rose. The 41 RICH misses are 26 of 2014 (2014-04-24 to 2014-10-17, RICH on the GAAP guides of the Q1-Q3 2014
  prints, then +27% to +49% over two years), 13 of 2017 and 2 of 2015.
- **FAIR** dates returned +13% to +40%; FAIR expects neither clearing nor shortfall, and 11 of 55 cleared the hurdle.

Hypotheses (for the owner to test across tickers, never to fold back):
1. **On a slow-growing compounder, the own-history median works as a level, not a timer.** With the window's median near 15x and the
   price oscillating around it, CHEAP/FAIR/RICH sorted the two-year returns in order, but every class made money (Amgen's EPS grew
   from $6.64 to $10.24 under the GAAP guides); the class says "how much", not "whether".
2. **GAAP guides with one-off charges make the stock look rich right when the charge lands.** The Q1 and Q2 2014 prints cut the GAAP
   FY2014E to $6.65-6.95 and $6.38-6.67 (the Q2 2014 restructuring among the charges) while the adjusted guide rose to $8.20-8.40; 26
   of the 41 RICH misses are those 2014 dates. The adjusted-guide reading moves
   158 classes (README), mostly toward CHEAP: test whether "GAAP guide minus listed restructuring only" (not the recurring amortization)
   would have sorted better, as a new method version, never as a patch.
3. **Read with the 2008-2013 sections** (a series built in separate sessions): the same frozen rules gave CHEAP through 2013 and a mix
   after the re-rating; the transition happened through the window's median falling as the 2003-2007 years left it, not through any
   change in the rules.

## AMGN 2018-2021 (209 dates): HINDSIGHT — hypotheses, never inputs

Written after the 2018-2021 build, validation outputs, README section ("AMGN 2018-2021") and firewall result were committed and
pushed, from `outcome.json` (`retro/generators/amgn/findings_tables_1821.py`). Nothing here may feed a fact sheet, a builder or a rule.
Horizons run to 2023-12-31, so every date has a full two-year horizon.

| Class | Dates | Median 2-yr total return | Call held (2 yr) | Cleared the 15%/yr hurdle | Beat SPY | Median return to the months 12-24 average price |
|---|---|---|---|---|---|---|
| FAIR | 1 | +44.2% | 0 | 1 | 1 | +22.7% |
| RICH | 208 | +22.0% | 97 | 62 | 88 | +11.0% |
| all | 209 | +22.2% | 97 | 63 | 89 | +11.1% |

By year: 2018 +28.9% median (11 of 52 held), 2019 +30.0% (27 of 52), 2020 +11.6% (40 of 53), 2021 +10.5% (19 of 52). By current-year
anchor: FY2017E +34.0% (4 dates), FY2018E +28.4%, FY2019E +27.6%, FY2020E +12.3%, FY2021E +10.1%. Legacy tiers BUY 1 (+50.4%),
ACCUMULATE 26 (+42.7% median), WATCHLIST 67 (+27.9%), AVOID 115 (+11.2%). The scenario landing was BULL on 150 dates and BASE on 59,
never BEAR. The lowest two-year return was -7.6% (2019-11-29, just after the Otezla close), the highest +56.1% (2019-05-17); the median
maximum drawdown inside two years was -25.1%.

- **RICH everywhere, so the class did not sort.** The one FAIR date (2018-05-04) made +44.2%; the 208 RICH dates made +22.0% median,
  62 cleared the 15%/yr hurdle and 88 beat SPY, so the RICH call "held" on fewer than half (97). The misses cluster in 2018 (41 of 52)
  and 2021 (33 of 52); the RICH dates of 2020 held best (40 of 53), bought at 18-20x the GAAP guide and flat over two years.
- **The legacy tiers did sort, in order:** BUY/ACCUMULATE +42-50%, WATCHLIST +27.9%, AVOID +11.2% median two-year return; the tiers
  move with Ratio B and the EPP distance within RICH, where the class does not.
- **Every class made money again** (GAAP EPS was flat: FY2018 $12.62, FY2019 $12.88, FY2020 $12.31; the returns came from the multiple
  and the dividend, about 3%/yr).

Hypotheses (for the owner to test across tickers, never to fold back):
1. **Within a single class the tier carries the information.** With the class stuck on RICH (the GAAP guide at 15-22x against a 14.5-16.4x
   median), the EPP-distance tiers still ranked the outcomes (ACCUMULATE about four times AVOID's median); test whether the tier, not the
   class, is the better sort on series that sit in one class for years.
2. **GAAP guides that carry acquisition amortization (Otezla from 2020) keep a drug maker RICH.** The non-GAAP guides move 109 classes
   toward CHEAP or FAIR (README); 2018's RICH misses sit mostly on the low FY2018E GAAP midpoint ($11.77) against a non-GAAP $13.15. Test,
   as a new method version and across tickers, whether "GAAP minus listed acquisition amortization" sorts better; never as a patch.
3. **FY2017's exclusion barely mattered** (1 class, 91 tiers): a distorted year far below its neighbours mostly changes BEAR, so the tier,
   not the class, is where such a call shows.

## AMGN 2022-2026 (256 dates): HINDSIGHT — hypotheses, never inputs

Written after the 2022-2026 build, validation outputs, README section ("AMGN 2022-2026") and firewall result were committed and
pushed, from `outcome.json` (`retro/generators/amgn/findings_tables_2226.py`). Nothing here may feed a fact sheet, a builder or a rule.
Prices run to 2026-11-30, so the horizons are short: 152 dates (to 2024-11-29) have a two-year outcome, 204 a one-year, 230 a
six-month; the 26 dates from 2026-06 on have none of these, and the 2025-2026 figures below are one-year or shorter.

| Group | Horizon | Dates with the horizon | Median total return | Cleared the 15%/yr hurdle | Beat SPY | Call held (2 yr) |
|---|---|---|---|---|---|---|
| CHEAP | 2y | 14 | +33.8% | 9 | 0 | 9 of 14 |
| RICH | 2y | 138 | +29.1% | 62 | 39 | 69 of 138 |
| all | 2y | 152 | +30.6% | 71 | 39 | 78 of 152 |
| CHEAP | 1y | 14 | +44.0% | 14 | 13 | - |
| RICH | 1y | 190 | +13.9% | 92 | 78 | - |
| all | 1y | 204 | +16.5% | 106 | 91 | - |

By year (two years): 2022 +33.5% median (17 of 52 held), 2023 +25.8% (39 of 52), 2024 to 2024-11-29 +32.3% (22 of 48); one year:
2022 +3.4%, 2023 +24.8%, 2024 -3.8%, 2025 +28.9% (48 dates). By current-year anchor (one year): FY2022E +3.4%, FY2023E +23.9%,
FY2024E +0.1%, FY2025E +30.1%. The lowest two-year return was +0.3% (2023-01-06), the highest +74.5% (2024-11-29).

- **The 14 CHEAP dates (2023-04-28 to 2023-07-28) did best one year out** (+44.0% median, 14 of 14 over the hurdle, 13 beat SPY) and
  cleared the hurdle on 9 of 14 at two years, but none beat SPY over two years (+33.8% median).
- **RICH did not mean poor returns.** The RICH dates made +29.1% median over two years; 62 of 138 cleared the 15%/yr hurdle, so the RICH
  call "held" on half (69). Hypothesis: on GAAP EPS the Horizon amortization (2024: GAAP guides $6.57-9.87 against non-GAAP $19.00-20.20)
  keeps the multiple far above the window, while the market priced the cash earnings; the non-GAAP guides would have made 174 of these
  dates CHEAP (sensitivity, README). This is the same pattern the earlier AMGN sections record and is a hypothesis about the GAAP rule
  for an acquirer with large recurring amortization, not a rule to adopt; changing it would be a new method version and a full re-run.
- **The no-guide weeks of 2022** (FY21's $10.28 standing) and the Horizon-excluding 2023 guides moved little either way.
- Short horizons: every 2025-2026 conclusion here rests on one year or less and should be re-read when the outcomes mature.
