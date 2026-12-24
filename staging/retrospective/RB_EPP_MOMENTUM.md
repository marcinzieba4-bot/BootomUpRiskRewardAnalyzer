# RB/EPP MOMENTUM: short-term signals from Ratio B and the EPP distance (HINDSIGHT)

The question: do **weekly changes** in Ratio B or the EPP distance predict the next weeks' returns of the 68 US stocks,
beyond what the price change already says? Earlier studies used their **levels**.

**Read this first.**
- **Hindsight:** every reading is in sample (the same 68 stocks and years as the earlier studies).
- **Fixed before the first run:** the signals, directions, books, pass rule and events, on 2026-12-06, in the
  script's docstring.
- **Post-hoc:** Part 4, labelled, added after the first run passed nothing.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The
  one rule"). The script reads only, and no date was built.

    python3 staging/retrospective/rb_epp_momentum.py            # Parts 1-3 (fixed first)
    python3 staging/retrospective/rb_epp_momentum.py posthoc    # Part 4, POST-HOC

## The signals

Each signal is taken from every weekly model (analysis.json) as published, at lookbacks L of 1, 4 and 13 weeks.
Per-share figures are on one basis across splits.

| Signal | What it measures | Judged as bullish when |
|---|---|---|
| PRICE (control) | log price change | falling at 1 and 4 weeks (reversal), rising at 13 weeks (momentum) |
| GAP | change in log(1 + EPP gap) = PRICE − FLOOR | as PRICE |
| POS | change in the band position z = (P − BEAR)/(BULL − BEAR); Ratio B = z/(1 − z), so z is Ratio B kept finite | as PRICE |
| FLOOR | log change of the EPP floor (EPS × the floor P/E): the fundamental part of the gap | rising |
| BAND | log change of the band midpoint (BEAR + BULL)/2 | rising |
| FLOOR\|PRICE, BAND\|PRICE | the same, less their weekly rank regression on PRICE | rising |

- **The book:** each week, the top third of the 68 by the signal, equal weight, bought at the first close after the
  week's as-of dates.
- **H = 4:** four overlapping cohorts, each held 4 weeks.
- **Costs:** 0.10% of turnover.
- **Benchmark:** EQUAL (all listed names).
- **To pass, every one of these must hold:**
  - the excess is above 0 in all four cells (stock halves A and B × 2008-16 and 2017-26) and on NEW44;
  - t ≥ 2 on all 68;
  - for signals other than PRICE, the book beats the PRICE book of the same lookback in all four cells.

## 1. The 21 signals: none passes

The top third, H = 4, excess over EQUAL in %/yr. IC is the mean weekly Spearman correlation with the next week's return.

