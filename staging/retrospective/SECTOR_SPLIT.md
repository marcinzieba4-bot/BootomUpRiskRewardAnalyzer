# Sector split: the bull label for growth sectors, value for the rest (HINDSIGHT)

**Status: run.** Sections 1–5 were written and committed (2a1f8f3a457) before any result existed. Section 6 has
the results; everything in it beyond the four verdicts is post-hoc.

Code: `sector_split.py` (`compute OUT.json`, then `report OUT.json`). It uses the engine of `liquidity_bulls_wide.py`
on the 182 US-dollar series (`RETRO_UNIVERSE=wide182`).

The repository's one rule applies: nothing here enters a model, a fact sheet, a builder or a method rule. Results are
labels and hypotheses.

## 1. Why, and the hindsight in the idea

`LIQUIDITY_BULLS_WIDE.md` found two things:

- the fundamental "bullish" label picked no better stocks than equal weight on the new names;
- the one sector where it clearly paid was tech (6.4, E4).

The owner then proposed that stock selection should depend on the sector:

- **growth sectors** (mostly tech, maybe biotech and pharma) use the bull label;
- **the other sectors** (utilities and the like) use value.

The growth half of this idea was suggested by a result already seen, so its test is **not** out of sample. The value
half is new in these studies. The CHEAP label's record has, however, been looked at in earlier hindsight files (the
cross-ticker findings), so it is not untouched either.

## 2. The selections

| Sleeve | Sectors | Picks each month |
|---|---|---|
| Growth (primary) | TECH | The bull label: composite (`metrics.proxy_composite`) of at least 2.375 |
| Growth (variant G2) | TECH and HEALTH | The bull label |
| Value (primary) | Every other sector | The CHEAP label: `classification.price_state` = CHEAP, the model's own price verdict |

Each pick is read from the stock's first model of the month.

The sectors are the ten buckets of `regime_select.py`, GICS-like:

- **TECH (24 names):** semiconductors, software, hardware and IT services.
- **HEALTH (24 names):** pharma, biotech, devices, insurers and pharmacies.
- **MEDIA:** Alphabet, Meta, Netflix, cable and telecoms. It stays on the value side.
- **DISCRETIONARY:** includes Amazon and Tesla. It stays on the value side.

A stock-by-stock growth label would mean choosing names with hindsight, so it is not used.

**Value variants** for the non-growth sleeve, named in advance as explorations:

| Variant | Picks |
|---|---|
| V-PE | The cheapest third by P/E percentile against the stock's own history (`PE_NOW_PCTL`) |
| V-GAP | The top third by the engine's valuation gap (`metrics.adj_gap`: fundamentals' composite less the composite the price implies) |
| V-DY | The top third by trailing 12-month dividend yield |

## 3. The books

Every book uses equal weight across the names picked. The last three monthly sets are held together, with a 10% stop
from each purchase and 0.10% costs (the LiquidityBulls machinery). In a sleeve book, a month that picks nothing adds
nothing to the three-month mix, and the sleeve holds cash only when all three months are empty. A combined book's month
with fewer than three names falls back to the LiquidityBulls pick.

| Book | What it holds |
|---|---|
| **SPLIT** (primary) | Tech bulls together with the non-tech CHEAP names |
| SPLIT-G2 | Tech and health bulls, with the other sectors' CHEAP names |
| SPLIT-PE / -GAP / -DY | Tech bulls, with the non-tech value variant |
| Tech bulls alone; tech equal weight | The growth sleeve, and its benchmark |
| Non-tech CHEAP alone; non-tech equal weight | The value sleeve, and its benchmark |
| All CHEAP | The CHEAP label in every sector |
| LiquidityBulls | The bull label in every sector |
| Equal weight | Every listed name |

Each book is shown three ways:

