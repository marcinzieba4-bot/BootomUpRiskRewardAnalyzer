# LiquidityBulls on the wide universe: 182 US stocks (HINDSIGHT)

**Status: pre-declared, before the first run.** Sections 1–5 were written and committed before any result on the wider
universe existed. Results go in section 6, below the line, when the run is done.

Code: `liquidity_bulls_wide.py` (`compute OUT.json`, then `report OUT.json`). It uses the same engine as
`net_liquidity_gate.py` and `liquidity_bulls_state.py`.

The repository's one rule applies throughout: nothing here enters a model, a fact sheet, a builder or a method rule. The
results are labels and hypotheses. No rule found here changes LiquidityBulls without three things: a new version, its
own pre-declaration, and a full re-run.

## 1. Why

LiquidityBulls v1.0 (`LIQUIDITY_BULLS.md`, frozen 2026-12-09, paper-tracked from 2026-12-07) was chosen on 68 US stocks.
Since then the retrospective history has grown to 201 series. 114 of the new series are US-dollar stocks that were built
after the strategy was frozen. They let us test the frozen rules on stocks that played no part in choosing them.

That test has one limit. The stocks are new, but the market history is not. The liquidity regime and the SPY trend
filter are market-wide, and their thresholds were set while looking at 2017–2026. If the filters cut drawdowns on the new
names, part of that is the same market drawdowns being avoided a second time. It is not fully independent evidence.

## 2. What is frozen

These are the LiquidityBulls v1.0 rules, unchanged:

- **Monthly set.** Each month, every listed stock whose first model of the month has a fundamental composite
  (`metrics.proxy_composite`) of at least 2.375, equally weighted. If fewer than three qualify, the top third by
  composite is used instead.
- **Book.** The last three monthly sets are held together.
- **Stop and costs.** A 10% stop from each monthly purchase price; 0.10% costs on turnover and on stops.
- **Filters.** The book is invested only while both filters are on:
    - the BAND25 net-liquidity regime is UP;
    - SPY's total-return index is above its 200-day average.
- **Cash.** When either filter is off, the book is in cash at the effective federal funds rate, with 0.10% per switch.

## 3. Universes

| Name | What | Count |
|---|---|---|
| W182 | Every series priced in US dollars, built to 2026-12-25 | 182 |
| MORE114 | The 114 of those built after LiquidityBulls was frozen | 114 |
| OLD68 | The 68 that LiquidityBulls was chosen on, re-run on the same refreshed prices | 68 |
| W182-A / W182-B | Alternate names of W182 in alphabetical order (a robustness split) | 91 / 91 |

Left out, with reasons:

- **18 series priced in euros, kroner or francs on their home exchanges:** ADS, AIR, ASML, BAS, BMW, ENI, FER, IBE, MBG,
  NOV, OR, RHM, RHO, SAP, SGO, SIE, SNW, SU. Each has a YAHOO_SYMBOL with an exchange suffix. The 68-name study left BMW
  out for the same reason: the books are in dollars, and the filters are the Fed's and SPY's.
- **GEV:** no date has been built.
- **EA:** after its take-private, Yahoo has only the final close, and one of the three sources that `retro/ea_prices.py`
  uses to rebuild the history (stockanalysis.com) refused this container with a 403. EA left at a take-private premium,
  so leaving it out can only understate a book that would have held it.

Two dollar series are priced under a different Yahoo symbol: BRK.B (BRK-B) and NOT (NVS, the Novartis ADS).

Engine changes needed for the wider universe. With `RETRO_UNIVERSE` unset, or set to any earlier value, every one of them
is a no-op:

| File | Change |
|---|---|
| `cross_ticker_oos.py` | The MORE tuple and the `wide182` and `more` universes. The SYMBOL map. A fallback range reader for dates less than a year after a spin-off or merger (MDLZ 2012, MO 2008, RTX 2020), used only where the 52-week form is absent. The outcome base skips a series with no scored date. |
| `ratio_b_basket.py`, `pattern_search_24.py`, `style_switch.py` | Prices fetched through the SYMBOL map. |
| `robust_search.py` | Keeps `wide182` and `more` instead of forcing `wide`. |
| `regime_select.py` | Sector buckets for the 114 new series, added only under `wide182`. |

## 4. The tests, and the verdicts fixed in advance

**Books on each of W182, MORE114 and OLD68:**

- LiquidityBulls;
- the same bull book with the liquidity filter only;
- with the trend filter only;
- always held;
- equal weight of every listed name (10% stop);
- equal weight under both filters.

SPY is the market reference. The eras are 2008–2026, 2017–2026 (the era the version was chosen on), 2008–2016,
2017–2021 and 2022–2026.

**Verdicts:**

| | Test | Pass if |
|---|---|---|
| **V1** | Do the filters still cut drawdowns on stocks that did not choose them? | On MORE114, 2017–2026: LiquidityBulls' worst drawdown is shallower than the always-held bull book's, **and** its return / max drawdown is at least as high. |
| **V2** | Does the fundamental label still pick stocks out of sample? | On MORE114, 2008–2026: the always-held bull book returns more a year than equal weight of all listed names, **and** LiquidityBulls' return / max drawdown beats equal weight under both filters. |
| **V3** | Is the wider universe at least as good? | W182's return / max drawdown is at least 90% of OLD68's, and its worst drawdown is no more than 2 points deeper, in both 2017–2026 and 2008–2026. "Better" if W182's return / max drawdown is higher in both. |

What follows from the verdicts:

- If V1, V2 and V3 all pass, LiquidityBulls v1.1 on W182 can be proposed to the owner. It would be a new version, with
  the universe as the only change.
- If V1 or V2 fails, LiquidityBulls stays on the 68, and the failure goes into `LIQUIDITY_BULLS.md` section 6 as a
  review item.

## 5. Explorations, named in advance (post-hoc labels)

These run on W182 under both filters and are compared with LiquidityBulls. They are named before the run so the search
is not open-ended. Every result is hindsight: a hypothesis for a future pre-declared version, never a rule.

| | Exploration | Variants |
|---|---|---|
| E1 | The label cut | 2.25, 2.50, 2.75 instead of 2.375 |
| E2 | Bull breadth (the share of listed names that are bullish) | Mean month returns of the bull set, all listed names and SPY by breadth tercile; the share bullish by year; a variant that also requires breadth at or above its trailing 36-month median |
| E3 | Sector concentration | No sector above 25% of a monthly set |
| E4 | Sectors | Each sector's bulls alone, ungated and gated; LiquidityBulls without each sector |
| E5 | Persistence | Only the names in all three latest sets, held one month |
| E6 | The holding | H = 1 and 6 months instead of 3 |
| E7 | The stop | None, 15% fixed, 15% trailing, 2× volatility |
| E8 | The off-gate sleeve | Instead of cash: the calm third of all names, or the bulls of the defensive sectors (staples, utilities, health) |
| E9 | Concentration by composite | The top 15 and top 30 by composite |
| E10 | Composite momentum | Among the bulls, those whose composite rose over three months, and those whose fell |

The report also gives the state now: every series' latest model, the bullish names by sector, with the new series marked.

---

## 6. Results

*(Filled in after the run.)*
