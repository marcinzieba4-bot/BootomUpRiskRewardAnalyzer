# KKR 2011-02-24 to 2013-12-31: findings (HINDSIGHT)

**Hindsight.** Everything below comes from `outcome.json` (labels), computed after the build, validation, README section and firewall
were committed and pushed. These are hypotheses for the live model, never inputs: nothing here may feed `retro/facts/KKR.json`,
`retro/build_kkr.py`, the engine or any rule (retro/README.md, "The one rule"). Every built date has a 6-month, 1-, 2- and 3-year
horizon (Yahoo daily closes and dividends for KKR and SPY, read 2026-12-14). The 164 refused dates of 2008-01-04 to 2011-02-18 have no
model and no outcome. One stock's point returns depend on where the price happened to be; read the m12-24 average-price column first.

## What the series says

| Dates | Anchor | Class | n | 2y total | 2y vs SPY | m12-24 avg | beat SPY (2y) | call held |
|---|---|---|---|---|---|---|---|---|
| 2011-02-24 .. 2011-04-29 | FY10 $1.62 | RICH | 10 | +20.5% | -1.4 | -15.7% | 4/10 | 6/10 |
| 2011-05-05 .. 2012-02-03 | FY10 $1.62 | CHEAP | 40 | +78.7% | +36.9 | +35.5% | 38/40 | 38/40 |
| 2012-02-10 .. 2012-04-20 | FY11 $0.01 | CHEAP 9, FAIR 2 | 11 | +79.7% | +41.0 | +48.6% | 11/11 | 9/11 |
| 2012-04-27 .. 2013-02-01 | FY11 $0.01 | RICH | 41 | +87.2% | +41.1 | +63.6% | 41/41 | 0/41 |
| 2013-02-08 .. 2013-12-31 | FY12 $2.21 | CHEAP | 48 | +19.7% | -9.2 | +10.5% | 16/48 | 23/48 |

(Means; "call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should miss the hurdle and lag SPY, FAIR has no
expectation.) In all: CHEAP 97 dates, mean 2-year return +49.6% (+14.5 vs SPY), the call held on 70; RICH 51 dates, +74.2% (+32.8 vs SPY),
the call held on 6. The legacy tiers say the same: AVOID (the RICH dates) +74.2% against BUY's +46.5%.

- **The 2011 calls worked; the RICH calls of 2012 were the series' worst.** After the 2011 sell-off the units traded at 6-9x FY10's $1.62
  and the CHEAP calls of May 2011 to February 2012 returned +78.7% over two years. From the Q1 2012 print the anchor was FY11's $0.01: every
  P/E was 1,100-1,750x, BASE took the falling quarters' fees (-57.2% on Q1 2012) and all 41 dates read RICH and AVOID; the units then
  returned +87.2% over two years and beat SPY on every one of them.
- **The 2013 CHEAP calls were the weakest CHEAP calls.** On FY12's $2.21 the window's p75 and p90 still held FY2011's 1,000x-plus days, so the
  BULL price sat far above the price whatever the signals said; the units returned +19.7% over two years (-9.2 vs SPY) and -9.8% over three.
- **Scenario landings:** CHEAP dates landed at BASE on 71 and at BEAR on 26; RICH dates at XBULL on 29, BULL on 9 and BEAR on 13.
- **Profile drift:** the live profile reads KKR as DURABLE, risk 2 ("Alternative manager with insurance balance sheet"); every built date
  read DURABLE, risk 2. No drift in kind; the business it describes (the insurance balance sheet) came later.

## Hypotheses (to test on other tickers and periods, never to fold back here)

1. **A near-zero positive year poisons the P/E window both ways.** FY2011's $0.01 put a block of 1,000x-plus days into a window that also
   held 5-11x days, so the scenario multiples straddled two regimes: in 2012 the price looked RICH against a BEAR case at the 10th
   percentile, in 2013 CHEAP against a BULL case at the 75th. Excluding FY2011 (which no rule allows: no item is listed) changes only the
   2013 dates, 34 of them CHEAP to RICH, and leaves the 2012 RICH dates RICH; that variant's RICH dates still beat SPY on 56 of 85. The F
   2009 and AAPL FY2003 cases kept a near-zero year the same way. A test across tickers: does a window whose p10 and p90 differ by more
   than 50x classify worse than the rest?
2. **For a firm that marks its investments to market, GAAP earnings per unit are a noisy anchor and fees growth a noisy BASE.** The rollover
   rule took one year's GAAP result as next year's EPS, and BASE swung from +118.7% to -57.2% with transaction fees. The company's own
   ENI per adjusted unit was unused by rule (it removes recurring charges) and would have moved only 11 classes; the problem is the
   anchor's volatility, not the measure's basis. Worth a look on other alternative managers and on other mark-to-market earners.
