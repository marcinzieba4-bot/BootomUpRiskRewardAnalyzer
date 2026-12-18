# GOLD LONG/SHORT: the gold switch as long/short books (HINDSIGHT)

GOLD_SWITCH.md holds one third of the 68 US stocks, chosen by gold's trend:
- **Gold above its 100-day average:** the most volatile third (the favoured side).
- **Gold below it:** the calmest third.

This study adds the other side, a short position in the opposite third, in four forms. Each form is tested against a
static control with no timing.

**Read this first.**
- **What is hindsight:** the signal is GOLD_SWITCH.md's, so it is in sample except that gold's direction was chosen on
  2008-2016 alone.
- **What was fixed before the first run:** the four books, their controls and the pass rules, on 2026-12-06, in the
  script's docstring.
- **What is post-hoc:** section 5, labelled.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The one
  rule"). The script reads only.

    python3 staging/retrospective/long_short.py                  # every table
    python3 staging/retrospective/long_short.py --json out.json  # also the chart data

## The books

Each month, at gold_switch.py's purchase date, every book is rebalanced to its target notionals per dollar of capital.
It then drifts until the next month.

| Book | Long | Short | Stops |
|---|---|---|---|
| LS-DOLLAR | the favoured third, 100% | the other third, 100% | none |
| LS-BETA | the favoured third, 100% | the other third at β(long) / β(short), clipped to 50-200% | none |
| LS-SPY | the favoured third, 100% | SPY at β(long), clipped to 30-150% | none |
| 130/30 | the favoured third, 130% | the other third, 30% | 10% on each long position |

**Betas:** each leg's beta is the mean of its names' 252-day betas against SPY, from daily total returns before the
purchase day.

**Costs:**
- 0.10% of each name's change in signed position, so flipping a name from long to short pays for both legs;
- two trades per stop;
- a 0.5% a year borrow fee on short notional.

**No interest on cash.** No interest is counted on cash or short proceeds, so each long/short return is close to an
excess return.

**Controls (fixed before the run):**
- **For LS-DOLLAR and LS-BETA: STATIC H-L,** always long the high third and short the low third. The switch spends
  61.5% of months risk-on, so its average position is 0.23 x STATIC H-L, which has the same Sharpe. The switch's
  timing adds value only if it beats STATIC H-L.
- **For LS-SPY: MIX-SPY,** gold_switch.py's static mix (62% high third, 38% low third, every month) held long, with
  SPY short at its beta.
- **For 130/30: the long-only GOLD SWITCH.**

**Pass rules (fixed before the run):**
- **LS-DOLLAR, LS-BETA and LS-SPY pass if:**
  - the return is above 0 in all four cells (stock halves A and B, each in 2008-2016 and 2017-2026) and on NEW44;
  - t ≥ 2 on all 68;
  - the Sharpe beats the control's in all four cells.
- **130/30 passes if** its Sharpe beats GOLD SWITCH's in both halves on A, B and NEW44.

## 1. The books, all 68, 2008-01-07 to 2026-12-04

Each result cell gives return / Sharpe / worst drawdown.

| Book | Result | Volatility | Beta | Correlation with SPY | t | 2008-16 | 2017-26 |
|---|---|---|---|---|---|---|---|
| **LS-SPY** | **+9.8% / 0.97 / −18%** | 10.2% | +0.03 | +0.05 | 4.20 | +10.9% / 1.12 / −17% | +8.8% / 0.85 / −18% |
| LS-DOLLAR | +11.3% / 0.65 / −49% | 19.4% | +0.18 | +0.18 | 2.82 | +9.9% / 0.57 / −49% | +12.6% / 0.73 / −29% |
| LS-BETA | +8.6% / 0.56 / −47% | 17.6% | +0.05 | +0.06 | 2.43 | +3.9% / 0.31 / −47% | +13.1% / 0.76 / −26% |
| 130/30 | +26.3% / 1.11 / −32% | 23.6% | +0.80 | +0.67 | 4.82 | +23.6% / 0.98 / −32% | +28.8% / 1.24 / −26% |
| STATIC H-L (control) | +12.2% / 0.69 / −37% | 19.5% | +0.57 | +0.58 | 2.99 | +10.0% / 0.57 / −37% | +14.3% / 0.80 / −24% |
| STATIC L-H | −15.9% / −0.77 / −98% | 20.0% | −0.57 | −0.57 | −3.34 | −14.2% / −0.63 / −82% | −17.5% / −0.91 / −87% |
| MIX-SPY (control) | +7.5% / 1.04 / −12% | 7.2% | +0.08 | +0.23 | 4.53 | +9.2% / 1.27 / −7% | +6.0% / 0.84 / −12% |
| GOLD SWITCH (long-only) | +23.4% / 1.13 / −29% | 20.5% | +0.82 | +0.80 | 4.91 | +21.1% / 0.99 / −29% | +25.4% / 1.27 / −26% |
| SPY | +11.1% / 0.63 / −51% | 19.7% | +1.00 | +1.00 | 2.74 | +7.5% / 0.45 / −51% | +14.4% / 0.83 / −34% |

