# Choosing within the bull set on all 182 stocks (HINDSIGHT)

**Status: run.** Sections 1–5 were written and committed (e00a2d8fa98) before any result existed. Section 6 has
the results; everything in it beyond the test of section 4 is post-hoc.

Code: `bull_selection_182.py` (`compute OUT.json`, then `report OUT.json`). It uses the LiquidityBulls engine on the 182
US-dollar series (`RETRO_UNIVERSE=wide182`).

The repository's one rule applies: nothing here enters a model, a fact sheet, a builder or a method rule. Results are
labels and hypotheses.

## 1. The owner's request, and the hindsight in it

The owner asked for three things:

- the strategy must use the **whole 182-stock set**, not the original 68, which were picked arbitrarily;
- it should **select within the bull set**, for example the 10 with the strongest momentum;
- it should find a rule that improves the selection.

The baseline is LiquidityBulls' rules on all 182 stocks: every bull, with both filters and the 10% stop. Since 2019 it
returned +11.7% a year with a −14.6% worst drawdown (`LIQUIDITY_BULLS_WIDE.md`).

**What is already known, and so carries hindsight:**

- **Concentration.** `LIQUIDITY_BULLS_WIDE.md` 6.5 found that the top 10 by composite beat all bulls since 2017 on four
  of five stock sets.
- **Era dependence.** Selection by the composite worked in 2017–2026 and failed in 2008–2016.
- **The liquidity signal is trusted from 2019** (the owner, `LONG_SHORT_2019.md`).

Trying nine rules invites a lucky winner. The guard is in section 4: a rule must win in both eras and on both halves
of the stock list, not just in the best period.

## 2. The candidate rules (fixed here; nothing is added after the run)

Each month, on the 182 stocks:

1. Take the **bull set**: the stocks whose first model of the month has a composite (`metrics.proxy_composite`) of at
   least 2.375.
2. Rank the bulls by the rule's reading and keep the **top 10**, equal weight.
3. Fallbacks:
   - With 10 bulls or fewer, hold all of them.
   - With fewer than three bulls, use LiquidityBulls' own fallback (the top third by composite).
   - A bull with no reading ranks last.
   - Ties are broken by composite, then by ticker.

The readings are point in time, from `pattern_search_24.features` on the model's own as-of date:

