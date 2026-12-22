# BSX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the BSX weekly dates: 105 from 2008-01-04 to 2009-12-31, all Boston Scientific Corporation (NYSE:
BSX). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (eeaf3c143b, 89e24bd8d5,
934d378182, 8b66c8abb8), on 2026-12-22. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1, "Boston Scientific: cardiology device leader ...") was first seen there, after every model had
been built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons. No dividend was paid. The 15%/yr hurdle is
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the
hurdle and lag it. The tables come from `retro/generators/bsx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -43.0% | -60.5% to +10.3% | 0 | 0 | -28.0% | 0 |
| FY07E $1.82 (2008-01-04 to 2008-02-01) | 5 | -22.7% | -31.9% to -20.3% | 0 | 0 | -21.9% | 0 |
| FY08E $1.82 (2008-02-06 to 2008-12-26) | 47 | -45.9% | -60.5% to +10.3% | 0 | 0 | -29.5% | 0 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -22.7% | -31.9% to -20.3% | 0 | 0 | -21.9% | 0 |
| latest print Q4 2007 (2008-02-06 to 2008-04-18) | 11 | -42.0% | -48.8% to -35.0% | 0 | 0 | -26.8% | 0 |
| latest print Q1 2008 (2008-04-23 to 2008-07-18) | 13 | -50.3% | -57.4% to -43.0% | 0 | 0 | -32.3% | 0 |
| latest print Q2 2008 (2008-07-23 to 2008-10-17) | 13 | -55.4% | -60.5% to -16.1% | 0 | 0 | -38.1% | 0 |
| latest print Q3 2008 (2008-10-23 to 2008-12-26) | 10 | -1.7% | -29.2% to +10.3% | 0 | 0 | -8.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -54.8% to -12.0%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-10-30) | 44 | -25.5% | -46.2% to +19.0% | 0 | 0 | -29.2% | 0 |
| class RICH, legacy tier BUY (2009-11-06 to 2009-12-31) | 8 | -38.0% | -42.2% to -28.6% | 0 | 0 | -20.8% | 8 |
| class FAIR, legacy tier BUY (2009-11-20 to 2009-11-20) | 1 | -33.0% | -33.0% to -33.0% | 0 | 0 | -16.1% | 0 |
| FY08E $1.82 (2009-01-02 to 2009-01-23) | 4 | -4.3% | -7.4% to -3.9% | 0 | 0 | -14.0% | 0 |
| FY09E $1.82 (2009-01-30 to 2009-04-17) | 12 | -12.1% | -25.7% to +19.0% | 0 | 0 | -20.3% | 0 |
| FY09E $0.515 (2009-04-22 to 2009-07-17) | 13 | -25.5% | -33.4% to -10.0% | 0 | 0 | -29.5% | 0 |
| FY09E $0.5 (2009-07-22 to 2009-10-16) | 13 | -43.2% | -46.2% to -29.0% | 0 | 0 | -37.2% | 0 |
| FY09E $0.455 (2009-10-21 to 2009-10-30) | 2 | -28.4% | -34.3% to -28.4% | 0 | 0 | -15.7% | 0 |
| FY09E $0.255 (2009-11-06 to 2009-12-31) | 9 | -38.0% | -42.2% to -28.6% | 0 | 0 | -20.8% | 8 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | -4.3% | -7.4% to -3.9% | 0 | 0 | -14.0% | 0 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | -12.1% | -25.7% to +19.0% | 0 | 0 | -20.3% | 0 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | -25.5% | -33.4% to -10.0% | 0 | 0 | -29.5% | 0 |
| latest print Q2 2009 (2009-07-22 to 2009-10-16) | 13 | -43.2% | -46.2% to -29.0% | 0 | 0 | -37.2% | 0 |
| latest print Q3 2009 (2009-10-21 to 2009-12-31) | 11 | -35.4% | -42.2% to -28.4% | 0 | 0 | -20.4% | 8 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -52.9% to -10.0%

## What the labels suggest (hypotheses only)

- **No CHEAP call held: 0 of 96.** Every CHEAP date (2008-01-04 to 2009-10-30) lost money over two years (-60.5% to +19.0%, median
  -43.0% in 2008 and -25.5% in 2009), none cleared the hurdle and none beat SPY; 96 of the 105 dates landed in the BEAR scenario band.
  The 2-year drawdowns ran -47% to -62%. The 8 RICH calls of November-December 2009 held (2-year returns -42.2% to -28.6%); the one FAIR
  date (2009-11-20) did not count as held.
- **The CHEAP calls rested on a stale anchor.** For 68 dates (2008-01-04 to 2009-04-17) the current-year EPS was FY05's $1.82 excluding
  net special charges, because 2006-2008 were GAAP losses and no fiscal-year guide was filed (the full-year guides were given on the
  calls). Against it the stock traded at 3.4-7.8x, the 0th-15th percentile of a 2002-2005 window with a 23-25x median: the rules read a
  multiple compressed to a fraction of its own history while the earnings the multiple was measured on were three years old and had not
  recurred (2009's filed GAAP guide was $0.515 a share). The 68 dates of this anchor returned a median of -35.6% over two years. A
  hypothesis for the live model: an EPS anchor that the rollover rule carries across several excluded loss years says little about
  the price; the window's median and the anchor then come from a business that no longer exists in that form (here, before the 2006
  Guidant acquisition and its debt and amortization).
- **The FY2009 GAAP guide midpoints did not rescue the calls.** From 2009-04-22 the guided $0.515, $0.50 and $0.455 put the stock at 16-23x,
  still under the 24-25x window median built on 2002-2005 multiples, so the class stayed CHEAP (28 dates, 2-year returns -46.2% to
  -10.0%). The window had no year of the post-Guidant company in it (2006-2008 were gaps), so the comparison was with the pre-Guidant
  business's own multiples.
- **The sensitivities measured before any outcome would not have changed this.** GAAP throughout (2002-2004 at GAAP, 2005 excluded) moves
  only the 9 late-2009 dates (RICH and FAIR to CHEAP); the adjusted-EPS reading (amortization as a one-off) moves 6 CHEAP dates of 2008 to
  FAIR and 9 late-2009 dates to CHEAP; the signals at BEAR move 6. Each would have left most of the 96 failed CHEAP calls in place. That
  is a hypothesis about the rules (a gap-ridden history and a pre-acquisition window), never a reason to change this batch's encoding.
- **The RICH calls came only from a guide cut.** The 8-K of 2009-11-06 cut the FY2009 GAAP guide to $0.23-0.28 (the DOJ agreement charge),
  and at 32-35x that midpoint the class turned RICH; the two-year returns (-42% to -29%) were similar to the CHEAP dates just before it.
  The class change was the charge, not a change in the business: the labels do not separate the late-2009 dates.
