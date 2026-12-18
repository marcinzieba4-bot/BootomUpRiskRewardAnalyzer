# REGIME MOMENTUM: mid- and long-term momentum from Ratio B and the EPP distance, switched by gold, the dollar, the ISM and net liquidity (HINDSIGHT)

RB_EPP_MOMENTUM.md found nothing at 1-13 weeks. This study asks the same question over 26 and 52 weeks, held a
quarter, and lets four macro regimes switch between momentum and reversal.

**Read this first.**
- **What is hindsight:** everything. The 68 stocks and the years are the same as in every earlier study.
- **What was fixed before the first run:** Parts 1-4, on 2026-12-06, in the script's docstring.
- **What is post-hoc:** Part 5, labelled and in sample. It was read from the one map cell that replicated.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The
  one rule"). The script reads only.

    python3 staging/retrospective/regime_momentum.py           # Parts 1-4 (fixed first)
    python3 staging/retrospective/regime_momentum.py posthoc   # Part 5, POST-HOC

## The set-up

- **Signals:** PRICE, GAP (EPP distance), POS (Ratio B's band position), FLOOR (the EPP floor) and BAND (the
  BEAR-BULL midpoint), each over 26 and 52 weeks.
  - PRICE, GAP and POS skip the latest 4 weeks, which avoids the short-term reversal.
  - Momentum means rising is bullish.
- **Book:** the top third of the 68, in 13 overlapping cohorts (each held 13 weeks), so a thirteenth is replaced each
  week. Costs are 0.10% of turnover. The benchmark is equal weight of all listed names (EQUAL).
- **Regimes** (read from data public before each purchase day):

  | Regime | UP when | Source |
  |---|---|---|
  | GOLD | gold futures above their 100-day average | Yahoo GC=F |
  | USD | the dollar index above its 100-day average | Yahoo DX-Y.NYB |
  | ISM | the PMI proxy above its level 3 months earlier | OECD, as in STYLE_SWITCH.md |
  | NETLIQ (new) | net liquidity above the average of its last 20 weekly levels | Fed H.4.1 |

- **Net liquidity** = the Fed's total assets − the Treasury General Account − reverse repos with others, Wednesday
  levels, each used from the Friday after.
  - Sources: data/fed_total_assets_h41.csv, data/fed_tga_h41.csv, data/fed_rrp_others_h41.csv, all from the Fed's
    Data Download Program.

## 1. Unconditional: none of 10 passes

Top third against EQUAL, %/yr.

| Signal | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68 (t) | Top − bottom (t) | Corr. with PRICE |
|---|---|---|---|---|---|---|---|
| PRICE 26w | −1.1 | −0.1 | −1.2 | +3.4 | +0.1 (+0.07) | −0.6 (−0.16) | 1.00 |
| PRICE 52w | −0.1 | −0.4 | −0.6 | +3.7 | +0.9 (+0.48) | +1.4 (+0.35) | 1.00 |
| GAP 26w | −1.8 | −2.9 | +1.1 | +0.0 | −1.0 (−0.73) | −2.7 (−1.01) | 0.64 |
| GAP 52w | −0.2 | −0.1 | +0.8 | +0.6 | +0.5 (+0.35) | −0.5 (−0.18) | 0.50 |
| POS 26w | −2.7 | −1.9 | −0.3 | −3.7 | −2.0 (−1.70) | −3.9 (−1.75) | 0.49 |
| POS 52w | −1.7 | −1.4 | +1.6 | −4.2 | −1.2 (−1.05) | −3.3 (−1.45) | 0.38 |
| FLOOR 26w | +2.2 | −0.9 | −1.4 | +4.0 | +0.3 (+0.28) | +0.6 (+0.29) | 0.14 |
| FLOOR 52w | +3.4 | +0.4 | −6.5 | +4.7 | +0.6 (+0.39) | −0.3 (−0.13) | 0.24 |
| BAND 26w | −0.4 | −0.1 | −1.0 | +4.1 | +1.3 (+1.02) | −0.0 (−0.00) | 0.15 |
| BAND 52w | −0.1 | +3.3 | −2.8 | +5.9 | +2.1 (+1.61) | +3.9 (+1.54) | 0.22 |

