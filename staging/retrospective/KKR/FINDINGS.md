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
