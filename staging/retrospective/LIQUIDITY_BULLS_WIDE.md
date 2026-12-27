# LiquidityBulls on the wide universe: 182 US stocks (HINDSIGHT)

**Status: run.** Sections 1–5 were written and committed (32f41fa1130) before any result on the wider universe existed;
they are unchanged. Section 6 holds the results. Its follow-ups (6.5) and the formation sensitivity (6.3) were added
after the first results and are labelled post-hoc.

**In one paragraph.** On the 114 stocks that played no part in choosing LiquidityBulls, the two filters still halve the
worst drawdown (V1 passes). The "bullish" label, however, picks no better stocks than an equal-weight basket of all
names (V2 fails), and the 182-stock universe is worse than the original 68 (V3 fails). So LiquidityBulls stays on the
68, and what it really sells is market timing, not stock picking. The most robust drawdown control across both eras
(post-hoc) is the plainest book tested: equal weight of all 182 stocks, held while SPY is above its 200-day average.
Its worst drawdown over 2008–2026 is −20%, against −29% with both filters and −52% for SPY.

Code: `liquidity_bulls_wide.py`. It uses the same engine as `net_liquidity_gate.py` and `liquidity_bulls_state.py`.

| Command | What it does |
|---|---|
| `compute OUT.json` | Sections 2–5, the pre-declared run |
| `compute OUT.json followup` | The post-hoc follow-ups of 6.5 only |
| `compute OUT.json both` | Both of the above |
| `report OUT.json` | Prints every table |

With `RETRO_FORM=first7` set, the months are formed by the 7th (the sensitivity in 6.3).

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

The run used prices to 2026-12-24, with formations from 2008-01 to 2026-10. All figures are after costs. The liquidity
data end with the H.4.1 of 2026-12-02 and are carried forward after it. That does not change the backtest: the book was in
cash from 2026-11-10 onward.

### 6.1 The verdicts (pre-declared)

| | Verdict | The numbers |
|---|---|---|
| **V1** Do the filters still cut drawdowns on the new stocks? | **PASS** | MORE114, 2017–2026: LiquidityBulls −15.6% worst drawdown, return / max DD 0.66; the bull book always held −30.1%, 0.45 |
| **V2** Does the label still pick stocks out of sample? | **FAIL** | MORE114, 2008–2026: bulls always held returned +11.5% a year against +13.0% for equal weight of all listed names; LiquidityBulls' return / max DD was 0.28 against 0.31 for equal weight under both filters |
| **V3** Is the wider universe at least as good? | **FAIL** | Return / max DD, W182 against OLD68: 0.84 against 1.10 in 2017–2026 (worst drawdown −14.6% against −13.6%); 0.33 against 0.41 in 2008–2026 (−28.7% against −28.1%) |

As pre-declared, **LiquidityBulls stays on the 68**, and the V2 failure goes into `LIQUIDITY_BULLS.md` section 6 as a
review item. No v1.1 on W182 is proposed.

### 6.2 The books

Each cell gives return a year / worst drawdown / return ÷ max drawdown. The engine forms each month's set as run (6.3
explains the timing). The full tables, including the 2017–2021 and 2022–2026 eras, come from `report OUT.json main`.