3. **RICH on BASE alone is weak evidence here.** All 41 RICH dates of 2012 rested on negative quarterly fees growth and the 0.01 anchor;
   none of the five signals was near BEAR (the BEAR-value sensitivity moves 38 classes, mostly in 2011 and 2013). Whether a RICH class
   driven by a single quarter's revenue decline holds up is a cross-ticker question.

# KKR 2014-01-03 to 2017-12-29: findings (HINDSIGHT)

**Hindsight.** Everything below comes from `outcome.json` (labels), computed after the 2014-2017 build, validation, README section and
firewall were committed and pushed. These are hypotheses for the live model, never inputs: nothing here may feed `retro/facts/KKR.json`,
`retro/build_kkr.py`, the engine or any rule (retro/README.md, "The one rule"). Every built date has a 6-month, 1-, 2- and 3-year horizon
(Yahoo daily closes and dividends for KKR and SPY, read 2026-12-14). Tables: `retro/generators/kkr/findings_kkr.py 2014,2015,2016,2017`;
the sensitivity variants' classes from `sens_kkr_1417.py`, scored here against the same outcomes. One stock's point returns depend on
where the price happened to be; read the m12-24 average-price column first.

## What the series says

| Dates (latest print, anchor) | Class | n | 2y total | 2y vs SPY | m12-24 avg | beat SPY (2y) | call held |
|---|---|---|---|---|---|---|---|
| 2014-01-03 .. 2014-01-31 (Q3 2013, $2.21) | CHEAP 5 | 5 | -28.8% | -39.9 | -17.0% | 0/5 | 0/5 |
| 2014-02-07 .. 2014-04-17 (Q4 2013, $2.3) | CHEAP 11 | 11 | -28.0% | -40.2 | -17.9% | 0/11 | 0/11 |
| 2014-04-25 .. 2014-07-18 (Q1 2014, $2.3) | CHEAP 13 | 13 | -31.7% | -44.2 | -27.9% | 0/13 | 0/13 |
| 2014-07-25 .. 2014-10-17 (Q2 2014, $2.3) | CHEAP 13 | 13 | -24.1% | -38.7 | -33.7% | 0/13 | 0/13 |
| 2014-10-24 .. 2015-02-06 (Q3 2014, $2.3) | CHEAP 16 | 16 | -20.3% | -33.5 | -38.0% | 0/16 | 0/16 |
| 2015-02-11 .. 2015-04-17 (Q4 2014, $1.16) | RICH 10 | 10 | -13.6% | -30.9 | -35.9% | 0/10 | 10/10 |
| 2015-04-24 .. 2015-07-17 (Q1 2015, $1.16) | RICH 13 | 13 | -11.9% | -30.9 | -31.2% | 0/13 | 13/13 |
| 2015-07-24 .. 2015-10-23 (Q2 2015, $1.16) | RICH 14 | 14 | +6.3% | -22.2 | -12.0% | 0/14 | 14/14 |
| 2015-10-29 .. 2016-02-05 (Q3 2015, $1.16) | RICH 15 | 15 | +44.2% | +6.2 | +19.7% | 9/15 | 6/15 |
| 2016-02-12 .. 2016-04-22 (Q4 2015, $1.01) | CHEAP 11 | 11 | +67.7% | +29.5 | +46.0% | 11/11 | 11/11 |
| 2016-04-26 .. 2016-07-22 (Q1 2016, $1.01) | RICH 9, FAIR 4 | 13 | +93.2% | +57.9 | +57.7% | 13/13 | 0/9 |
| 2016-07-27 .. 2016-10-21 (Q2 2016, $1.01) | CHEAP 13 | 13 | +91.1% | +54.5 | +54.4% | 13/13 | 13/13 |
| 2016-10-26 .. 2017-02-03 (Q3 2016, $1.01) | CHEAP 15 | 15 | +44.4% | +21.5 | +46.2% | 15/15 | 15/15 |
| 2017-02-10 .. 2017-04-21 (Q4 2016, $0.59) | RICH 8, FAIR 3 | 11 | +37.8% | +14.0 | +31.8% | 11/11 | 0/8 |
| 2017-04-28 .. 2017-07-21 (Q1 2017, $0.59) | FAIR 13 | 13 | +37.9% | +13.6 | +28.4% | 13/13 | 0/0 |
| 2017-07-28 .. 2017-10-20 (Q2 2017, $0.59) | RICH 13 | 13 | +43.8% | +21.2 | +24.7% | 13/13 | 0/13 |
| 2017-10-27 .. 2017-12-29 (Q3 2017, $0.59) | RICH 10 | 10 | +51.2% | +28.0 | +23.0% | 10/10 | 0/10 |

(Means; "call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should miss the hurdle and lag SPY, FAIR has no
expectation.) In all: CHEAP 97 dates, mean 2-year return +11.3% (-9.3 vs SPY), the call held on 39; RICH 92, +28.1% (+1.9 vs SPY), the
call held on 43; FAIR 20, +54.1% (+26.8). Legacy tiers: BUY 87 at +24.1% (+1.3), AVOID 75 at +29.1% (+1.4), WATCHLIST 24 at +41.0%,
ACCUMULATE 23 at -22.2%. By year of the as-of date: 2014 -26.6% (-39.3 vs SPY), 2015 -0.5% (-23.8), 2016 +77.0% (+41.4), 2017 +41.6%
(+18.5).

