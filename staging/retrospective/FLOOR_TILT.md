# FLOOR TILT: equal weight with a stop, tilted by the EPP floor, Ratio B and EPS (HINDSIGHT, IN SAMPLE)

The strategy puts EPP_RB_EPS.md's timing findings on top of ROBUST_SEARCH.md's one robust result: equal weight of the
68 stocks with a 10% stop on each position.

**Read this first: this backtest is in sample.** The tilts were read from these same stocks and years, so it shows
the most the readings could have added.
- **Out of sample before use:** only one piece was tested out of sample before it was used here: the cushion
  (price below BEAR) as a better two-year entry.
- **Read from the same data:** the falling-EPS and rising-EPS tilts.
- **What decides it:** the rules below were fixed on 2026-12-06. Every month after that is a true test.

This is a label, not an input. Nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). The script reads only. No new date was built.

    python3 staging/retrospective/floor_tilt.py                 # every table (rules fixed in its docstring first)
    python3 staging/retrospective/floor_tilt.py concentrated    # POST-HOC: the dip names on their own

## The rules (fixed before the first run)

- **Universe:** the 68 US stocks. Each month, at the first as-of date, buy at the next close.
- **Each name is DIP, AVOID or NEUTRAL:**

  | State | Rule | Weight |
  |---|---|---|
  | DIP | In the last 12 months, the price was below BEAR (Ratio B < 0), or at or below the EPP floor while EPS was falling or mixed. | 2 |
  | AVOID | Now: an EPP gap ≤ 40% with EPS rising; or above BULL with an EPP gap > 100% and EPS falling. | 0.5 |
  | NEUTRAL | Everything else. | 1 |

  The weights are scaled to sum to 100%.
- **Stop:** each position is sold if it falls 10% below the month's entry. The cash sits at 0% until the next month.
- **Costs:** 0.10% of turnover, plus two trades for each stop.
- **Bar to beat:** EQUAL FIX10. The strategy must beat its Sharpe in both time halves on stock half A, stock half B
  and NEW44.

## 1. The backtest, 2008-01-07 to 2026-12-04

Each cell gives annual return / Sharpe / worst drawdown.

| Book | All 68 | A | B | NEW44 |
|---|---|---|---|---|
| SPY | +11.1% / 0.63 / −51% | | | |
| EQUAL | +17.3% / 0.90 / −45% | +16.9% / 0.91 / −43% | +17.6% / 0.87 / −49% | +17.3% / 0.89 / −46% |
| **EQUAL FIX10** (the bar) | **+16.6% / 1.02 / −40%** | +16.5% / 1.04 / −34% | +16.6% / 0.96 / −45% | +16.4% / 0.99 / −40% |
| FLOOR TILT, no stop | +17.7% / 0.89 / −45% | +17.5% / 0.92 / −41% | +17.4% / 0.83 / −52% | +18.1% / 0.89 / −46% |
| **FLOOR TILT** | **+17.0% / 1.02 / −40%** | +16.9% / 1.04 / −34% | +16.8% / 0.94 / −46% | +17.0% / 1.00 / −41% |
| DIP tilt only, FIX10 | +17.0% / 1.02 / −40% | +16.8% / 1.04 / −34% | +16.8% / 0.95 / −45% | +16.9% / 1.00 / −40% |
| AVOID tilt only, FIX10 | +16.7% / 1.02 / −40% | +16.5% / 1.03 / −34% | +16.6% / 0.96 / −46% | +16.5% / 0.99 / −41% |

**Judged: FLOOR TILT's Sharpe against EQUAL FIX10's**

| Universe | 2008-2016 | 2017-2026 | Beats in both |
|---|---|---|---|
| A | 1.00 vs 0.99 | 1.08 vs 1.09 | no |
| B | 0.79 vs 0.80 | 1.11 vs 1.14 | no |
| NEW44 | 0.87 vs 0.88 | 1.13 vs 1.12 | no |

**It does not work, even in sample.**
- **Return:** about 0.4 points a year more than EQUAL FIX10 (+0.6 on NEW44).
- **Risk:** the same risk (beta 0.73, volatility 16.8% against 16.4%), the same Sharpe and the same worst drawdown.
- **Turnover:** 45% a year, against equal weight's 4%.
- **Where the gain comes from:** almost all of it is the DIP tilt. The AVOID tilt adds nothing.