| Book | 2008–2026 | 2017–2026 | 2008–2016 |
|---|---|---|---|
| **W182** LiquidityBulls (both filters) | +9.5% / −28.7% / 0.33 | +12.2% / −14.6% / 0.84 | +6.6% / −28.7% / 0.23 |
| W182 liquidity filter only | +10.2% / −40.9% / 0.25 | +12.8% / −28.0% / 0.46 | +7.3% / −40.9% / 0.18 |
| W182 trend filter only | +11.6% / −20.6% / 0.56 | +13.3% / −18.4% / 0.72 | +9.8% / −20.6% / 0.48 |
| W182 bulls always held | +13.3% / −40.9% / 0.33 | +15.7% / −28.0% / 0.56 | +10.7% / −40.9% / 0.26 |
| W182 equal weight, all listed | +14.2% / −43.0% / 0.33 | +15.4% / −28.5% / 0.54 | +12.9% / −43.0% / 0.30 |
| W182 equal weight, both filters | +9.0% / −26.2% / 0.35 | +10.8% / −14.7% / 0.73 | +7.1% / −26.2% / 0.27 |
| **MORE114** LiquidityBulls | +8.1% / −29.2% / 0.28 | +10.3% / −15.6% / 0.66 | +5.7% / −29.2% / 0.20 |
| MORE114 trend filter only | +10.3% / −21.5% / 0.48 | +11.3% / −16.6% / 0.68 | +9.1% / −21.5% / 0.42 |
| MORE114 bulls always held | +11.5% / −42.1% / 0.27 | +13.5% / −30.1% / 0.45 | +9.2% / −42.1% / 0.22 |
| MORE114 equal weight, all listed | +13.0% / −44.7% / 0.29 | +14.2% / −28.4% / 0.50 | +11.6% / −44.7% / 0.26 |
| MORE114 equal weight, both filters | +8.3% / −27.0% / 0.31 | +10.1% / −14.5% / 0.70 | +6.4% / −27.0% / 0.24 |
| **OLD68** LiquidityBulls | +11.4% / −28.1% / 0.41 | +15.0% / −13.6% / 1.10 | +7.6% / −28.1% / 0.27 |
| OLD68 trend filter only | +13.5% / −22.1% / 0.61 | +16.4% / −22.0% / 0.75 | +10.4% / −22.1% / 0.47 |
| OLD68 bulls always held | +16.0% / −38.7% / 0.41 | +19.2% / −27.0% / 0.71 | +12.5% / −38.7% / 0.32 |
| OLD68 equal weight, all listed | +16.2% / −39.8% / 0.41 | +17.2% / −28.8% / 0.60 | +15.0% / −39.8% / 0.38 |
| SPY | +11.2% / −51.5% / 0.22 | +14.6% / −33.7% / 0.43 | +7.5% / −51.5% / 0.15 |

**Invested.** LiquidityBulls and the books under both filters were invested 48% of the days (44% since 2017). The trend
filter alone was invested 78% (83% since 2017). The liquidity filter alone was invested 60%.

What the table says:

1. **The drawdown control is the filters', and it carries over to new stocks.** Every basket under both filters has a
   worst drawdown of about −13% to −16% since 2017, whether it holds bulls or everything. Held all the time, the same
   baskets fall −27% to −30%.
2. **The label adds little, except where the version was chosen.** On W182 and MORE114, equal weight under both
   filters is within about 0.1 of LiquidityBulls' return / max DD in every era, and on OLD68 it is equal over
   2008–2026. Only on OLD68 in 2017–2026, the set and era the version was chosen on, does the label add clearly (1.10
   against 0.78). Over 2008–2026 the bulls held all the time beat equal weight nowhere: they trail by 0.2 points a year
   on OLD68, 0.9 on W182 and 1.5 on MORE114. In 2017–2026 they lead by 2.0 points on OLD68 and 0.3 on W182, and trail
   on MORE114.
3. **The liquidity filter earns its place only in 2017–2026.** The trend filter alone has the shallower worst drawdown
   over 2008–2026 on every universe (−21% to −22% against −28% to −29%). On the new stocks it matches both filters'
   return / max DD even in 2017–2026 (0.68 against 0.66).
4. **The halves agree.** The alphabetical halves of W182 give 0.86 and 0.81 in 2017–2026 and 0.26 and 0.17 in
   2008–2016, so no single name drives the result.

**Why OLD68 differs from `LIQUIDITY_BULLS.md`.** OLD68 reads 1.10 here for 2017–2026, against 1.25 in the strategy
document. Two things differ: two more weeks of prices, and the formation dates (6.3).

### 6.3 Entry timing: the month's set waits for its last series (post-hoc sensitivity)

The engine forms a month's set on the trading day after the last series' first model of the month. In 23 of the 226
months, the 182-series universe forms its set 7 to 28 days later than the 68 did. Two kinds of series cause it:

- a series in its debut month, such as KKR in February 2011, MPC, NOW, HLT, TSLA, ABNB, PANW and CEG;
- a series whose first week of the month was not built, such as BRK.B, HPQ, MCD, INTU and BAC.