**LS-BETA's short leg:**
- median 173% of capital;
- 200% (the cap) in risk-on months, when it is short the calm third, whose beta is low;
- 53% in risk-off months, when it is short the volatile third.

LS-SPY's median short is 124%.

## 2. The pass rules: none passes

Sharpe, book against its control, by stock half and time half.

| Book (control) | A 2008-16 | A 2017-26 | B 2008-16 | B 2017-26 | Return > 0 in every cell and NEW44 | t | Passes |
|---|---|---|---|---|---|---|---|
| LS-DOLLAR (STATIC H-L) | **0.30 vs 0.79** | 0.68 vs 0.34 | 0.70 vs 0.34 | **0.61 vs 0.95** | yes (+4.1% to +15.7%) | 2.82 | no |
| LS-BETA (STATIC H-L) | **0.14 vs 0.79** | 0.55 vs 0.34 | 0.41 vs 0.34 | **0.71 vs 0.95** | yes (+0.9% to +13.2%) | 2.43 | no |
| LS-SPY (MIX-SPY) | **0.98 vs 1.38** | 0.65 vs 0.44 | 0.89 vs 0.73 | **0.73 vs 0.74** | yes (+6.9% to +12.2%) | 4.20 | no |
| 130/30 (GOLD SWITCH) | **1.00 vs 1.07** | **1.12 vs 1.16** | 0.90 vs 0.89 | **1.15 vs 1.21** | | | no |

130/30 on NEW44: 0.93 vs 0.95 in 2008-16 and 1.14 vs 1.21 in 2017-26.

**Every long/short book makes money in every cell, but none beats its no-timing control in all four.**
- **130/30:** it adds return (+26.3% against +23.4%) at proportionally more risk, so its Sharpe is a little lower than
  the long-only switch's.

Each cell below gives return / Sharpe / worst drawdown.

| Book | All 68 | A | B | NEW44 |
|---|---|---|---|---|
| LS-SPY | +9.8% / 0.97 / −18% | +8.8% / 0.80 / −24% | +10.7% / 0.81 / −23% | +9.4% / 0.81 / −27% |
| LS-DOLLAR | +11.3% / 0.65 / −49% | +8.5% / 0.51 / −59% | +13.5% / 0.66 / −50% | +9.9% / 0.55 / −57% |
| LS-BETA | +8.6% / 0.56 / −47% | +5.7% / 0.38 / −48% | +10.0% / 0.56 / −59% | +6.8% / 0.43 / −55% |
| 130/30 | +26.3% / 1.11 / −32% | +24.6% / 1.06 / −31% | +27.0% / 1.02 / −37% | +25.2% / 1.03 / −31% |
| STATIC H-L | +12.2% / 0.69 / −37% | +9.5% / 0.55 / −40% | +12.9% / 0.63 / −48% | +11.5% / 0.62 / −43% |
| MIX-SPY | +7.5% / 1.04 / −12% | +7.1% / 0.92 / −16% | +7.3% / 0.73 / −20% | +7.8% / 0.90 / −16% |
| GOLD SWITCH | +23.4% / 1.13 / −29% | +22.3% / 1.11 / −25% | +23.8% / 1.04 / −39% | +22.9% / 1.07 / −33% |

## 3. By period, all 68

Each cell gives return / Sharpe / worst drawdown.

| Book | 2008-2009 | 2010-2016 | 2017-2026 |
|---|---|---|---|
| LS-SPY | +26.9% / 1.68 / −10% | +6.8% / 0.90 / −17% | +8.8% / 0.85 / −18% |
| LS-DOLLAR | +56.4% / 1.63 / −24% | −0.6% / 0.04 / −49% | +12.6% / 0.73 / −29% |
| LS-BETA | +24.2% / 1.00 / −19% | −1.3% / −0.03 / −47% | +13.1% / 0.76 / −26% |
| 130/30 | +50.9% / 1.30 / −27% | +16.8% / 0.89 / −32% | +28.8% / 1.24 / −26% |
| STATIC H-L | +20.9% / 0.77 / −37% | +7.1% / 0.51 / −34% | +14.3% / 0.80 / −24% |
| MIX-SPY | +18.6% / 1.59 / −7% | +6.7% / 1.20 / −7% | +6.0% / 0.84 / −12% |
| GOLD SWITCH | +33.3% / 1.04 / −29% | +17.9% / 1.04 / −24% | +25.4% / 1.27 / −26% |