| Signal | Direction | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68 (t) | IC 1w (t) | Top − bottom (t) | Passes |
|---|---|---|---|---|---|---|---|---|---|
| PRICE 1w | falling | +0.8 | −2.0 | +1.0 | −0.2 | −0.5 (−0.47) | +0.014 (+2.0) | +1.5 (+0.87) | no |
| PRICE 4w | falling | −2.1 | +0.7 | −0.5 | +1.5 | −0.0 (−0.02) | +0.008 (+1.1) | +2.1 (+0.77) | no |
| PRICE 13w | rising | +1.5 | +0.6 | +2.0 | −0.6 | +1.2 (+0.74) | −0.003 (−0.5) | +0.8 (+0.24) | no |
| GAP 1w | falling | +1.1 | −2.3 | +0.5 | +0.3 | −0.4 (−0.44) | +0.013 (+1.9) | +1.5 (+0.92) | no |
| GAP 4w | falling | −0.8 | +1.6 | −1.9 | +3.3 | +0.3 (+0.22) | +0.009 (+1.5) | +2.8 (+1.09) | no |
| GAP 13w | rising | +1.9 | −2.0 | +4.1 | −1.6 | +0.4 (+0.27) | −0.006 (−1.0) | +0.1 (+0.02) | no |
| POS 1w | falling | +0.2 | −0.9 | −0.8 | −2.4 | −1.0 (−1.24) | +0.013 (+2.2) | +1.7 (+1.13) | no |
| POS 4w | falling | −0.5 | +1.4 | −2.2 | +0.9 | +0.0 (+0.04) | +0.009 (+1.5) | +3.7 (+1.62) | no |
| POS 13w | rising | −2.3 | −2.4 | +4.6 | −2.8 | −0.7 (−0.50) | −0.008 (−1.3) | −0.2 (−0.08) | no |
| FLOOR 1w | rising | −1.6 | −2.3 | +1.0 | −0.6 | −0.5 (−0.54) | −0.004 (−1.0) | +1.3 (+0.77) | no |
| FLOOR 4w | rising | −0.5 | −2.2 | −0.6 | −0.6 | −0.7 (−0.65) | −0.001 (−0.2) | +2.2 (+1.17) | no |
| FLOOR 13w | rising | +1.7 | −1.4 | −0.4 | +0.6 | +0.6 (+0.46) | +0.001 (+0.2) | +0.4 (+0.18) | no |
| BAND 1w | rising | −0.4 | +2.1 | −0.4 | −0.3 | +0.4 (+0.38) | +0.000 (+0.1) | +2.0 (+1.04) | no |
| BAND 4w | rising | +0.5 | +1.3 | −2.4 | −0.0 | +0.3 (+0.23) | +0.007 (+1.5) | +1.7 (+0.73) | no |
| BAND 13w | rising | +1.1 | −0.6 | −0.5 | +0.3 | −0.1 (−0.08) | +0.007 (+1.4) | −0.6 (−0.24) | no |
| FLOOR\|PRICE 1w | rising | −1.0 | −1.7 | −1.8 | −1.5 | −1.6 (−1.61) | −0.003 (−0.8) | −1.1 (−0.69) | no |
| FLOOR\|PRICE 4w | rising | −2.8 | +0.3 | −1.8 | −1.2 | −1.3 (−1.38) | −0.000 (−0.0) | −0.3 (−0.19) | no |
| FLOOR\|PRICE 13w | rising | −0.2 | −0.2 | −1.5 | −2.1 | −0.5 (−0.49) | +0.000 (+0.0) | −1.7 (−0.86) | no |
| BAND\|PRICE 1w | rising | −0.4 | +0.7 | −2.2 | +0.7 | −0.0 (−0.04) | −0.001 (−0.3) | +1.5 (+0.81) | no |
| BAND\|PRICE 4w | rising | −0.6 | +1.2 | −1.6 | +1.3 | −0.0 (−0.02) | +0.008 (+1.6) | +1.6 (+0.74) | no |
| BAND\|PRICE 13w | rising | +1.5 | −0.0 | +0.4 | −0.5 | +0.0 (+0.03) | +0.007 (+1.5) | −0.5 (−0.20) | no |

**Passes: none of 21** (about one expected by chance). The script prints more columns: NEW44, Sharpe, each cell
against the PRICE control, H = 1 and the bottom third.

**Ratio B and EPP-gap momentum mostly repackage price momentum.** The mean weekly rank correlation of each signal with
PRICE at the same lookback:

| Signal | 1w | 4w | 13w |
|---|---|---|---|
| GAP | +0.93 | +0.84 | +0.71 |
| POS (Ratio B) | +0.79 | +0.70 | +0.55 |
| FLOOR | +0.01 | +0.04 | +0.10 |
| BAND | +0.02 | +0.07 | +0.12 |

- **GAP and POS against the PRICE control:** they beat it in at most 3 of the 4 cells (GAP 4w), and mostly in 1 or 2.
- **The fundamental parts are independent of price but say nothing week to week:** FLOOR's and BAND's ICs run from
  −0.004 to +0.008, none with t ≥ 2.
- **The floor rarely moves.** It is unchanged in 94% of name-weeks over 1 week, 80% over 4 weeks and 48% over 13
  weeks; the band midpoint in 69%, 35% and 9%. The book breaks ties alphabetically, so the FLOOR 1w and 4w books
  tested little. Part 4 tests the revisions as events instead.