A cleaner, point-in-time rule is to form the set from the models dated by the 7th of the month (the first Friday). A
series without one sits that month out. That is `RETRO_FORM=first7`. Under it:

- **The verdicts are unchanged.**
    - V1 passes: −13.3% / 0.79 against −22.7% / 0.66.
    - V2 fails: +12.6% against +13.6%, and 0.29 against 0.31.
    - V3 fails: 1.01 against 1.26 in 2017–2026, and 0.35 against 0.43 in 2008–2026.
- **The drawdowns move by 1 to 7 points.** Under both formations, the worst bull-book drawdown since 2017 is in the 2020
  crash. Held all the time, the W182 bull book falls −20.8% instead of −28.0%; LiquidityBulls on OLD68 falls −11.9%
  instead of −13.6%, which gives 1.26 instead of 1.10.

Entry timing worth a few points of drawdown is a fragility to keep in mind for every figure here. In a future version,
the first-Friday formation should be an engine fix, decided in advance.

### 6.4 The explorations (post-hoc)

The explorations run on W182 under both filters, invested 48% of the days except E8 and E2.

| | Book | 2008–2026 | 2017–2026 | 2008–2016 |
|---|---|---|---|---|
| | LiquidityBulls (reference) | +9.5% / −28.7% / 0.33 | +12.2% / −14.6% / 0.84 | +6.6% / −28.7% / 0.23 |
| E1 | Label cut 2.25 | +8.8% / −27.6% / 0.32 | +11.6% / −14.1% / 0.82 | +5.9% / −27.6% / 0.21 |
| E1 | Label cut 2.50 | +9.4% / −29.6% / 0.32 | +12.1% / −14.6% / 0.83 | +6.5% / −29.6% / 0.22 |
| E1 | Label cut 2.75 | +10.7% / −31.8% / 0.34 | +13.3% / −13.0% / 1.02 | +7.8% / −31.8% / 0.24 |
| E9 | Top 15 by composite | +11.5% / −28.5% / 0.40 | +15.0% / −13.0% / 1.15 | +7.8% / −28.5% / 0.27 |
| E9 | Top 30 by composite | +9.9% / −30.7% / 0.32 | +13.0% / −14.7% / 0.89 | +6.6% / −30.7% / 0.21 |
| E3 | Sector cap 25% | +9.4% / −28.8% / 0.33 | +12.2% / −14.6% / 0.84 | +6.5% / −28.8% / 0.22 |
| E5 | Core: in all three sets, held 1 month | +9.7% / −28.7% / 0.34 | +12.7% / −14.2% / 0.90 | +6.4% / −28.7% / 0.22 |
| E6 | Held 1 month | +9.8% / −29.0% / 0.34 | +12.5% / −14.1% / 0.89 | +6.9% / −29.0% / 0.24 |
| E6 | Held 6 months | +9.2% / −27.6% / 0.33 | +12.0% / −14.2% / 0.85 | +6.2% / −27.6% / 0.23 |
| E7 | No stop | +9.7% / −30.9% / 0.31 | +12.3% / −17.8% / 0.69 | +6.8% / −30.9% / 0.22 |
| E7 | 15% fixed stop | +9.7% / −30.9% / 0.31 | +12.5% / −16.2% / 0.77 | +6.7% / −30.9% / 0.22 |
| E7 | 15% trailing stop | +9.3% / −31.2% / 0.30 | +12.2% / −15.6% / 0.78 | +6.2% / −31.2% / 0.20 |
| E7 | 2× volatility stop | +9.6% / −31.0% / 0.31 | +12.5% / −14.1% / 0.89 | +6.3% / −31.0% / 0.20 |
| E8 | Off the filters: the calm third of all names | +12.4% / −38.2% / 0.32 | +15.0% / −25.8% / 0.58 | +9.5% / −38.2% / 0.25 |
| E8 | Off the filters: the defensive sectors' bulls | +12.5% / −37.0% / 0.34 | +17.3% / −23.4% / 0.74 | +7.4% / −37.0% / 0.20 |
| E10 | Bulls whose composite rose over 3 months | +9.1% / −30.5% / 0.30 | +11.3% / −14.4% / 0.78 | +6.7% / −30.5% / 0.22 |
| E10 | Bulls whose composite fell | +9.7% / −27.2% / 0.36 | +13.7% / −15.0% / 0.91 | +5.4% / −27.2% / 0.20 |
| E2 | Both filters + breadth at or above its 36-month median | +4.7% / −22.3% / 0.21 | +8.3% / −8.9% / 0.93 | +0.7% / −22.3% / 0.03 |

