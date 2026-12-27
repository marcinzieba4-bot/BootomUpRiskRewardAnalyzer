# Choosing within the bull set on all 182 stocks (HINDSIGHT)

**Status: pre-declared, before the first run.** Sections 1–5 were written and committed before any result existed.
Results go in section 6.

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

*(Filled in after the run.)*
