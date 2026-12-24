# NET LIQUIDITY SWITCH: bulls when net liquidity is above its 100-day average, the calmest third when below (HINDSIGHT)

The owner's idea, on GOLD_SWITCH.md's monthly engine with the 10% stop:
- when net liquidity is above its 100-day average (UP), hold the stocks our models read as Bull or Extreme Bull on
  fundamentals;
- when it is below (DOWN), hold the calmest third.

**Read this first.**
- **Fixed before the first run:** the regime, six candidate bull measures, how one is chosen, the comparisons and the
  pass rule. They are in the script's docstring, committed before the run (2a306ef386).
- **Post-hoc:** section 8, labelled.
- **In sample:** the idea came after REGIME_MOMENTUM.md had shown net liquidity cells. The measure was chosen on
  2008-2016 alone, so 2017-2026 is out of sample for that choice only.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The
  one rule"). The script reads only.

    python3 staging/retrospective/net_liquidity_switch.py                  # every table (fixed first)
    python3 staging/retrospective/net_liquidity_switch.py posthoc          # POST-HOC, labelled

## The rules

- **Net liquidity:** the Fed's total assets, less the Treasury General Account, less reverse repos with others. These
  are the H.4.1 Wednesday levels, each used only after the Friday that follows.
- **The regime:** each trading day carries the latest usable level. UP if the latest level is above the mean of the
  last 100 trading days' levels, else DOWN. It is read the day before each month's purchase.
  - UP in 121 of 226 months (54%), in 60 spells.
  - 2008-2016: UP in 73 of 108 months. 2017-2026: UP in 48 of 118.
- **UP:** the top third of the chosen bull measure. **DOWN:** the third with the lowest 252-day volatility.
- **Engine:** three monthly cohorts, the 10% stop, 0.10% costs, as DOLLAR_GOLD_COMBO.md.

**The six candidate bull measures**, each from the month's first model:

| Measure | What it is |
|---|---|
| FUND | the fundamental signals' composite: each signal scored 1 BEAR, 2 BASE, 3 BULL, 4 XBULL on the ticker's own frozen bands, weighted |
| LABEL | the literal "Bull or Extreme Bull" set: every stock whose FUND reads closer to BULL than to BASE (≥ 2.375) |
| ADJ | FUND plus the structural factors and the EPP-distance adjustment |
| GAP | ADJ less the composite the price implies (the engine's valuation verdict) |
| FEV | the fundamental expected return: the expected price from FUND's scenario probabilities, over the price |
| XUP | the upside to the XBULL (extreme bull) price |

**The choice:** the measure whose switch book had the best Sharpe in 2008-2016.

## 1. Choosing the measure: XUP

Each measure's switch book, all 68, with the stop:

| Measure | Full | 2008-16 | 2017-26 |
|---|---|---|---|
| FUND | +15.1% / 0.99 / −39% | +11.1% / 0.72 / −39% | +18.8% / 1.29 / −24% |
| LABEL | +15.8% / 1.04 / −39% | +12.2% / 0.78 / −39% | +19.2% / 1.33 / −21% |
| ADJ | +15.5% / 1.01 / −37% | +11.5% / 0.74 / −37% | +19.3% / 1.30 / −25% |
| GAP | +16.1% / 1.02 / −38% | +11.6% / 0.73 / −38% | +20.4% / 1.30 / −26% |
| FEV | +16.7% / 1.03 / −42% | +12.2% / 0.74 / −42% | +20.9% / 1.33 / −23% |
| **XUP (chosen)** | +16.9% / 1.01 / −41% | +14.2% / **0.83** / −41% | +19.3% / 1.21 / −27% |

- Every measure was weak in 2008-2016 (Sharpe 0.72-0.83, against 0.90 for equal weight with the stop).
- Every one was strong in 2017-2026 (1.21-1.33, against 1.15).
- The rule picked XUP, which turned out to be the weakest after 2016. Choosing on 2017-2026 would have picked LABEL
  or FEV, a look-ahead the rule forbids.

## 2. Does the measure pick bulls? Only after 2016; and the calm third always lags

Average monthly return over equal weight: gross, one month, no stop, all 68 (t-stat, months):

| Pick | UP 2008-16 | UP 2017-26 | DOWN 2008-16 | DOWN 2017-26 |
|---|---|---|---|---|
| FUND | −0.18% (−1.0, 73) | +0.52% (+1.6, 48) | −0.27% (−1.0, 35) | −0.12% (−0.5, 70) |
| LABEL | −0.12% (−0.5, 73) | +0.74% (+2.2, 48) | −0.59% (−1.2, 35) | +0.00% (+0.0, 70) |
| ADJ | −0.13% (−0.7, 73) | +0.56% (+2.3, 48) | −0.17% (−0.6, 35) | +0.13% (+0.6, 70) |
| GAP | +0.01% (+0.0, 73) | +0.77% (+2.3, 48) | +0.21% (+0.6, 35) | +0.27% (+1.3, 70) |
| FEV | −0.04% (−0.2, 73) | +0.91% (+2.9, 48) | +0.56% (+1.7, 35) | +0.29% (+1.4, 70) |
| XUP | +0.32% (+1.4, 73) | +0.52% (+1.1, 48) | +0.50% (+1.3, 35) | +0.23% (+0.9, 70) |
| Calm third | −0.19% (−0.7, 73) | −0.95% (−2.4, 48) | −1.03% (−1.7, 35) | −0.32% (−1.2, 70) |

- **The bull half worked after 2016:** in UP months, every measure beat equal weight, by +0.5 to +0.9 points a month.
  FEV, LABEL, ADJ and GAP had t-stats above 2.
- **Before 2017 it did not:** the fundamental bulls (FUND, LABEL, ADJ) lagged slightly in UP months.
- **The calm half did not work in either period.** The calm third lagged equal weight in DOWN months too: −1.03 points
  a month in 2008-2016, −0.32 in 2017-2026. It lowers risk but costs return; the stop already does the risk work.

## 3. The backtest (XUP), all 68

Return a year / Sharpe / worst drawdown, all after costs:

| Book | Full | Volatility | Beta | 2008-16 | 2017-26 |
|---|---|---|---|---|---|
| **NL SWITCH, 10% stop** | **+16.9% / 1.01 / −41%** | 16.8% | 0.68 | +14.2% / 0.83 / −41% | +19.3% / 1.21 / −27% |
| Static mix (the control: 54% bulls, 46% calm), stop | +16.1% / 1.03 / −37% | 15.8% | 0.69 | +15.2% / 0.94 / −37% | +17.0% / 1.12 / −24% |
| Equal weight, stop | +16.6% / 1.02 / −40% | 16.4% | 0.73 | +15.4% / 0.90 / −40% | +17.8% / 1.15 / −23% |
| FLIP (UP calm, DOWN bulls), stop | +13.9% / 0.89 / −34% | 16.0% | 0.67 | +14.7% / 0.93 / −34% | +13.1% / 0.85 / −22% |
| Always bulls (XUP), stop | +20.0% / 1.03 / −40% | 19.7% | 0.81 | +18.5% / 0.93 / −40% | +21.5% / 1.12 / −27% |
| Always calm, stop | +11.1% / 0.85 / −34% | 13.5% | 0.55 | +10.8% / 0.80 / −34% | +11.3% / 0.89 / −21% |
| Gold sleeve (GOLD_SWITCH.md), stop | +22.5% / 1.13 / −33% | 19.8% | 0.82 | +21.8% / 1.04 / −33% | +23.2% / 1.22 / −25% |
| THREE (THREE_SLEEVE_COMBO.md), stop | +20.7% / 1.13 / −36% | 18.0% | 0.77 | +19.2% / 1.02 / −36% | +22.0% / 1.25 / −23% |
| Half NL SWITCH, half gold sleeve, stop | +19.9% / 1.12 / −37% | 17.7% | 0.75 | +18.2% / 0.98 / −37% | +21.5% / 1.27 / −25% |
| NL SWITCH, no stop | +16.3% / 0.83 / −53% | 21.0% | 0.95 | +13.2% / 0.65 / −53% | +19.2% / 1.04 / −46% |
| Equal weight | +17.3% / 0.90 / −45% | 19.9% | 0.97 | +15.7% / 0.78 / −45% | +18.8% / 1.04 / −37% |
| SPY | +11.1% / 0.63 / −51% | 19.7% | 1.00 | +7.5% / 0.45 / −51% | +14.4% / 0.83 / −34% |

**By period:**

| Book | 2008-2009 | 2010-2016 | 2017-2026 | 2010-2026 |
|---|---|---|---|---|
| NL SWITCH, stop | +7.5% / 0.41 / −41% | +16.1% / 1.07 / −14% | +19.3% / 1.21 / −27% | +18.0% / 1.15 / −27% |
| Static mix, stop | +11.1% / 0.56 / −37% | +16.3% / 1.16 / −16% | +17.0% / 1.12 / −24% | +16.7% / 1.13 / −24% |
| Equal weight, stop | +8.5% / 0.45 / −40% | +17.4% / 1.17 / −17% | +17.8% / 1.15 / −23% | +17.6% / 1.16 / −23% |
| Gold sleeve, stop | +30.0% / 0.99 / −33% | +19.6% / 1.14 / −22% | +23.2% / 1.22 / −25% | +21.7% / 1.19 / −25% |
| SPY | −9.1% / −0.10 / −51% | +12.8% / 0.86 / −19% | +14.4% / 0.83 / −34% | +13.7% / 0.84 / −34% |

- NL SWITCH's excess over equal weight with the stop correlates −0.19 a month with the gold sleeve's, and −0.06 with
  THREE's.
- One-way turnover: 157% a year (the static mix 47%).

## 4. The pass rule: failed on every set of stocks

| Stocks | 2008-16: switch / equal / mix | 2017-26: switch / equal / mix | Worst: switch / equal | Passes |
|---|---|---|---|---|
| All 68 | 0.83 / 0.90 / 0.94 | 1.21 / 1.15 / 1.12 | −41% / −40% | no |
| Half A | 0.93 / 0.99 / 1.01 | 1.11 / 1.09 / 0.97 | −38% / −34% | no |
| Half B | 0.60 / 0.80 / 0.79 | 1.13 / 1.14 / 1.09 | −47% / −45% | no |
| 44 newer | 0.84 / 0.88 / 0.91 | 1.20 / 1.12 / 1.10 | −37% / −40% | no |

- It lost to equal weight before 2017 on all four sets of stocks.
- It beat equal weight and the static mix after 2016 on three of four.

## 5. Does the regime matter? Only after 2016

Sharpe with the stop, all 68:

| Book | 2008-16 | 2017-26 | Full |
|---|---|---|---|
| NL SWITCH | 0.83 | **1.21** | +16.9% / 1.01 / −41% |
| FLIP | **0.93** | 0.85 | +13.9% / 0.89 / −34% |
| Always bulls | 0.93 | 1.12 | +20.0% / 1.03 / −40% |
| Always calm | 0.80 | 0.89 | +11.1% / 0.85 / −34% |
| Static mix | 0.94 | 1.12 | +16.1% / 1.03 / −37% |

- **2017-2026:** following the regime beat every alternative. Its reverse was the worst book (0.85).
- **2008-2016:** the reverse did better than following the regime. In those years net liquidity mostly tracked the
  Fed's QE balance sheet: UP in 68% of months, so the readings told little about the market.
- After 2017 the Treasury account and the reverse repo facility moved it both ways (QT, the debt-ceiling swings), and
  the signal lined up with risk appetite. That is one era, with 48 UP months.

## 6. Robustness (all 68, with the stop)

| Variant | Full | Sharpe 2008-16 ; 2017-26 | Beats equal weight + stop in both halves |
|---|---|---|---|
| As fixed | +16.9% / 1.01 / −41% | 0.83 ; 1.21 | no |
| Average over 50 days | +17.1% / 1.03 / −41% | 0.84 ; 1.24 | no |
| Average over 200 days | +18.7% / 1.06 / −40% | 0.94 ; 1.20 | yes |
| 20-week average of the weekly levels | +15.9% / 0.96 / −41% | 0.74 ; 1.19 | no |
| One-month picks | +15.9% / 0.94 / −41% | 0.82 ; 1.07 | no |
| Costs 0.20% | +16.2% / 0.97 / −41% | 0.79 ; 1.17 | no |
| Stop at 15% | +16.2% / 0.91 / −48% | 0.72 ; 1.12 | no |
| The second-best measure, LABEL | +15.8% / 1.04 / −39% | 0.78 ; 1.33 | no |

Only the 200-day average gets past equal weight in both halves.

## 7. Calendar years, all 68

| Year | UP months | NL SWITCH | Static mix | Equal + stop | Gold sleeve | SPY | Switch − equal + stop |
|---|---|---|---|---|---|---|---|
| 2008 | 12 / 12 | −26.3% | −23.7% | −27.3% | −18.3% | −34.6% | +1.1 |
| 2009 | 8 / 12 | +56.7% | +61.6% | +61.9% | +106.3% | +26.4% | −5.2 |
| 2010 | 8 / 12 | +14.9% | +14.2% | +20.0% | +27.4% | +15.1% | −5.1 |
| 2011 | 10 / 12 | +6.7% | +11.5% | +8.9% | −3.1% | +1.9% | −2.2 |
| 2012 | 7 / 12 | +11.9% | +14.6% | +17.9% | +20.6% | +16.0% | −6.0 |
| 2013 | 12 / 12 | +47.8% | +36.7% | +38.9% | +27.2% | +32.3% | +8.8 |
| 2014 | 10 / 12 | +19.6% | +21.0% | +18.7% | +19.4% | +13.5% | +0.9 |
| 2015 | 4 / 12 | +0.9% | −2.2% | −1.1% | +2.1% | +1.3% | +1.9 |
| 2016 | 2 / 12 | +16.5% | +22.1% | +21.9% | +51.1% | +12.0% | −5.4 |
| 2017 | 9 / 12 | +21.6% | +24.1% | +28.3% | +23.9% | +21.7% | −6.7 |
| 2018 | 0 / 12 | +2.8% | −3.2% | −2.8% | +5.5% | −4.6% | +5.6 |
| 2019 | 3 / 12 | +30.9% | +26.9% | +31.3% | +31.0% | +31.2% | −0.4 |
| 2020 | 9 / 12 | +15.7% | +21.1% | +23.4% | +39.2% | +18.4% | −7.8 |
| 2021 | 12 / 12 | +44.0% | +35.2% | +31.6% | +26.5% | +28.7% | +12.4 |
| 2022 | 1 / 12 | +1.1% | −3.4% | −6.9% | −10.2% | −18.2% | +8.0 |
| 2023 | 3 / 12 | +15.1% | +15.2% | +18.1% | +33.4% | +26.2% | −3.0 |
| 2024 | 3 / 12 | +26.0% | +24.3% | +19.9% | +23.4% | +24.9% | +6.1 |
| 2025 | 4 / 12 | +13.0% | +10.4% | +16.3% | +26.4% | +17.7% | −3.3 |
| 2026 | 4 / 10 | +27.4% | +24.1% | +23.7% | +39.6% | +7.6% | +3.7 |

- Ahead of equal weight with the stop in 9 of 19 years.
- **Its best years were the clear liquidity years:** 2021 (UP all year, +12.4) and 2013 (UP all year, +8.8); 2022 (DOWN
  11 months, +8.0) and 2018 (DOWN all year, +5.6).
- **Its worst years against equal weight** were 2020 (−7.8), 2017 (−6.7) and 2012 (−6.0), each UP in 7 to 9 months.

**The worst months:**

| Month | NL SWITCH | Equal + stop | SPY |
|---|---|---|---|
| 2008-10 | −16.8% | −14.0% | −16.5% |
| 2020-03 | −13.3% | −9.7% | −12.5% |
| 2008-11 | −9.6% | −8.9% | −7.0% |
| 2018-12 | −9.1% | −9.8% | −8.8% |
| 2008-09 | −8.8% | −6.7% | −9.4% |
| 2020-02 | −8.6% | −8.2% | −7.9% |

## 8. POST-HOC (labelled, after the first run)

Two changes the results suggested, each checked on every set of stocks. Sharpe with the stop, 2008-16 ; 2017-26 ;
full:

| Stocks | Equal + stop | NL SWITCH | Bulls / equal (XUP) | Bulls / equal (LABEL) | Gold sleeve | NL + GOLD | THREE |
|---|---|---|---|---|---|---|---|
| All 68 | 0.90 ; 1.15 ; 1.02 | 0.83 ; 1.21 ; 1.01 | 0.91 ; 1.19 ; 1.05 | 0.89 ; 1.30 ; 1.08 | 1.04 ; 1.22 ; 1.13 | 0.98 ; 1.27 ; 1.12 | 1.02 ; 1.25 ; 1.13 |
| Half A | 0.99 ; 1.09 ; 1.04 | 0.93 ; 1.11 ; 1.01 | 1.00 ; 1.05 ; 1.02 | 0.75 ; 1.09 ; 0.91 | 1.10 ; 1.13 ; 1.11 | 1.06 ; 1.19 ; 1.12 | 1.15 ; 1.11 ; 1.13 |
| Half B | 0.80 ; 1.14 ; 0.96 | 0.60 ; 1.13 ; 0.87 | 0.71 ; 1.19 ; 0.95 | 0.99 ; 1.41 ; 1.19 | 0.96 ; 1.19 ; 1.07 | 0.84 ; 1.23 ; 1.03 | 0.90 ; 1.27 ; 1.08 |
| 44 newer | 0.88 ; 1.12 ; 0.99 | 0.84 ; 1.20 ; 1.01 | 0.90 ; 1.14 ; 1.02 | 0.89 ; 1.26 ; 1.07 | 0.99 ; 1.18 ; 1.08 | 0.96 ; 1.26 ; 1.10 | 0.96 ; 1.22 ; 1.09 |

- **Bulls in UP months, equal weight in DOWN months** (dropping the calm third) helped a little but is not robust:
  - with XUP it beat equal weight in both halves on 2 of 4 sets of stocks;
  - with LABEL, the literal Bull/XBULL set, also on 2 of 4, strongly on half B and badly on half A.
- **Half NL SWITCH, half the gold sleeve:**
  - after 2016 it beat the gold sleeve alone on all four sets of stocks, and THREE on three of four;
  - before 2017 it trailed the gold sleeve on all four;
  - over the full period it about ties the gold sleeve and THREE (Sharpe 1.12 against 1.13 on all 68).
- Both are post-hoc. They show where the idea has value, not a tested strategy.

## 9. Now (purchase 2026-12-07)

- **Net liquidity:** $5.808 trillion (the H.4.1 of 2026-11-25, the latest used before the purchase) against its
  100-day average of $5.823 trillion: −0.2%, so **DOWN, by a hair.**
  - The next level, of 2026-12-02, is lower still: $5.792 trillion.
  - The Treasury account rose from $0.89 to $0.95 trillion over the last eight weeks.
  - The reverse repo facility is empty, and total assets are flat at about $6.74 trillion.
  - So a fall of some $30-40 billion in the Treasury account, or a balance-sheet rise of that size, would flip it UP.
- **The switch buys the calm third:** the same names as the gold sleeve's calm pick, since gold is DOWN too.

| Weight | Names (26, 10% stop on each) |
|---|---|
| 4.3% | AAPL, AWK, AXP, CB, ETR, JPM, KMI, MNST, NEE, PEP, PFE, PG, SCHW, SO, UNP, V, WFC, WM, WMB, WMT |
| 2.9% | BMY, MAR, XOM |
| 1.4% | HON, MMM, SBUX |

- **If it flips UP:**
  - **The XUP pick would be:** ADBE, AMD, AVGO, BKR, CHTR, CMCSA, CRM, DOW, EIX, F, GOOG, LLY, LYB, MAR, MU, NEE,
    NFLX, NKE, NVDA, OKE, PFE, PYPL, SBUX.
  - **The highest fundamental composites today** (the literal Bull/XBULL readings): MU 3.70, SO 3.40, INTC 3.35, LLY
    3.25, AVGO 3.20, UNP 3.10, NVDA, ETR and CAT 3.00, DOW 2.90, then LYB, WM and F 2.85.

## Conclusion (hindsight; a hypothesis, never an input)

1. **The strategy as specified failed its pre-declared test.** +16.9% a year, Sharpe 1.01, worst −41%, against
   +16.6%, 1.02, −40% for equal weight with the stop. It lost to equal weight before 2017 on every set of stocks.
2. **The two halves behave differently:**
   - **Bulls when liquidity rises:** this half worked after 2016 (+0.5 to +0.9 points a month over equal weight, t up
     to 2.9) but not before.
   - **Calm when liquidity falls:** this half cost return in both periods. The calmest third lagged equal weight in
     DOWN months too.
3. **Net liquidity is a post-2016 signal.** Under QE it was UP in two months of three and told little. Since QT, the Treasury
   account and the reverse repo facility, following it beat every alternative: Sharpe 1.21 against 0.85 for the
   reverse. That is one era of 118 months, so treat it as a hypothesis.
4. **The measure:** the pre-declared choice was XUP (upside to the extreme-bull price). The fundamental composites
   (LABEL, FEV, GAP, ADJ) did better after 2016, but choosing them now would be hindsight.
5. **Best use (post-hoc):** as a diversifier beside the gold switch, not on its own.
   - Half and half about matched THREE's full Sharpe (1.12 against 1.13).
   - It beat the gold sleeve after 2016 on every set of stocks.
   - The switch's excess is negatively correlated with gold's (−0.19).

## Limits

- **Survivorship:** the 68 were chosen in 2026.
- **Era:** the useful period is 2017-2026 alone; the H.4.1 components' behaviour depends on Fed and Treasury policy.
- **Trading:** 157% turnover a year, flat 0.10% costs, the stop at the next day's close.
- **Measures:** the scenario prices and composites come from the retrospective archive's point-in-time models. Their
  judgement calls (each ticker's README section) could carry hindsight.
- **The data run to 2026-12-04;** H.4.1 to 2026-12-02.