**The details make little difference.**

- **No effect:** a sector cap (E3), persistence (E5) and the holding period (E6).
- **The stop:** the 10% fixed stop gives the shallowest drawdown since 2017 (E7).
- **The off-filter sleeves (E8):** they add 3–5 points a year but deepen the worst drawdown by about 9 points. Cash
  remains right for a drawdown-first book.
- **Composite momentum (E10):** it flips sign between the eras.
- **The breadth gate (E2):** it mostly stays out, and it lost money relative to cash in 2008–2016.

**Concentration looks better (E1, E9).** The higher the bar, the better since 2017: the top 15 reach 1.15 against
0.84. Section 6.5 tests whether that holds on each subset.

**Sectors (E4).** Each sector's bulls alone (equal weight, held three months, 10% stop) are shown ungated and under both
filters, then LiquidityBulls without that sector:

| Sector | Bulls alone, ungated: return / worst DD | Bulls alone, both filters | LB without it, 2008–2026: return / worst DD / ratio | LB without it, 2017–2026 |
|---|---|---|---|---|
| TECH | +23.3% / −46% | +15.3% / −31% | +8.5% / −28% / 0.30 | +10.7% / −14% / 0.75 |
| MATERIALS | +13.1% / −47% | +8.5% / −28% | +9.6% / −29% / 0.33 | +12.2% / −15% / 0.81 |
| DISCRETIONARY | +12.4% / −40% | +9.7% / −35% | +9.5% / −28% / 0.33 | +12.1% / −15% / 0.83 |
| HEALTH | +11.4% / −37% | +9.9% / −24% | +9.5% / −30% / 0.32 | +12.1% / −14% / 0.84 |
| UTILITIES | +11.1% / −32% | +5.2% / −20% | +10.2% / −30% / 0.34 | +13.0% / −15% / 0.86 |
| FINANCIALS | +10.2% / −57% | +9.9% / −40% | +9.0% / −26% / 0.35 | +12.2% / −14% / 0.88 |
| INDUSTRIALS | +9.9% / −50% | +7.4% / −35% | +9.8% / −28% / 0.35 | +12.4% / −14% / 0.87 |
| MEDIA | +9.3% / −55% | +4.0% / −33% | +9.7% / −29% / 0.34 | +12.5% / −15% / 0.84 |
| ENERGY | +8.3% / −68% | +6.3% / −38% | +9.6% / −29% / 0.33 | +12.0% / −15% / 0.80 |
| STAPLES | +7.6% / −41% | +8.0% / −21% | +9.6% / −30% / 0.32 | +12.6% / −15% / 0.85 |

Tech bulls are the only sector whose label clearly pays: +23.3% a year held all the time, and the largest loss when
removed. Utilities and media bulls do poorly under the filters: they keep less than half of their always-held return.

**Bull breadth (E2): a weak "peak fundamentals" effect.**

- **The pattern by terciles.** The share of listed names rated bullish ran from 16% (2009) to 52% (2021). In the months
  when 40% or more were bullish (the top tercile), SPY's next month averaged +0.08%, against +1.48% otherwise. All
  listed names averaged +0.55% against +1.67–1.80%.
- **Both halves agree.** At a fixed 40% the effect has t −1.3 in 2008–2016 and −1.5 in 2017–2026.
- **Why it is weak:**
    - the 40% level comes from hindsight terciles;
    - breadth is very persistent (month-to-month autocorrelation 0.95), so the real sample is far smaller than 226
      months;
    - the point-in-time version (breadth against its trailing 36-month median) is insignificant and flips sign between
      the halves.

It is a hypothesis: broadly strong fundamentals come late in the cycle. It is not a signal.

### 6.5 Follow-ups (post-hoc, written after 6.4)