- **The 2014 CHEAP calls were the series' worst so far.** All 58 dates to 2015-02-06 read CHEAP on FY12's $2.21 and FY13's $2.30 at
  9-12x, and every one failed: -20% to -32% over two years, 33-44 points behind SPY, as FY2014's EPS halved to $1.16 and the units fell to
  $14-16 by late 2015 (drawdowns near -55%). The class rested on the window: until mid-2014 the FY2011 days held p75 above 1,000x (Ratio B
  0.00-0.01), and after it the BASE of +50-100% fees growth (the KFN quarters among them) priced the BULL case above the price.
- **The 2015 RICH calls held, the last ones did not.** On FY14's $1.16 the 37 dates to 2015-10-23 were RICH at 15-21x and every one held
  (-14% to +6%, 22-31 behind SPY); the 15 RICH dates after the Q3 2015 print (BASE -45.3%) were bought near the low and returned +44.2%.
- **The 2016 swings of BASE lined up with the price, by accident or not.** CHEAP on the Q4 2015, Q2 and Q3 2016 prints (BASE +44.6%,
  +125.4%, +264.2%) returned +44% to +91% and held on all 39; RICH and FAIR on the Q1 2016 print (BASE -44.1%) returned +93.2% and held on
  none. Those BASE values are the deconsolidation seam (carried interest in 'Fees and Other' against consolidated year-ago quarters).
- **2017 on FY16's $0.59:** RICH, FAIR and WATCHLIST at 29-36x, and the units returned +38% to +51% (14-28 ahead of SPY): every RICH call of
  2017 failed (0 of 31).
- **Scenario landings:** CHEAP dates landed at BEAR on 77 and BASE on 20; RICH dates at BULL on 71 and BASE on 21: the BEAR cases were
  reached on the CHEAP side and the BULL cases on the RICH side, the wrong way round for the calls.
- **Profile drift:** the live profile reads KKR as DURABLE, risk 2 ("Alternative manager with insurance balance sheet"); every built date
  read DURABLE, risk 2. No drift in kind.

## The batch's calls, scored (hindsight; none changes the archive)

| Variant (sens_kkr_1417.py) | CHEAP n, vs SPY, held | FAIR n, vs SPY | RICH n, vs SPY, held |
|---|---|---|---|
| as built | 97, -9.3, 39 | 20, +26.8 | 92, +1.9, 43 |
| BASE on segment fees, every print | 40, -22.3, 11 | 7, +40.7 | 162, +2.6, 70 |
| BASE on segment fees, 2016-2017 prints only | 69, -28.0, 11 | 5, +71.9 | 135, +10.2, 43 |
| FY2011 excluded (no rule allows it) | 79, -3.5, 37 | 17, +6.6 | 113, -0.2, 57 |
| every signal at BEAR | 47, +21.8, 39 | 66, -25.7 | 96, +5.0, 43 |
| no net unit change in BASE | 100, -8.5, 42 | 29, +25.8 | 80, -1.1, 43 |
| ENI per adjusted unit as the EPS | 97, -9.3, 39 | 13, +13.6 | 99, +5.4, 43 |

The deconsolidation reading kept as built (GAAP fees) is the call that, in hindsight, helped: its 2016 CHEAP dates were the series' best.
Excluding FY2011 would have helped the 2014 CHEAP dates (14 of them RICH instead) and the RICH count's held calls (57 against 43). These
are labels: they may not change the rule (retro/README.md, "The one rule").

## Hypotheses (to test on other tickers and periods, never to fold back here)

1. **The near-zero year still poisons the window four years on.** FY2011's $0.01 kept p75 above 1,000x into mid-2014 and p90 near 1,465x
   through 2017; the 2014 CHEAP calls, which rested on it, failed on every date. The 2011-2013 findings' hypothesis 1 (a window whose p10
   and p90 differ by more than 50x classifies worse) gains a second period here.
2. **A revenue line that changes what it holds breaks a growth-rate BASE.** From 2016 'Fees and Other' held carried interest, and the year-ago
   quarters were consolidated, so BASE ran from -44% to +340% by quarter; the classes followed it. That these swings lined up with later
   returns looks like chance, not signal (the segment fees, like for like, would have called most of 2016 RICH). A test across tickers: do
   classes driven by a BASE above +100% or below -40% hold more or less often than the rest?
3. **Low current-year EPS after a good year reads RICH for an earner that marks to market.** FY14's $1.16 after FY13's $2.30 (2015) held;
   FY16's $0.59 after FY15's $1.01 (2017) failed on every date. The rollover rule takes one noisy year as the next; whether a multi-year
   average anchor would classify better is a cross-ticker question for mark-to-market earners (alternative managers, insurers, brokers).