- **No momentum at all on its own** in these 68 stocks, price included.
- **Ratio B's momentum (POS) leans the other way.** Names whose Ratio B fell over 6-12 months did slightly better
  (top − bottom −3.9, t −1.75). It is the same pull back toward BEAR that the levels showed in the earlier studies.

## 2. The map: 1 of 40 cells replicates

The spread (top third − bottom third, %/yr) when the regime is UP, less when it is DOWN, with Welch t. A star marks a
cell that replicates: |t| ≥ 2 and the same sign in 2008-16 and 2017-26.

| Signal | GOLD | USD | ISM | NETLIQ |
|---|---|---|---|---|
| PRICE 26w | −6.4 (−0.90) | **−15.9 (−2.22)\*** | +8.1 (+1.14) | −5.8 (−0.82) |
| PRICE 52w | +1.7 (+0.21) | −8.3 (−1.07) | +2.0 (+0.26) | −2.3 (−0.30) |
| GAP 26w | −6.3 (−1.13) | −8.5 (−1.56) | +5.8 (+1.07) | −7.5 (−1.37) |
| GAP 52w | +0.2 (+0.03) | −1.5 (−0.26) | +5.8 (+1.01) | −7.3 (−1.27) |
| POS 26w | −3.6 (−0.78) | −3.6 (−0.82) | +2.2 (+0.49) | −7.7 (−1.72) |
| POS 52w | +1.5 (+0.31) | −4.3 (−0.92) | +2.9 (+0.64) | −4.3 (−0.92) |
| FLOOR 26w | +0.1 (+0.01) | −3.3 (−0.76) | +2.8 (+0.65) | +7.1 (+1.64) |
| FLOOR 52w | +2.4 (+0.47) | −5.0 (−0.98) | −3.4 (−0.67) | +9.2 (+1.73) |
| BAND 26w | +2.6 (+0.52) | +0.6 (+0.12) | +3.3 (+0.67) | +2.0 (+0.41) |
| BAND 52w | +3.1 (+0.59) | −1.1 (−0.22) | −2.0 (−0.39) | +3.0 (+0.58) |

- **The replicating cell:** 26-week price momentum works when the dollar is weak and reverses when it is strong. The
  difference is −15.4 points in 2008-16 and −16.0 in 2017-26. One of 40 is what chance gives, but it agrees with
  REGIME_SELECT.md, where a weak dollar was the risk-on state.
- **Patterns no single cell proves.** The signals are correlated, so these are not independent votes.
  - **The dollar:** 9 of 10 signals trend better when it is weak.
  - **The ISM:** 8 of 10 trend better while it is rising.
  - **Net liquidity splits by signal type.** Price-type momentum (PRICE, GAP, POS) trends better while it drains.
    Fundamental momentum (a rising EPP floor) works better while it grows: +7.1 and +9.2, the same sign in both halves,
    t 1.6-1.7.
  - **Ratio B and the EPP gap add nothing over price in any regime.** Their cells are the same sign as price's and
    weaker.

## 3. The pre-declared strategies: none passes