**Does concentration hold on each subset?** Each cell gives return / max DD for 2017–2026 and for 2008–2016, under both
filters, against LiquidityBulls on the same stocks. The first number pair is as run; the "first7" pair uses the
first-Friday formation.

| Stocks | LiquidityBulls | Top 10 by composite | Top 15 by composite |
|---|---|---|---|
| W182 | 0.84 / 0.23; first7 1.01 / 0.25 | 1.18 / 0.25; first7 1.54 / 0.30 | 1.15 / 0.27; first7 1.37 / 0.30 |
| OLD68 | 1.10 / 0.27; first7 1.26 / 0.29 | 1.23 / 0.32; first7 1.40 / 0.36 | 1.17 / 0.27; first7 1.28 / 0.29 |
| MORE114 | 0.66 / 0.20; first7 0.79 / 0.20 | 0.88 / 0.23; first7 1.10 / 0.25 | 0.75 / 0.19; first7 0.94 / 0.20 |
| W182-A | 0.86 / 0.26; first7 1.02 / 0.31 | 1.33 / 0.30; first7 1.60 / 0.32 | 1.02 / 0.31; first7 1.22 / 0.33 |
| W182-B | 0.81 / 0.17; first7 1.00 / 0.17 | 0.71 / 0.19; first7 0.81 / 0.19 | 0.76 / 0.13; first7 0.89 / 0.13 |

- **Since 2017**, the top 10 beat LiquidityBulls on four of the five subsets, the new stocks included. Half B is the
  exception.
- **In 2008–2016**, concentration adds little anywhere.
- **Tech is not the whole story.** Without tech, the top 15 still reach 1.08 (as run) and 1.19 (first7) since 2017.

**Pure stock selection depends on the era.** Without filters, the top 15 by composite are compared with equal weight of
all listed names, in return a year (as run, with first7 in brackets):

| Stocks | 2017–2026: top 15 | 2017–2026: equal weight | 2008–2016: top 15 | 2008–2016: equal weight |
|---|---|---|---|---|
| W182 | +18.5% (+20.4%) | +15.4% (+15.9%) | +9.1% (+10.6%) | +12.9% (+13.7%) |
| MORE114 | +16.2% (+17.7%) | +14.2% (+14.9%) | +8.1% (+8.8%) | +11.6% (+12.2%) |
| OLD68 | +19.3% (+21.1%) | +17.2% | +13.7% (+14.4%) | +15.0% |

This is the clearest new pattern, and it holds on the old names, the new names and both formations:

- **In 2017–2026**, the highest fundamental composites beat the market's equal weight by about 2 to 4.5 points a year.
- **In 2008–2016**, they lagged it by about 1 to 4 points a year.

A reading, unproven: after the 2008 crisis the beaten-down names recovered most, and stocks with strong fundamentals
lagged; after 2017, the market paid for fundamentals, mostly growth and quality. **A strategy that leans on the
composite is betting that the 2017–2026 market continues.**

**The most robust drawdown control is the simplest book.** Equal weight of all 182 stocks (10% stop, monthly), held only
while SPY is above its 200-day average:

| Book | 2008–2026 | 2017–2026 | 2008–2016 |
|---|---|---|---|
| Equal weight, trend filter only | +11.6% / −19.7% / 0.59 | +12.8% / −15.6% / 0.82 | +10.3% / −19.7% / 0.52 |
| Same, first7 formation | +11.3% / −19.6% / 0.58 | +12.2% / −15.8% / 0.77 | +10.4% / −19.6% / 0.53 |
| Top 15 by composite, trend filter only | +13.3% / −24.2% / 0.55 | +15.7% / −16.6% / 0.95 | +10.8% / −24.2% / 0.44 |
| LiquidityBulls on W182 | +9.5% / −28.7% / 0.33 | +12.2% / −14.6% / 0.84 | +6.6% / −28.7% / 0.23 |

The plain trend book has the shallowest worst drawdown over the full history: −20%, against −29% for LiquidityBulls and
−52% for SPY. It matches LiquidityBulls since 2017 and beats it clearly before. It needs no company model and no
liquidity data, and it is invested about 80% of the time. That is also its limit: it spends more days exposed.