- **The 1-week IC of the reversal is weak:** PRICE +0.014 (t 2.0) and POS +0.013 (t 2.2). Rebuilt every week (H = 1),
  every book loses to EQUAL after costs, from −0.5% to −4.2% a year.

## 2. Events: none replicates

The excess over EQUAL from the purchase after a crossing in the week just ended. t is across events and optimistic,
because the windows overlap. A cell replicates if |t| ≥ 2 and 2008-16 and 2017-26 have the same sign.

| Event | Count | 1w | 4w | 13w (t) | 13w 2008-16 ; 2017-26 |
|---|---|---|---|---|---|
| E1 below BEAR (Ratio B turns negative) | 327 | −0.01% | −0.09% | −1.33% (−1.17) | −1.4% ; −1.3% |
| E2 back above BEAR | 331 | +0.16% | −0.04% | +0.47% (+0.39) | +0.9% ; −0.1% |
| E3 down to the floor | 626 | −0.04% | +0.14% | +0.33% (+0.42) | −0.3% ; +1.0% |
| E4 back above the floor | 636 | +0.19% | −0.21% | +0.22% (+0.29) | +0.2% ; +0.2% |
| E5 above BULL (Ratio B turns infinite) | 686 | +0.07% | +0.01% | −0.84% (−1.79) | −0.9% ; −0.8% |
| E6 back below BULL | 682 | +0.16% | +0.06% | −0.48% (−0.88) | −0.4% ; −0.5% |

**Replicating: none of 18.**
- **The largest:** a fresh break above BULL lags EQUAL by 0.8% over the next 13 weeks, in both halves, at t −1.79.
- **The median event is worse than the mean in most rows:** the hit rates are 42-53% (the script prints them).

## 3. Now (week of 2026-11-27, purchase 2026-11-30)

- E5, a fresh break above BULL: **PM** only.
- No other crossing this week.

## 4. POST-HOC (added after the first run): revisions as events, and the reversal before costs

**R1. Floor and band revisions as events** (only the names whose floor or band actually moved in the week):

| Event | Count | 1w (t) | 4w (t) | 13w (t) | Replicates |
|---|---|---|---|---|---|
| Floor up ≥ 3% | 1,669 | −0.01% (−0.17) | +0.05% (+0.24) | +0.17% (+0.48) | no |
| Floor up ≥ 10% | 805 | −0.09% (−0.65) | −0.30% (−1.06) | +0.02% (+0.04) | no |
| Floor down ≥ 3% | 981 | +0.32% (+2.18) | +0.02% (+0.06) | +0.95% (+1.81) | 1w only |
| Floor down ≥ 10% | 386 | +0.07% (+0.28) | −0.30% (−0.64) | +0.61% (+0.70) | no |
| Band midpoint up ≥ 5% | 1,343 | −0.12% (−1.21) | −0.08% (−0.36) | +0.31% (+0.69) | no |
| Band midpoint down ≥ 5% | 899 | +0.01% (+0.05) | +0.16% (+0.50) | +1.03% (+1.64) | no |

- **Revisions carry no momentum.** A raised floor is not followed by outperformance at any horizon.
- **The one replication is the opposite of momentum and looks like chance:**
  - It is 1 of 18 tests.
  - The stronger cut (≥ 10%) does not show it.
  - Its median is −0.05% and its hit rate 49%, so a few large rebounds carry the mean.
- **The 13-week column leans contrarian:** names whose floor or band was cut did +0.6% to +1.0% better, against +0.0%
  to +0.3% for the raised ones. Nothing there reaches t 2.