As in GOLD_SWITCH.md, the timing works in 2008-2009 and 2017-2026 and fails in 2010-2016. Without a long market leg to
carry it, the failure shows: the dollar-neutral book made nothing over those seven years and fell 49%.

## 4. Calendar years, all 68

| Year | LS-DOLLAR | LS-BETA | LS-SPY | 130/30 | GOLD SWITCH | STATIC H-L | SPY |
|---|---|---|---|---|---|---|---|
| 2008 | +38.8% | +6.5% | +14.1% | −10.1% | −17.0% | −17.2% | −34.6% |
| 2009 | +75.4% | +44.5% | +40.7% | +152.0% | +113.3% | +76.2% | +26.4% |
| 2010 | +6.6% | +5.0% | +9.5% | +26.6% | +25.0% | +21.5% | +15.1% |
| 2011 | −27.6% | −37.9% | −12.6% | −19.3% | −11.0% | −24.2% | +1.9% |
| 2012 | +13.4% | +19.4% | +11.7% | +25.7% | +22.1% | +7.2% | +16.0% |
| 2013 | −18.4% | −8.4% | +1.4% | +21.0% | +28.8% | +25.2% | +32.3% |
| 2014 | −2.2% | −3.7% | +5.9% | +19.7% | +20.8% | −0.6% | +13.5% |
| 2015 | +3.0% | +5.5% | +3.4% | +3.5% | +3.3% | +2.8% | +1.3% |
| 2016 | +33.7% | +26.3% | +33.1% | +53.7% | +44.6% | +27.6% | +12.0% |
| 2017 | −2.7% | +0.6% | +2.8% | +21.3% | +22.4% | +7.2% | +21.7% |
| 2018 | +11.0% | +23.9% | +15.0% | +5.8% | +3.6% | +0.9% | −4.6% |
| 2019 | +13.4% | −0.8% | +5.2% | +38.1% | +36.5% | +13.9% | +31.2% |
| 2020 | +18.0% | +18.9% | +7.6% | +41.5% | +36.0% | +17.9% | +18.4% |
| 2021 | −5.1% | +13.3% | +11.3% | +34.5% | +36.4% | +21.6% | +28.7% |
| 2022 | −14.8% | −9.3% | +5.0% | −17.0% | −13.7% | −12.5% | −18.2% |
| 2023 | +49.7% | +45.1% | +14.1% | +59.9% | +45.2% | +49.7% | +26.2% |
| 2024 | +3.9% | −13.2% | −8.8% | +25.2% | +23.8% | +3.9% | +24.9% |
| 2025 | +23.4% | +19.1% | +2.0% | +35.0% | +27.2% | +23.4% | +17.7% |
| 2026 to Dec 4 | +43.7% | +49.6% | +38.9% | +62.4% | +48.8% | +26.5% | +7.6% |

**Years with a positive return:**
- LS-SPY: 17 of 19;
- LS-DOLLAR and LS-BETA: 13 of 19 each.

**The five worst months for each book (the book's return, then SPY's):**

| Book | Worst months |
|---|---|
| LS-DOLLAR | 2021-02 −14.7% (+2.8%); 2022-04 −12.0% (−8.8%); 2011-09 −11.8% (−6.9%); 2026-08 −11.0% (+2.7%); 2013-05 −10.1% (+2.4%) |
| LS-BETA | 2020-07 −11.2% (+5.9%); 2009-06 −10.8% (−0.1%); 2022-04 −10.8% (−8.8%); 2011-12 −10.4% (+1.0%); 2011-09 −10.2% (−6.9%) |
| LS-SPY | 2020-07 −7.4% (+5.9%); 2020-03 −6.0% (−12.5%); 2009-06 −4.6% (−0.1%); 2011-09 −4.0% (−6.9%); 2022-09 −3.9% (−9.2%) |

Most of the dollar-neutral book's worst months came in calm or rising markets. In those months, a book that was short
the volatile stocks was caught in their rallies.

## 5. POST-HOC (added after the first run): the timing part alone

This splits each book into its static part and its timing part, day by day:
- LS-DOLLAR minus 0.23 x STATIC H-L;
- LS-SPY minus MIX-SPY.