### 6.6 What is bullish now (182 series, latest models of 2026-09-25 to 2026-12-18)

The book is in cash. It has been out since the close of 2026-11-09, when the liquidity regime turned DOWN. The SPY
trend filter was off from the close of 2026-12-04 and turned back on at the close of 2026-12-23, so only the liquidity
filter keeps the book out. The liquidity reading here uses the H.4.1 of 2026-12-02 (see 6.8 for the latest weeks).

90 of the 182 series are rated bullish (composite at least 2.375). Names marked * are among the 114 new series:

| Sector | Count | Highest composites |
|---|---|---|
| Tech | 14 | MU 3.70, INTC 3.35, AVGO 3.20, TXN* 3.15, PLTR* 3.10, NVDA 3.00 |
| Industrials | 13 | UNP 3.10, CAT 3.00, EMR* 3.00, PH* 2.90, ETN* 2.85 |
| Energy | 13 | DVN* 2.80, KMI 2.75, MPC* 2.75 |
| Utilities | 11 | AEP* 3.40, SO 3.40, XEL* 3.20, CEG* 3.10 |
| Financials | 11 | KKR* 3.15, SCHW 2.70 |
| Health | 7 | LLY 3.25, ABBV* 3.15 |
| Materials | 6 | DOW 2.90 |
| Staples | 6 | MDLZ* 2.75 |
| Media | 5 | DTEGY* 3.40, DIS* 3.30 |
| Discretionary | 4 | F 2.85 |

The full list comes from `report OUT.json now`.

### 6.7 What this changes, and the hindsight left in it

**LiquidityBulls v1.0 is unchanged.** The review item from V2 goes into `LIQUIDITY_BULLS.md`: the label picked no better
stocks than equal weight on the 114 new names, so the strategy's edge is its two filters.

**Candidates for a future version.** Each would need its own pre-declaration. None is adopted here.

1. **A broad equal-weight book under the SPY trend filter**, as the drawdown-first baseline. It was the most robust in
   both eras.
2. **The first-Friday formation**, as an engine fix.
3. **Concentration in the top 10–15 composites.** Evidence since 2017 only: it is an era bet (6.5).

**Judgement calls that could carry hindsight:**

- **Sector buckets.** The buckets for the 114 new series were assigned now (for example, Uber under industrials and
  Target under discretionary). They are only labels in E4.
- **Excluded series.** EA is left out, as are the 18 non-dollar series.
- **The 40% breadth level**, which comes from full-sample terciles.
- **The follow-up sets (6.5).** They were chosen after seeing 6.4.
- **The first-Friday rule**, which was proposed after seeing the delay.

The new names are new stocks, but they share one market history with the old ones. The filters' success on them (V1)
is therefore partly the same market drawdowns being avoided a second time.

### 6.8 The liquidity filter with the latest H.4.1 weeks (added after the run)

The run's data ended with the H.4.1 of 2026-12-02. The Fed's H41 package fetched on 2026-12-27 adds the weeks of
2026-12-09 and 2026-12-16. Its rows for 2026-11-04 to 2026-12-02 equal the repo's, so the source is consistent. The two
weeks are appended to `data/fed_*_h41.csv`, and the earlier rows are untouched.

The regime was recomputed with a standalone replica of the BAND25 rule. The replica reproduces the engine's switches
(UP at the close of 2026-03-31, DOWN at the close of 2026-11-09).

| Week (Wednesday) | Used from | Net liquidity |
|---|---|---|
| 2026-12-02 | Mon 2026-12-07 | $5.792T |
| 2026-12-09 | Mon 2026-12-14 | $5.920T |
| 2026-12-16 | Mon 2026-12-21 | $5.815T |

**State at the close of 2026-12-24.** Liquidity is still DOWN. The 100-day average stands at $5.813T, and its 20-day
change is −0.30% (the regime turns UP above +0.25%).

**What it takes to turn UP.** Net liquidity must average about **$5.871T** over the next 20 trading days, which is
about $56B above the latest level. With the SPY trend filter back on since the close of 2026-12-23, liquidity is the
only filter keeping LiquidityBulls in cash.

The backtest figures above were computed before the append. The two weeks change none of them, because the book was
in cash on every day they touch.