## 2. The plateau: 27 settings, all 68, monthly, no stop

Each cell gives Sharpe 2008-16 ; 2017-26. EQUAL's is 0.84 ; 1.18 on this monthly basis. The chosen point is in bold.

| DIP weight, memory \ AVOID weight | 0 | 0.5 | 1 |
|---|---|---|---|
| 1.5, 6m | 0.83 ; 1.12 | 0.83 ; 1.14 | 0.83 ; 1.15 |
| 1.5, 12m | 0.84 ; 1.12 | 0.84 ; 1.14 | 0.84 ; 1.16 |
| 1.5, 24m | 0.86 ; 1.11 | 0.86 ; 1.13 | 0.85 ; 1.15 |
| 2, 6m | 0.82 ; 1.08 | 0.82 ; 1.10 | 0.82 ; 1.12 |
| 2, 12m | 0.84 ; 1.09 | **0.84 ; 1.11** | 0.84 ; 1.13 |
| 2, 24m | 0.86 ; 1.08 | 0.86 ; 1.10 | 0.86 ; 1.12 |
| 3, 6m | 0.80 ; 1.02 | 0.80 ; 1.04 | 0.81 ; 1.06 |
| 3, 12m | 0.84 ; 1.05 | 0.84 ; 1.07 | 0.84 ; 1.08 |
| 3, 24m | 0.87 ; 1.03 | 0.87 ; 1.05 | 0.86 ; 1.07 |

- **No setting beats equal weight's Sharpe in both halves (0 of 27).**
- **The extra return is small and fades:** from +0.1% to +1.8% a year in 2008-2016, and from +0.0% to +0.5% in
  2017-2026.
- **More tilt is worse:** a heavier DIP weight lowers the Sharpe after 2016.

## 3. POST-HOC: the dip names on their own (labelled)

Each cell gives return / Sharpe / worst drawdown ; Sharpe 2008-16 ; 2017-26.

| Book | All 68 | A | B | NEW44 |
|---|---|---|---|---|
| EQUAL FIX10 | +16.6% / 1.02 / −40% ; 0.90 ; 1.15 | +16.5% / 1.04 / −34% ; 0.99 ; 1.09 | +16.6% / 0.96 / −45% ; 0.80 ; 1.14 | +16.4% / 0.99 / −40% ; 0.88 ; 1.12 |
| HALF DIP, FIX10 | +16.4% / 0.95 / −40% ; 0.85 ; 1.05 | +16.9% / 1.00 / −34% ; 1.03 ; 0.97 | +16.1% / 0.87 / −46% ; 0.75 ; 1.00 | +16.9% / 0.94 / −41% ; 0.81 ; 1.08 |
| DIP ONLY, FIX10 | +15.9% / 0.84 / −43% ; 0.76 ; 0.92 | +16.9% / 0.89 / −35% ; 1.02 ; 0.80 | +15.2% / 0.75 / −47% ; 0.67 ; 0.83 | +17.0% / 0.84 / −48% ; 0.72 ; 0.97 |
| DIP ONLY, no stop | +15.8% / 0.72 / −57% ; 0.68 ; 0.76 | +17.2% / 0.80 / −48% ; 0.86 ; 0.74 | +14.2% / 0.62 / −66% ; 0.64 ; 0.60 | +17.6% / 0.75 / −55% ; 0.68 ; 0.82 |

**Concentrating on the dips makes it worse.** About 17 names a month qualify, and holding only them drops the Sharpe
from 1.02 to 0.84. The worst years were sharp: 2015 −28% against −1%, and 2026 +9% against +24%.

## 4. Calendar years, all 68