- **ungated** (pure selection);
- under **both filters** (BAND25 liquidity UP and SPY above its 200-day average, cash otherwise: LiquidityBulls' gate);
- under **the trend filter alone**.

Each book runs on W182, with OLD68 and MORE114 (the 114 built after LiquidityBulls) shown apart.

The eras are 2008–2026, 2008–2016 and 2017–2026.

**Formation: first Friday (decided here, in advance).** Each month's picks are read from the models dated by the 7th
(`RETRO_FORM=first7`). A series without one sits that month out. `LIQUIDITY_BULLS_WIDE.md` 6.3 found that the as-run
formation waits up to 28 days for late series. The as-run formation is reported as a sensitivity.

## 4. The verdicts, fixed in advance

| | Test | Pass if |
|---|---|---|
| **T1** | Does the bull label pick in tech? | Ungated on W182, tech bulls return more a year than tech equal weight in **both** 2008–2016 and 2017–2026 |
| **T2** | Does the CHEAP label pick outside tech? | Ungated on W182, non-tech CHEAP returns more a year than non-tech equal weight in **both** eras |
| **T3** | Is the split book better? | Ungated on W182, SPLIT returns more a year than equal weight of all names in **both** eras; **and**, under both filters, SPLIT's return / max drawdown is at least LiquidityBulls' in **both** eras |
| **T4** | Does it hold out of universe? | Ungated, 2008–2026, SPLIT returns more a year than equal weight on **both** MORE114 and OLD68 |

What follows from the verdicts:

- If T1–T4 all pass, a "LiquidityBulls v2 (sector split)" can be proposed to the owner for paper tracking. It would be a
  new version.
- If T2 fails, the CHEAP label does not select outside tech, and the split is not proposed.
- If T1 fails, the tech result of the earlier study was era-bound or a sector effect, not a selection effect.

## 5. Explorations (post-hoc labels)

These are named in advance, and every result is a hypothesis:

- the value variants V-PE, V-GAP and V-DY in place of CHEAP;
- the G2 growth definition (tech and health);
- the trend filter alone as the gate;
- the share of the book in each sleeve over time, and the number of CHEAP names by year;
- the as-run formation as a sensitivity.

---

## 6. Results

**Status: run** (first-Friday formation, prices to 2026-12-24, after costs). Each cell reads return a year / worst
drawdown / return ÷ worst drawdown. Tables: `sector_split.py report OUT.json`.

### 6.1 The verdicts (pre-declared)

| | Result | Numbers |
|---|---|---|
| **T1** tech bulls vs tech equal | **PASS** | 2008–16: +21.9% vs +13.9%; 2017–26: +30.8% vs +27.1% |
| **T2** non-tech CHEAP vs non-tech equal | **PASS, barely** | 2008–16: +13.4% vs +13.3%; 2017–26: +16.1% vs +14.1% |
| **T3** SPLIT vs equal (ungated) and vs LiquidityBulls (both filters) | **FAIL** | Ungated, SPLIT wins (+14.4% vs +13.7%; +19.4% vs +15.9%). Under both filters, return ÷ max DD is 0.27 vs 0.25 in 2008–16 but **0.87 vs 1.01 in 2017–26** |
| **T4** SPLIT vs equal on MORE114 and OLD68 | **PASS** | MORE114: +14.3% vs +13.6%; OLD68: +20.7% vs +16.7% |

By the rule of section 4, the split is **not** proposed as LiquidityBulls v2. It picks better stocks than equal weight
and than the bull label everywhere: ungated, 2008–2026, SPLIT returned +17.0% against +14.7% for LiquidityBulls'
picks and +14.8% for equal weight. But under LiquidityBulls' two filters its worst drawdown since 2017 is −14.9%,
against −12.2%.

### 6.2 What carries the result

**The tech half works only on the original tech names.** T1 was suggested by the earlier result, so its real test is
the 13 tech names added later (AMAT, CSCO, GLW, HPQ, INTU, LRCX, MRVL, NOW, ORCL, PANW, PLTR, QCOM, TXN). On them, the bull
label **lost**:

| Tech sleeve, ungated | 2008–2026 | 2008–2016 | 2017–2026 | Years won |
|---|---|---|---|---|
| OLD68 tech bulls vs tech equal | +33.4% vs +25.0% | +27.9% vs +19.9% | +38.6% vs +29.7% | |
| MORE114 tech bulls vs tech equal | +14.7% vs +16.4% | +10.5% vs +8.2% | +18.7% vs +24.2% | 9 of 19; lost every year 2018–2022 |

The label rarely rated the software compounders bullish. Share of first-Friday models rated bullish since 2017:

| Rated bullish | Names |
|---|---|
| Rarely | NOW 0% (never, in 172 months), ORCL 5%, PANW 15%, INTU 22%, MRVL 23% |
| Often | LRCX 74%, AMAT 65%; PLTR 91% of its 35 months |

On W182 the label still won 15 of 19 years, but mostly through the 11 original names.

**The value half is weak and era-bound.** CHEAP outside tech added +0.1 points a year in 2008–2016 and +2.0 in
2017–2026. It won 11 of 19 years. The CHEAP label is largely a market-wide state: it covered about 97 of 148 names in 2008
and 15 of 155 in 2014. In cheap markets the sleeve is close to equal weight.

**The book is mostly the value sleeve.** Equal weight across names gave tech bulls 3–34% of the names (about 16% on
average). Most of the split's extra return over LiquidityBulls' picks therefore comes from the non-tech value sleeve, which
replaces the bull label outside tech.

### 6.3 The best book found: SPLIT under the trend filter alone (post-hoc)

| W182 | 2008–2026 | 2008–2016 | 2017–2026 |
|---|---|---|---|
| **SPLIT, trend filter** | **+13.1% / −18.4% / 0.71** | +11.1% / −18.4% / 0.60 | +15.1% / −17.2% / 0.88 |
| Equal weight, trend filter | +11.3% / −19.6% / 0.58 | +10.4% / −19.6% / 0.53 | +12.2% / −15.8% / 0.77 |
| LiquidityBulls (both filters) | +9.8% / −27.8% / 0.35 | +7.0% / −27.8% / 0.25 | +12.3% / −12.2% / 1.01 |
| SPLIT, both filters | +10.0% / −24.7% / 0.40 | +6.8% / −24.7% / 0.27 | +12.9% / −14.9% / 0.87 |

- It beats equal weight under the same filter in both eras, on return and on return ÷ drawdown. On OLD68:
  +16.4% / −18.9% / 0.87 against +12.8% / −20.2% / 0.64.
- **The edge is lumpy.** It beat equal weight in only 10 of 19 years. Most of the gain came in 2013, 2016, 2021, 2025
  and 2026 (+7 to +10 points each).
- **The edge is small on the new names.** On MORE114 the ratio is 0.53, the same as equal weight's.
- It is invested 78% of the time, against 48% for LiquidityBulls. Volatility 12.3%, Sharpe 1.07 (equal weight with the
  trend filter: 11.0% and 1.03).

The trend filter is what makes it work. The liquidity filter adds no protection to this book: under both filters its
worst drawdown deepens to −24.7%.

### 6.4 The variants (post-hoc)

| W182, ungated | 2008–2016 | 2017–2026 |
|---|---|---|
| Non-tech equal (benchmark) | +13.3% | +14.1% |
| Non-tech CHEAP | +13.4% | +16.1% |
| **Non-tech P/E percentile, cheapest third** | **+16.1%** | +14.5% |
| Non-tech valuation gap, top third | +12.9% | +16.1% |
| Non-tech dividend yield, top third | +12.4% | +13.8% |

- **P/E against the stock's own history** is the only value measure that beat equal weight in both eras. It is
  strong in 2008–2016, when CHEAP did nothing. SPLIT-PE under the trend filter gives +12.8% / −19.2% / 0.67.
- **Dividend yield** loses on return in both eras, but its books are the calmest. SPLIT-DY under both filters had a
  worst drawdown of −19.1% (2008–2026), the shallowest of any book with the liquidity filter.
- **Adding health to the growth side (G2)** helps a little. Tech and health bulls beat their equal weight by +1.9 and
  +5.6 points in the two eras. SPLIT-G2 under the trend filter gives +13.5% / −18.9% / 0.71, and 0.95 in 2017–2026.

### 6.5 The as-run formation (sensitivity)

With the as-run formation (each month's set waits for the latest series), **T3 flips to PASS**. Under both filters,
2017–2026, SPLIT's 0.87 now beats LiquidityBulls' 0.84, because LiquidityBulls' own drawdown deepens to −14.6% under
this formation. T1, T2 and T4 pass in both formations.

The verdict stands on the pre-declared first-Friday formation: **T3 FAIL**. But T3 sits on a knife edge, and the
difference between the split and LiquidityBulls under both filters is within the noise of the formation rule.

| W182 | First Friday (primary) | As run |
|---|---|---|
| SPLIT, trend filter, 2008–2026 | +13.1% / −18.4% / 0.71 | +13.5% / −18.7% / 0.73 |
| SPLIT, trend filter, 2017–2026 | +15.1% / −17.2% / 0.88 | +16.1% / −16.5% / 0.98 |
| Equal weight, trend filter, 2008–2026 | +11.3% / −19.6% / 0.58 | +11.6% / −19.7% / 0.59 |
| LiquidityBulls, both filters, 2017–2026 | +12.3% / −12.2% / 1.01 | +12.2% / −14.6% / 0.84 |
| MORE114 tech bulls vs tech equal, ungated, 2017–2026 | +18.7% vs +24.2% | +18.6% vs +24.6% |

The section 6.3 book and the failure of the tech label on the new tech names hold in both formations.

### 6.6 The split's picks now (each series' latest model, 2026-09-25 to 2026-12-18)

**14 tech bulls:** MU, INTC, AVGO, TXN, PLTR, NVDA, AMAT, LRCX, ORCL, GLW, ACN, AMD, CSCO, MSFT.

**53 non-tech CHEAP names:**

| Sector | Names |
|---|---|
| Utilities (10) | AEP, AWK, CEG, D, EIX, EXC, SRE, VST, WEC, XEL |
| Energy (8) | BKR, DVN, FANG, HAL, OKE, SHEL, SLB, TRGP |
| Financials (8) | AIG, ALL, FISV, PGR, PNC, PYPL, SCHW, SPGI |
| Health (7) | ABT, AZN, BAX, BSX, ISRG, MDT, UNH |
| Media (7) | CHTR, CMCSA, DIS, DTEGY, NFLX, T, TMUS |
| Discretionary (5) | AMZN, BKNG, CMG, LOW, TGT |
| Industrials (4) | BA, HON, TDG, UBER |
| Materials (3) | DOW, LIN, PPG |
| Staples (1) | KHC |

The trend filter is on (SPY above its 200-day average since the close of 2026-12-23), so SPLIT under the trend filter
alone would be invested. LiquidityBulls stays in cash, because liquidity is DOWN.

### 6.7 The hindsight in these results

- T1 restates a result already seen. Its out-of-sample half, the new tech names, failed.
- Section 6.3's book was picked after the run, from 15 combinations of book and filter. Its edge over equal weight came
  in five years.
- The value variants (6.4) were named in advance, but the choice among them is post-hoc.
- The ten sector buckets were assigned in 2026, by today's business lines.
- None of this enters a model, a fact sheet or a method rule.