| Timing part | Stocks | Return a year | Sharpe | t | Sharpe 2008-16 ; 2017-26 |
|---|---|---|---|---|---|
| LS-DOLLAR's | All 68 | +8.0% | 0.51 | 2.20 | 0.45 ; 0.56 |
| LS-DOLLAR's | A | +5.9% | 0.39 | 1.69 | 0.12 ; 0.63 |
| LS-DOLLAR's | B | +9.8% | 0.53 | 2.30 | 0.65 ; 0.41 |
| LS-DOLLAR's | NEW44 | +6.7% | 0.42 | 1.83 | 0.38 ; 0.47 |
| LS-SPY's | All 68 | +2.1% | 0.30 | 1.32 | 0.22 ; 0.38 |
| LS-SPY's | A | +1.5% | 0.21 | 0.93 | −0.08 ; 0.48 |
| LS-SPY's | B | +3.1% | 0.36 | 1.57 | 0.48 ; 0.25 |
| LS-SPY's | NEW44 | +1.4% | 0.20 | 0.89 | 0.12 ; 0.28 |

**The gold timing is real but weak.**
- **Dollar-neutral:** the timing earns about 6-10% a year with a Sharpe of 0.4-0.5. It is positive in every stock set
  and both halves, but t ≥ 2 only on all 68 and half B.
- **Market-hedged:** the timing adds about 2% a year (t 1.32). Most of LS-SPY's return is the static mix of the 68
  beating SPY, and survivorship inflates that.

## 6. Now (data to 2026-12-04; purchase 2026-12-07)

Gold is below its 100-day average, so every book is long the calm third and short the volatile third.

- **Long, 23 names (beta 0.20):** AAPL, AWK, AXP, BMY, CB, ETR, JPM, KMI, MAR, MNST, NEE, PEP, PFE, PG, SBUX, SCHW, SO,
  UNP, V, WFC, WM, WMB, WMT.
- **Short, 23 names (beta 1.15):** ACN, ADBE, AMD, AVGO, CAT, CHTR, CRM, CTVA, DOW, EIX, F, IBM, INTC, LYB, META, MRNA,
  MU, NEM, NKE, NVDA, PYPL, RCL, UNH.

| Book | Long | Short | Net beta now |
|---|---|---|---|
| LS-DOLLAR | 100% | 100% of the short list | −0.95 |
| LS-BETA | 100% | 50% (the floor of its clip) | −0.37 |
| LS-SPY | 100% | 30% SPY (the floor of its clip) | −0.10 |
| 130/30 | 130% | 30% of the short list | −0.08 |

**The book is net short the market now.** The calm third's beta is unusually low today, and the clips stop the short
leg from shrinking further. So the dollar- and beta-neutral books are not market-neutral at the moment: they are bets
against a rally in the volatile names.

## Conclusion (hindsight; a hypothesis, never an input)

1. **Shorting does not improve the gold switch.** No long/short form passed its pre-declared test.
   - The best Sharpe on all 68 is still the long-only switch (1.13), with 130/30 next (1.11).
   - The market-neutral forms are lower: hedged against SPY 0.97, dollar-neutral 0.65, beta-neutral 0.56.
2. **The best market-neutral version is long the favoured third, short SPY at its beta.**
   - It made +9.8% a year with a Sharpe of 0.97, a −18% worst drawdown, almost no beta, and a gain in 17 of 19 years.
   - Its static control, with no timing, made +7.5% with a Sharpe of 1.04 and a −12% worst drawdown. So it is mostly
     the 68 stocks beating SPY, flattered by survivorship, not the gold signal.
3. **The timing itself is a weak edge.** Its Sharpe is about 0.5 on its own, and it lost money in 2010-2016. As a pure
   pair (long one third, short the other), it suffers 49% drawdowns and loses in rallies of the volatile names, such as
   2013, 2021 and August 2026.
4. **If you want the signal, keep it long-biased:** the long-only switch, or 130/30 at most.

## Limits

- **Survivorship cuts both ways here.** The 68 survivors' volatile third did unusually well. That flatters every long
  leg in it and the STATIC H-L control, hurts every short of it (STATIC L-H lost 98%), and inflates every book's return
  against SPY.
- **Simplified costs.** No interest is counted on cash or short proceeds. Real margin rules are not modelled. The
  borrow fee is a flat 0.5%, though hard-to-borrow names would cost more.
- **No stops on the shorts.** Short legs have no stop, and the legs drift through the month.
- **Few, persistent calls.** The timing is about 50 calls, so the t-statistics overstate the evidence.