| Rule | Keeps the 10 bulls with |
|---|---|
| **MOM** | the highest 12-1 month momentum (price change from 12 months to 1 month before the as-of date) |
| MOM12 | the highest 12-month price change |
| HIGH | the price closest to its 52-week high |
| FUND | the highest composite (ties broken by `adj_composite`) |
| LOWVOL | the lowest 1-year volatility |
| EPSG | the highest latest-quarter EPS growth (`eps_q` against `eps_q_prior` in the fact sheet, capped at ±300%) |
| CHEAP | the lowest P/E percentile against the stock's own history |
| GAP | the largest valuation gap (`metrics.adj_gap`: fundamentals' composite less the composite the price implies) |
| QM | the best average of two percentile ranks within the bull set: composite and 12-1 momentum |

**Everything else is LiquidityBulls v1:**

- the last three monthly sets held together;
- the 10% stop and 0.10% costs;
- both filters: BAND25 liquidity UP and SPY above its 200-day average, cash at fed funds otherwise.

**Formation:** first Friday, from the models dated by the 7th (`RETRO_FORM=first7`). The as-run formation is a
sensitivity.

## 3. Windows and stock halves

| Window | Use |
|---|---|
| 2008–2018 | Ungated only: a selection rule should not need the liquidity signal to pick well |
| **2019–2026** | Ungated and gated (the owner trusts the liquidity signal from 2019) |

**Stock halves:**

- W182-A: the 182 tickers sorted, every other one starting with the first.
- W182-B: the rest.
- In a half, the rule keeps the top **5** (half of 10).

## 4. The test, fixed in advance

A rule is **robust** only if it passes all four checks against "all bulls" (the LiquidityBulls rules on the same
stocks):

| | Check | Pass if |
|---|---|---|
| **R1** | Ungated, 2008–2018 | It returns more a year than all bulls |
| **R2** | Ungated, 2019–2026 | It returns more a year than all bulls |
| **R3** | Both filters, 2019–2026, W182 | Its return ÷ max drawdown is at least all bulls', **and** its return a year is at least all bulls' |
| **R4** | Both filters, 2019–2026, each half | It returns more a year than all bulls, in **both** W182-A and W182-B |

**The choice:**

- Among the robust rules, the one with the highest return ÷ max drawdown under both filters over 2019–2026 is proposed
  as **LiquidityBulls v2 (182 stocks)**, for the owner to paper-track.
- If no rule is robust, the v1 rules on all 182 stocks stay.
- The best 2019–2026 rule is reported in any case, as a hypothesis only.

## 5. Explorations (post-hoc labels)

These are named in advance, and every result is a hypothesis:

- 5, 15 and 20 names in place of 10;
- the liquidity filter alone, and the trend filter alone;
- the as-run formation;
- risk statistics from 2019 for the proposed rule (or the best rule), with calendar years;
- the rule's picks now, from each series' latest model.

---

## 6. Results

First-Friday formation, prices to 2026-12-24, after costs. "Both filters" means liquidity UP and SPY above its 200-day
average. Tables: `bull_selection_182.py report OUT.json`.

### 6.1 The test (pre-declared): one robust rule, EPSG

| Rule | R1 ungated 2008–18 | R2 ungated 2019–26 | R3 both filters 2019–26: return ÷ max DD (return) | R4 halves A, B | Robust |
|---|---|---|---|---|---|
| All bulls (baseline) | +11.2% | +19.6% | 0.97 (+11.8%) | +12.2%, +11.4% | |
| MOM | +8.8% ✗ | +34.5% ✓ | 1.44 (+19.0%) ✓ | +16.8%, +21.1% ✓ | no |
| MOM12 | +10.1% ✗ | +33.8% ✓ | 1.38 (+19.2%) ✓ | +17.9%, +20.2% ✓ | no |
| HIGH | +8.7% ✗ | +16.9% ✗ | 1.02 (+12.0%) ✓ | +11.6%, +11.8% ✗ | no |
| FUND | +9.6% ✗ | +21.1% ✓ | 1.47 (+14.5%) ✓ | +14.7%, +13.0% ✓ | no |
| LOWVOL | +8.7% ✗ | +11.3% ✗ | 0.72 (+7.8%) ✗ | +8.3%, +6.9% ✗ | no |
| **EPSG** | **+15.0% ✓** | **+27.4% ✓** | **1.43 (+16.1%) ✓** | **+17.5%, +12.0% ✓** | **YES** |
| CHEAP | +14.3% ✓ | +15.5% ✗ | 0.47 (+9.9%) ✗ | +7.4%, +12.0% ✗ | no |
| GAP | +12.0% ✓ | +21.3% ✓ | 0.94 (+15.2%) ✗ | +10.5%, +16.0% ✗ | no |
| QM | +9.6% ✗ | +28.8% ✓ | 1.51 (+17.5%) ✓ | +19.0%, +13.0% ✓ | no |

**EPSG** keeps the 10 bulls with the highest latest-quarter EPS growth. It is the only rule that beat all bulls in both
eras without the filters. By the rule of section 4 it is proposed as **LiquidityBulls v2 (182 stocks)**, for paper
tracking.

**The caveat: the as-run formation.** There, EPSG passes R1–R3 but misses R4 in half B by 0.2 points a year (+10.8%
against +11.0%), and no rule is robust. Its edge is real in both eras ungated, but thin on one half of the stocks
under the filters.

### 6.2 Momentum and the composite: big since 2019, and lost before

| Rule | Ungated 2008–2018 | Ungated 2019–2026 | Both filters 2019–2026 |
|---|---|---|---|
| All bulls (baseline) | +11.2% | +19.6% | +11.8% / −12.2% |
| MOM (the owner's example) | +8.8% | +34.5% | +19.0% / −13.2% |
| QM (composite + momentum) | +9.6% | +28.8% | +17.5% / −11.6%, ratio 1.51, the best |
| FUND (composite) | +9.6% | +21.1% | +14.5% / −9.8%, the shallowest drawdown |

All three lost to all bulls in 2008–2018. This is the era dependence found before (`LIQUIDITY_BULLS_WIDE.md` 6.5).
MOM's 2026 (+55%) rests on a few large moves: MRNA's 12-1 momentum is +765% on its latest model.

**The others:**

- **LOWVOL, HIGH and CHEAP** did not help.
- **CHEAP and GAP** won before 2019 and lost after.

### 6.3 EPSG in detail (post-hoc)

**Size** (both filters, 2019–2026, return ÷ max drawdown; ungated 2008–2018 return in brackets):

| 5 names | 10 names | 15 names | 20 names | All bulls |
|---|---|---|---|---|
| 1.23 (+18.3%) | 1.43 (+15.0%) | 1.47 (+12.3%) | 1.24 (+12.3%) | 0.97 (+11.2%) |

The rule beat all bulls at every size, in both measures.

**Risk from 2019-01-02, both filters:**

| | EPSG top 10 | All bulls (v1 rules, 182) |
|---|---|---|
| Return a year | **+16.1%** | +11.7% to +11.8% |
| Total | +228% | +143% |
| Volatility | 10.7% | 8.1% |
| Sharpe (no risk-free) | **1.45** | 1.42 |
| Worst drawdown | −11.2% (2020-01-17 → 02-28) | −12.2% |
| Return ÷ max DD | **1.43** | 0.97 |
| Worst month | −6.9% | −8.4% |
| Months up | 83% | 84% |

**Calendar years, both filters (EPSG against all bulls):**

| Year | EPSG | All bulls | Year | EPSG | All bulls |
|---|---|---|---|---|---|
| 2019 | +8.3% | +6.3% | 2023 | +17.9% | +19.0% |
| 2020 | +11.0% | +1.5% | 2024 | +15.8% | +16.2% |
| 2021 | +11.7% | +25.6% | 2025 | +23.4% | +14.0% |
| 2022 | +3.7% | −2.0% | 2026 | +39.8% | +15.9% |

EPSG trailed in 2021, 2023 and 2024. Its gains came in 2020, 2022, 2025 and 2026, so the edge is uneven.

**Gates.** With the trend filter alone, EPSG gave +19.6% / −16.6% / 1.18 since 2019.

### 6.4 The picks now (latest models; the book is in cash while liquidity is DOWN)

| Rule | Top 10 among 90 bulls |
|---|---|
| **EPSG** | MU, VLO, BAX, SRE, OXY, APA, AVGO, LYB, CVX, SHEL |
| MOM | MRNA, MU, AMD, INTC, MPC, VLO, PSX, APA, TRGP, TGT |
| QM | MU, INTC, TXN, DOW, LYB, CAT, AMAT, MPC, TGT, LLY |

EPSG's list is heavy in energy (VLO, OXY, APA, CVX, SHEL): five of ten names now. The rule has no sector cap.

### 6.5 The hindsight in these results

- Nine rules were tried. One passed the primary test, and it missed by 0.2 points under the other formation. A lucky
  winner cannot be ruled out. Paper tracking is the real test.
- The 182 stocks are today's large caps, so survivorship remains.
- None of this enters a model, a fact sheet or a method rule.

## 7. LiquidityBulls v2 and the sector cap (pre-declared 2026-12-27, before its first run)

The owner adopted EPSG as **LiquidityBulls v2** and added a cap of **three names per sector** ("yes, cap sector to 3
names"). The cap is a new rule, so its effect is measured before the site changes.

### 7.1 The v2 rules, fixed here

**Stocks:** the 182 US-dollar series, in the ten sector buckets of `regime_select.py`.

**Each month's picks:**

1. Read each series' first model dated by the 7th of the month (first Friday).
2. Take the bulls: composite of at least 2.375.
3. Rank them by latest-quarter EPS growth (`pattern_search_24.features`: `eps_q` against `eps_q_prior`, capped at
   ±300%, from prints published by the model's as-of date). A bull without a reading ranks last. Ties are broken by
   composite, then ticker.
4. Walk down the ranking and take each name unless its sector already has three. Stop at ten. With fewer eligible
   bulls, hold fewer.
5. With fewer than three bulls in all, use the top third by composite (v1's fallback).

**Holding:**

- equal weight within each monthly set, and the last three sets held together;
- a 10% stop on each position from its purchase, and 0.10% costs;
- invested only while, at the prior close, BAND25 liquidity is UP and SPY's total-return index is above its 200-day
  average. Otherwise cash at the fed funds rate, with 0.10% per switch.

**Live from 2026-12-28**, the first trading day after these rules were fixed.

### 7.2 The cap test

The capped rule (EPSG-CAP3) is put through the four checks of section 4, against all bulls:

- top 10 on W182;
- top 5 with a cap of 3 in each half.

It is also compared with uncapped EPSG, and the share of the largest sector in the picks is reported.

**What follows:**

- If EPSG-CAP3 passes R1 and R3, v2 goes live with the cap.
- If it fails either, the result is reported to the owner before anything is deployed.

Formation: first Friday only, since that is v2's rule.

### 7.3 Results of the cap test (first-Friday formation; run 2026-12-27)

`liquidity_bulls_state.py compute` (v2) then `assemble`. The uncapped and all-bulls rows reproduce section 6 exactly: EPSG under
both filters, 2019–2026, +16.1% / −11.2% / 1.43; all bulls +11.8% / −12.2% / 0.97. So the v2 engine matches the study's.

| Check | EPSG-CAP3 (v2) | EPSG, no cap | All bulls | Verdict |
|---|---|---|---|---|
| R1: 2008–2018, no filters, return a year | **+14.4%** | +15.0% | +11.2% | pass |
| R2: 2019–2026, no filters, return a year | **+26.3%** | +27.4% | +19.6% | pass |
| R3: 2019–2026, both filters, return ÷ max DD (return) | **1.40** (+15.5%) | 1.43 (+16.1%) | 0.97 (+11.8%) | pass |
| R4: half A, top 5, both filters, 2019–2026 | **+17.5%** | — | +12.2% | pass |
| R4: half B, top 5, both filters, 2019–2026 | **+12.0%** | — | +11.4% | pass |

**EPSG-CAP3 passes all four checks, so v2 goes live with the cap, as section 7.2 decided in advance.**

**What the cap costs and buys:**

- Since 2019, under both filters, it costs 0.6 points a year (+15.5% against +16.1%). The worst drawdown is about
  the same: −11.1% against −11.2%.
- Over 2008–2026 it costs 0.5 points a year (+13.2% against +13.7%). The worst drawdown is −27.5% against −26.5%.
- The largest sector's share of the picks falls from 35% to 29% on average.
- On half B the cap's return ÷ max drawdown (0.86) is below all bulls' (0.90). R4 compares returns only, so it passes.

The cap is insurance against one sector's crash and costs a little return. The backtest has no sector crash big
enough to show its benefit.

**Today's v2 picks** (latest models), with the cap: BAX, MU, SRE, VLO, OXY, APA, AVGO, LYB, NVDA, DIS. CVX and
SHEL, the fourth and fifth energy names, give way to NVDA and DIS.

**A finding from the run (post-hoc, recorded as found).** The full history's second-worst drawdown, −23.4% from May
to June 2013, comes from one stock.

- FNMA, in conservatorship and quoted over the counter, rose about 476% from March to July 2013.
- It sat in every monthly pick from December 2012 to May 2013, so its rise and partial fall drive 2013's +81.6%.
- FNMA is picked only in 2012–2017, so it does not touch 2019–2026.

A sensitivity without FNMA follows in 7.4. It is a check only and changes no rule.

### 7.4 Sensitivity: without FNMA (post-hoc, a check only)

Run with `liquidity_bulls_v2_no_fnma.py`: the same v2 rule and the all-bulls book on 181 series, FNMA removed.

| | v2, all 182 | v2, no FNMA | All bulls, all 182 | All bulls, no FNMA |
|---|---|---|---|---|
| 2008–2018, no filters | +14.4% | **+11.9%** | +11.2% | **+10.2%** |
| 2008–2018, both filters | +11.6% / −27.5% | +9.4% / −27.5% | +8.3% / −27.8% | +7.5% / −28.2% |
| 2019–2026, both filters | +15.5% / −11.1% | +15.5% / −11.1% | +11.8% / −12.2% | +11.7% / −12.3% |
| 2008–2026, both filters | +13.2% / −27.5% | +11.9% / −27.5% | +9.8% / −27.8% | +9.3% / −28.2% |

**What it shows:**

- **Since 2019 nothing changes.** FNMA was never picked then.
- **Before 2019 the rule still beats all bulls without FNMA,** but the margin halves: 1.7 points a year with no
  filters, against 3.2 with it.
- **One stock carries about 2.5 points a year** of v2's 2008–2018 return with no filters, and 1.3 points of its
  2008–2026 return under the filters.
- R1 would still pass without FNMA.

No rule changes. FNMA stays in the list, because the historical universe rule put it there and its prices are
real. The full-history figures quoted for v2 include it, and the strategy document says so.