| Year | EQUAL | EQUAL FIX10 | FLOOR TILT | SPY | Tilt minus EQUAL FIX10 |
|---|---|---|---|---|---|
| 2008 | −25.9% | −27.3% | −27.5% | −34.6% | −0.2pp |
| 2009 | +46.9% | +61.9% | +65.6% | +26.4% | +3.7pp |
| 2010 | +20.6% | +20.0% | +17.5% | +15.1% | −2.5pp |
| 2011 | +7.1% | +8.9% | +9.8% | +1.9% | +0.9pp |
| 2012 | +18.6% | +17.9% | +15.6% | +16.0% | −2.3pp |
| 2013 | +40.9% | +38.9% | +42.0% | +32.3% | +3.1pp |
| 2014 | +21.6% | +18.7% | +18.3% | +13.5% | −0.4pp |
| 2015 | +3.6% | −1.1% | −3.0% | +1.3% | −1.9pp |
| 2016 | +25.3% | +21.9% | +26.2% | +12.0% | +4.3pp |
| 2017 | +29.1% | +28.3% | +27.0% | +21.7% | −1.3pp |
| 2018 | −1.3% | −2.8% | −2.6% | −4.6% | +0.2pp |
| 2019 | +37.6% | +31.3% | +32.7% | +31.2% | +1.4pp |
| 2020 | +20.9% | +23.4% | +25.8% | +18.4% | +2.4pp |
| 2021 | +32.9% | +31.6% | +36.8% | +28.7% | +5.2pp |
| 2022 | −9.2% | −6.9% | −4.8% | −18.2% | +2.0pp |
| 2023 | +23.9% | +18.1% | +18.2% | +26.2% | +0.1pp |
| 2024 | +19.8% | +19.9% | +21.3% | +24.9% | +1.5pp |
| 2025 | +15.3% | +16.3% | +14.2% | +17.7% | −2.0pp |
| 2026 to Dec 4 | +25.3% | +23.7% | +20.2% | +7.6% | −3.5pp |

The tilt beat EQUAL FIX10 in 11 of 19 years, close to a coin flip.

**The worst months (FLOOR TILT ; EQUAL FIX10 ; SPY)**

| Month | FLOOR TILT | EQUAL FIX10 | SPY |
|---|---|---|---|
| 2008-10 | −13.6% | −14.0% | −16.5% |
| 2020-03 | −10.7% | −9.7% | −12.5% |
| 2018-12 | −10.5% | −9.8% | −8.8% |

## 5. The current book (bought 2026-10-05; equal weight is 1.49% a name)

| State | Weight each | Names |
|---|---|---|
| DIP (13) | 2.76% | ACN, NKE, PEP, BMY, CMCSA, ADBE, AWK, CHTR, CRM, EIX, HON, OKE, PG |
| AVOID (15) | 0.69% | LOW, MSFT, SHW, KMI, MAR, SO, INTC, NFLX, SCHW, SPGI, SYK, VMC, WFC, WM, WMB |
| NEUTRAL (39) | 1.38% | the rest |

## Conclusion (hindsight; a hypothesis, never an input)

1. **The EPP, Ratio B and EPS readings add almost nothing to a broad portfolio.** Even in sample, the best use found
   adds about 0.4 points a year at the same Sharpe. The cushion's real edge, a better two-year entry into the same
   stock, is too small and too rare to move a 68-stock book.
2. **Concentrating on them makes things worse.** DIP names only drops the Sharpe from 1.02 to 0.84.
3. **The strategy that held up is the plain one:** equal weight of the broad set with a 10% stop per position. It
   made +16.6% a year with a Sharpe of 1.02 and a worst drawdown of −40%, against SPY's +11.1%, 0.63 and −51%.
   Survivorship flatters the return; the gain in Sharpe and drawdown over plain equal weight held in every half of
   the stocks and of time.
4. **What to do with the readings:** use them to decide *when* to add to a name already wanted (below BEAR, or at the
   floor with EPS still falling). Do not use them to choose the portfolio.

## Limits

- **In sample.** The tilts came from these data. Even so, they failed, which makes the negative result stronger.
- **Survivorship.** All 68 stocks were chosen in 2026, so equal weight's return against SPY is overstated.
- **The stop's cash earns 0%.** T-bill interest would add a little to both stop books alike.
- **Costs** are a flat 0.10% a trade. There are no taxes. Monthly rebalancing of 68 names is assumed to be
  practical.