**R2. The 1-week reversal before costs** (H = 1, last week's fallers bought):

| Signal | Gross excess (t) | Weekly turnover | Cost per trade that zeroes it | Net at 0.10% (t) | Gross 2008-16 ; 2017-26 |
|---|---|---|---|---|---|
| PRICE 1w | +3.7% (+2.02) | 134% | 0.053% | −3.3% (−1.80) | +6.1% ; +1.5% |
| GAP 1w | +3.4% (+1.89) | 134% | 0.048% | −3.6% (−2.04) | +5.5% ; +1.4% |
| POS 1w | +2.8% (+1.83) | 134% | 0.040% | −4.2% (−2.74) | +4.1% ; +1.6% |

The weekly reversal is real before costs but small. It decays: +6.1% a year in 2008-2016, +1.5% in 2017-2026. It
needs costs under about 0.05% per trade. Ratio B's and the gap's versions are weaker than plain price.

**R3. Part 1's significant bottom thirds were mostly costs.** In Part 1, the names that rose most (the bottom thirds
of the reversal signals) trail EQUAL with t of −2.2 to −3.2. Before costs:

| Signal | Top gross (t) | Top net | Bottom gross (t) | Bottom net (t) | Weekly turnover |
|---|---|---|---|---|---|
| PRICE 1w | +1.2 (+1.26) | −0.5 | −0.2 (−0.27) | −2.0 (−2.18) | 33% |
| GAP 1w | +1.3 (+1.36) | −0.4 | −0.2 (−0.26) | −1.9 (−2.22) | 33% |
| POS 1w | +0.7 (+0.86) | −1.0 | −1.0 (−1.18) | −2.7 (−3.20) | 33% |
| POS 4w | +1.8 (+1.53) | +0.0 | −1.9 (−1.56) | −3.6 (−2.95) | 33% |
| GAP 4w | +2.1 (+1.49) | +0.3 | −0.7 (−0.56) | −2.5 (−1.89) | 34% |
| FLOOR 4w | +0.3 (+0.34) | −0.7 | −2.0 (−1.86) | −2.8 (−2.59) | 16% |

About 1.7 points a year of each bottom third's shortfall is its own trading (0.8 for FLOOR, at half the
turnover). Before costs no third reaches |t| 2.
The best reading, POS 4w (Ratio B), is +1.8% a year above EQUAL for the top third and −1.9% for the bottom, a spread
of +3.7% at t 1.6.

## Conclusion (hindsight; a hypothesis, never an input)

1. **No short-term momentum signal from Ratio B or the EPP distance works.**
   - 0 of 21 pre-declared signals pass.
   - 0 of 18 events replicate.
   - 1 of 18 post-hoc revision tests replicates, about what chance gives.
2. **Changes in Ratio B or the EPP gap are price changes in disguise.**
   - Their correlation with the price change is 0.55-0.93.
   - They do not beat a plain price signal.
3. **The fundamental part, a moving floor or band, is independent of price but carries no weekly information.**
   - The floor moves in only 6% of name-weeks.
   - When it moves, nothing follows, in either direction.
4. **The only real effect is a weak short-term reversal.**
   - Last week's fallers beat EQUAL before costs by +2.8% to +3.7% a year, t 1.8 to 2.0.
   - The effect has faded since 2017.
   - It needs over 100% weekly turnover, so costs above about 0.05% per trade erase it.
   - Ratio B's version is a slightly worse copy of price's.
5. **The usable information stays in the levels:** where the price sits against the floor and the band, as in
   FLOOR_TILT.md and EPP_RB_EPS.md. Their weekly changes add nothing.

## Limits

- **In sample and hindsight:** the same 68 survivors as every earlier study.
- **Overlapping windows:** event t-statistics are optimistic.
- **Ties:** FLOOR and BAND books break ties alphabetically. At 1 and 4 weeks most names tie, so those books are
  partly arbitrary. Part 4 R1 removes ties by testing only names whose floor or band actually moved.
- **Weekly timing:** the book buys at the first close after the week's latest as-of date. A trader acting on the
  as-of day would trade earlier, which could change the 1-week numbers.
- **Costs:** one flat 0.10% per unit of turnover, with no spread or market impact modelled. R2 shows the break-even
  instead.