Each strategy chooses among 20 candidates (each signal's top or bottom third) by regime state.

| Strategy | Judged on | Excess over EQUAL, all 68 (t) | Versus its no-regime control |
|---|---|---|---|
| RM-WF (walk-forward, learns only from the past) | 2008-2026 | −0.7%/yr (−0.58) | worse in all 4 cells |
| RM-SPLIT-GOLD (rule chosen on 2008-16) | 2017-2026 | −1.7% (−0.78) | worse in all 3 |
| RM-SPLIT-USD | 2017-2026 | +1.2% (+0.58) | better only on all 68 |
| RM-SPLIT-ISM | 2017-2026 | −3.4% (−1.93) | worse in all 3 |
| RM-SPLIT-NETLIQ | 2017-2026 | −0.8% (−0.35) | better only on all 68 |
| RM-SPLIT-ALL (all four regimes) | 2017-2026 | −2.4% (−1.13) | worse in all 3 |

- **Learning the switch honestly does not work.** The walk-forward mostly chose 26-week reversal. That was
  2008-2016's best candidate, after the 2009 rebound.
- **The split books fit 2008-16 well (+3 to +6%/yr, t up to 2.8) and then fade.** RM-SPLIT-USD chose reversal when
  the dollar was strong and 52-week (not 26-week) momentum when it was weak. It stayed positive after 2016, but at t
  0.6.

## 4. POST-HOC (in sample, labelled): the dollar momentum switch and a gold-dollar combo

**D1, DOLLAR MOMENTUM.**
- **Rule:** when the dollar is below its 100-day average, hold the 26-week winners (skipping the last 4 weeks). When it
  is above, hold the 26-week losers. Each week a thirteenth of the book is replaced.
- **The plateau holds on price.** It weakens on Ratio B and the EPP gap.

| Variant | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68 (t) | NEW44 |
|---|---|---|---|---|---|---|
| D1: PRICE 26w, dollar 100d | +4.8 | +2.4 | +3.6 | +1.9 | +3.2 (+2.25) | +3.2 |
| dollar 50d | +4.1 | +2.0 | +2.7 | +1.1 | +2.4 (+2.07) | +2.6 |
| dollar 200d | +4.0 | +3.1 | +4.2 | +1.9 | +3.3 (+2.13) | +3.6 |
| PRICE 13w | +2.4 | +1.0 | +3.0 | +2.5 | +2.2 (+1.87) | +2.5 |
| PRICE 52w | +4.0 | +0.7 | +4.6 | −0.5 | +1.9 (+1.31) | +2.1 |
| GAP 26w (EPP distance) | +5.7 | +0.0 | +3.5 | +1.0 | +2.3 (+1.95) | +2.3 |
| POS 26w (Ratio B) | +2.7 | +1.2 | +0.2 | +0.1 | +1.0 (+1.07) | +1.5 |

**The other post-hoc books** (excess over EQUAL, %/yr):

| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68 (t) | 2010-26 only (t) |
|---|---|---|---|---|---|---|
| D1 DOLLAR MOMENTUM | +4.8 | +2.4 | +3.6 | +1.9 | +3.2 (+2.25) | +1.8 (+1.37) |
| D3 RISK AXIS (gold and dollar must agree) | +1.8 | +2.8 | +0.2 | +1.4 | +1.5 (+1.42) | +1.3 (+1.17) |
| D4 NETLIQ FLOOR (rising floor while liquidity grows) | +3.1 | +1.7 | −3.8 | +3.5 | +1.1 (+1.17) | +1.4 (+1.32) |
| VOL SWITCH (GOLD_SWITCH.md's rule, weekly) | +4.3 | +3.7 | +7.2 | +4.8 | +4.6 (+2.55) | +3.1 (+1.80) |
| **D5 COMBO: D1 + VOL SWITCH, 50/50** | +4.5 | +3.1 | +5.4 | +3.3 | **+3.9 (+3.14)** | **+2.5 (+2.18)** |

- **D2, D1 as long/short** (long its third, short the opposite third): +5.3%/yr (t 2.11) gross of borrowing costs.
  Its Sharpe is only 0.48.
- **D1 and the VOL SWITCH are different bets.** Their weekly excesses correlate only +0.22:
  - D1 switches between winners and losers on the dollar;
  - the VOL SWITCH switches between volatile and calm names on gold.
- **The COMBO is the only book whose edge survives without 2009 at t ≥ 2.**

**The weekly path, all 68** (CAGR, volatility, Sharpe, worst drawdown):

| Book | 2008-2026 | 2008-2016 | 2017-2026 |
|---|---|---|---|
| EQUAL | +17.3%, 19%, 0.92, −45% | +16.1%, 21%, 0.81, −45% | +18.3%, 18%, 1.04, −36% |
| SPY | +11.1%, 19%, 0.65, −51% | +7.6%, 20%, 0.46, −51% | +14.3%, 17%, 0.85, −33% |
| D1 DOLLAR MOMENTUM | +20.4%, 22%, 0.95, −45% | +20.4%, 25%, 0.87, −45% | +20.3%, 19%, 1.05, −35% |
| VOL SWITCH | +21.9%, 23%, 0.99, −41% | +21.3%, 24%, 0.91, −41% | +22.5%, 21%, 1.08, −39% |
| **D5 COMBO** | **+21.3%, 22%, 0.99, −43%** | +21.0%, 24%, 0.90, −43% | +21.5%, 20%, 1.10, −37% |
| D4 NETLIQ FLOOR | +18.4%, 20%, 0.94, −43% | +15.1%, 23%, 0.73, −43% | +21.5%, 18%, 1.20, −31% |

**By year, the COMBO against EQUAL** (return points):

| Period | Years | Points |
|---|---|---|
| 2008-2010 | 2008, 2009, 2010 | +2.2, +39.6, +3.0 |
| 2011-2016 | 2011, 2012, 2013, 2014, 2015, 2016 | −10.5, +6.0, −4.8, +4.4, +0.5, +16.3 |
| 2017-2021 | 2017, 2018, 2019, 2020, 2021 | +1.2, +9.0, +0.1, +6.9, −3.6 |
| 2022-2026 | 2022, 2023, 2024, 2025, 2026 | −2.4, +5.7, +2.6, +5.7, +6.7 |

- **Wins:** 15 of 19 years.
- **The worst years:** 2011 (−10.5), when the dollar and gold whipsawed, and 2013 (−4.8), when calm names lagged.

## 5. Now (data to 2026-12-04; purchase 2026-11-30)

**States:**
- Dollar UP (strong);
- gold DOWN;
- ISM UP;
- net liquidity DOWN.

All four read risk-off except the ISM.

| Book | New cohort this week |
|---|---|
| D1 (dollar strong, so the 26-week losers) | ADBE, AMD, EIX, HON, IBM, INTC, META, NEM, NFLX, SYK |
| VOL SWITCH (gold weak, so the calmest third) | AWK, AXP, ETR, MMM, MNST, PG, SBUX, WFC, WM, WMB |
| D4 (net liquidity falling) | EQUAL |
| Pre-declared RM-WF | FLOOR 52w bottom: AWK, DOW, META, MMM, MRNA, PG, PM, PYPL, TMO, UPS |

## Conclusion (hindsight; a hypothesis, never an input)

1. **Momentum built from Ratio B or the EPP distance does not work at any horizon tested, 1 to 52 weeks, with or
   without regimes.**
   - Their changes mostly track price.
   - Wherever they differ from price, they are weaker.
   - Ratio B's own drift leans toward reversal, not momentum.
2. **Plain price momentum has no edge in these 68 stocks on its own.** It does depend on the dollar: it trends when
   the dollar is weak and reverses when it is strong. That cell held in both halves of time, but it was found by
   looking (1 of 40).
3. **Honestly learned regime switching failed.**
   - The walk-forward and the 2008-16-trained books gave nothing after 2016.
   - The post-hoc rules look good partly because they were read from the same years.
4. **The best candidate strategy is the COMBO: half the dollar momentum switch, half the gold volatility switch.**
   - +21.3%/yr, Sharpe 0.99, against EQUAL's +17.3%, 0.92 and SPY's +11.1%, 0.65.
   - Positive in every cell, t 3.1 in sample, t 2.2 without 2009.
   - It does not cut drawdowns (−43%).
   - It is a hypothesis to watch from 2026-12-06 on, not a proven edge.
5. **Net liquidity** was the weakest regime for switching. The one hint, rising-floor stocks while liquidity grows,
   did not hold in stock half B in 2008-2016.

## Limits

- **Survivorship:** the 68 were chosen in 2026. That inflates the volatile and the winning names, and with them both
  switches.
- **Overlap:** the map's t-statistics are optimistic, since regimes persist and cohorts overlap.
- **Post-hoc:** D1, D3, D4 and the COMBO were all chosen after seeing the map, and the COMBO after seeing D1. The
  honest record is Part 3.
- **The 2009 rebound** supplies much of each switch's full-period edge: it adds 38-41 points in one year.
- **No stops:** the weekly engine models none. ROBUST_SEARCH.md's 10% stop per position is the one rule that held up
  earlier, and it could be layered on.
- **Costs and data vintage:** a flat 0.10% per unit of turnover, with no borrow cost for D2. The Fed series are the
  current vintage (H.4.1 is rarely revised).
