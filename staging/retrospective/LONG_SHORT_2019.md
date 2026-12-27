# Tech long, tech short and sector long/short in liquidity regimes, 2019–2026 (HINDSIGHT)

**Status: run.** Sections 1–5 were written and committed (1f0675a2ebb) before any result existed. Section 6 has
the results; everything in it beyond the four verdicts is post-hoc.

Code: `long_short_2019.py` (`compute OUT.json`, then `report OUT.json`). It uses the LiquidityBulls engine on the 182
US-dollar series (`RETRO_UNIVERSE=wide182`).

The repository's one rule applies: nothing here enters a model, a fact sheet, a builder or a method rule. Results are
labels and hypotheses.

## 1. The owner's proposal, and the hindsight in it

The owner asked for four things:

- judge the liquidity signal only from 2019 ("liquidity signals are valid from 2019");
- trade the **tech** subset;
- find **short** candidates in tech;
- try **long/short in the other sectors**.

**The 2019 window is chosen after seeing results.** `TECH_HEALTH_MA50.md` showed the liquidity gate failing in 2008,
when the Fed expanded its balance sheet during the crash. There is a real argument for 2019: the reverse-repo facility
and the Treasury account came to dominate net liquidity from 2019 on. But the window was picked in 2026, with the
failure in view. Every result here is conditional on it.

**The window is short.** The verdicts rest on eight years and a handful of liquidity regimes. The report lists them.

**The window falls in the era where the composite picked well.** `LIQUIDITY_BULLS_WIDE.md` 6.5 found that the top
names beat equal weight in 2017–2026 and lagged in 2008–2016. The long legs are likely to look good.

**Tech** was chosen after `SECTOR_SPLIT.md` and `TECH_HEALTH_MA50.md`.

**The short side is new.** No earlier study here shorted on the bear label.

## 2. The selections

All selections use each series' first model of the month (first-Friday formation, `RETRO_FORM=first7`). The book holds
the mean of the last three monthly sets, equal weight within each set.

| Leg | Names | Rule |
|---|---|---|
| **Tech long** | TECH bucket (24 names) | The bull label: composite (`metrics.proxy_composite`) of at least 2.375. If fewer than three, the top third by composite (LiquidityBulls' own fallback) |
| **Tech short** | TECH bucket | The bear label: composite of **1.625 or lower**. If fewer than three, the bottom third by composite (ties broken by `adj_composite`, then ticker) |
| **Other sectors, long** | Each of the nine other buckets | The top third by composite within the sector (ties as above) |
| **Other sectors, short** | Each of the nine other buckets | The bottom third by composite within the sector |

The bear cut is the midpoint between the model's BEAR (1.25) and BASE (2.0) centres. It mirrors the bull cut, which is
the midpoint between BASE and BULL (2.75). It is not tuned. In tech since 2019 it averages about two names a month,
hence the fallback.

**Other sectors.** The book is sector-neutral: each sector with at least three listed names gets the same weight, split
equally across its picks. Thirds are used there because a sector of 9–25 names often has no bear-labelled name.

## 3. Positions, costs, stops and the books

**Positions.**

- A long leg is 100% of capital and a short leg is 100% short.
- Capital not used by a long leg earns the fed funds rate. Short proceeds earn nothing.
- A short leg pays a borrow fee of 0.5% a year.

**Costs.** 0.10% per trade on each leg, with the turnover rule of `robust_search.daily`. Each switch of a leg on or off
costs 0.10%.

**Stops.**

- **Primary:** 10% from entry. A long is sold after a close 10% below its entry, a short is covered after a close 10%
  above it, each at the next close, and not re-entered within the month.
- **Sensitivities:** 15%, and no stop.

**The gate.** The BAND25 liquidity regime, decided at the prior close. The SPY 200-day filter appears only in the
reference books.

**The books:**

| Book | Liquidity UP | Liquidity DOWN |
|---|---|---|
| **T-LONG** | long tech bulls | cash |
| **T-SWITCH** | long tech bulls | short tech bears |
| T-HEDGE | long tech bulls | long tech bulls and short tech bears |
| T-SHORT | cash | short tech bears |
| T-LS | long bulls, short bears | long bulls, short bears |
| **X-LS** | long top thirds, short bottom thirds (other sectors) | the same |
| X-HEDGE | long top thirds | long top thirds and short bottom thirds |
| X-DOWN | cash | long top thirds and short bottom thirds |
| ALL-LS | half T-LS, half X-LS | the same |

**References:**

- T-EQ: every tech name, equal weight, long in UP, cash in DOWN.
- T-LONG under both filters (liquidity UP and SPY above its 200-day average).
- LiquidityBulls v1: OLD68, both filters, 10% stop.
- SPY total return.

**Windows:**

- **2019-01-02 to 2026-12-24 (primary)**, with the halves 2019–2022 and 2023–2026.
- 2008–2018 as a reference outside the window the owner trusts. It is not used in any verdict.

## 4. The verdicts, fixed in advance

All are judged on 2019–2026, first-Friday formation, 10% stops.

| | Test | Pass if |
|---|---|---|
| **V1** | Tech long in liquidity UP | T-LONG returns more a year than T-EQ, **and** its return ÷ max drawdown is at least LiquidityBulls v1's |
| **V2** | The tech shorts are real short candidates | The tech bear basket, held long with no stop and no gate, returns less a year than tech equal weight held the same way, in **both** halves |
| **V3** | Shorting in DOWN beats cash in DOWN | T-SWITCH's return ÷ max drawdown is at least T-LONG's |
| **V4** | Long/short works in the other sectors | X-LS returns more than zero a year after costs and borrow, in **both** halves |

**What follows from the verdicts:**

- If V1 and V3 pass, "tech liquidity switch" (T-SWITCH) can be proposed for paper tracking.
- If V1 passes but V3 fails, T-LONG can be proposed instead.
- If V4 passes, X-LS can be proposed as a market-neutral sleeve.
- If V2 fails, the tech bear label is not a short signal, whatever V3 shows.

## 5. Explorations (post-hoc labels)

These are named in advance, and every result is a hypothesis:

- 15% stops and no stops;
- tech shorts by the bottom third of composite every month, in place of the bear label;
- tech shorts by RICH price state among non-bulls;
- other-sector long/short by the labels (bulls against bears, in sectors with both);
- T-HEDGE, T-SHORT, X-HEDGE, X-DOWN, ALL-LS;
- calendar years and the liquidity regimes since 2019;
- the 2008–2018 reference;
- the as-run formation;
- the candidates now: tech bulls, tech bears, and each other sector's top and bottom thirds on the latest models.

---

## 6. Results

First-Friday formation, prices to 2026-12-24, after costs and the borrow fee. Each cell reads return a year / worst
drawdown / return ÷ worst drawdown, over 2019-01-02 to 2026-12-24 unless stated. Tables:
`long_short_2019.py report OUT.json`.

### 6.1 The verdicts (pre-declared)

| | Result | Numbers (10% stops) |
|---|---|---|
| **V1** tech long in liquidity UP | **FAIL** | T-LONG returned +23.8% a year against +20.9% for T-EQ, but its return ÷ max drawdown was 1.09 against 1.25 for LiquidityBulls v1 (worst drawdown −21.9% vs −11.9%) |
| **V2** tech bears are short candidates | **PASS** | The bear basket lagged tech equal weight in both halves: +20.2% vs +22.1% (2019–22), +33.4% vs +39.4% (2023–26) |
| **V3** short in DOWN beats cash in DOWN | **FAIL** | T-SWITCH 0.22 against T-LONG 1.09 |
| **V4** long/short in the other sectors | **FAIL** | X-LS +2.3% a year in 2019–22 and −0.4% in 2023–26 |

The verdicts are the same with 15% stops, with no stops, and under the as-run formation. By section 4, nothing is
proposed.

### 6.2 Why the shorts fail: the bears lagged but still rose

The tech bear basket rose **+26.6% a year** over 2019–2026, against +30.4% for all tech. Lagging by 4 points does not
pay for shorting something that rises 27% a year. Shorting tech bears while liquidity was DOWN (T-SHORT):

- lost 8.9% a year, with a worst drawdown of −66.6% (2019 to 2024);
- lost 35.3% in 2019, when liquidity was DOWN on 92% of days and tech rallied;
- lost 29.6% in 2023 and 18.4% in 2024;
- made money only in 2022 (+12.5%), 2025 (+13.5%) and 2026 (+15.1%).

Liquidity DOWN did not mean tech went down. Over 2019–2026, DOWN regimes held 2019, most of 2022, late 2023 and most of
2024. The shorts paid only where the bear names themselves fell: in 2022, and in 2025–2026, when the low-rated
software names (CRM, NOW, ADBE among them) fell.

The bear label is also thin. It averaged 2.2 tech names a month, and the bottom-third fallback was used in 68 of 93
months. The other short signals (the bottom third every month, or RICH non-bulls) also lost money as shorts. The best
long/short pair, long bulls and short RICH non-bulls, made +6.0% a year with a −29.3% drawdown.

**In the other sectors, the composite barely separates winners from losers.** Over 2019–2026:

| Non-tech basket | Return a year |
|---|---|
| Top thirds | +17.8% |
| Equal weight | +16.9% |
| Bottom thirds | +16.6% |

A 1.2-point spread does not survive costs and a 0.5% borrow fee. The label-based version (bulls against bears) made
+2.5% a year, and was below zero in the 2008–2018 reference.

### 6.3 The long side: strong returns, but the crashes came in liquidity UP

| Book | 2019–2026 | 2019–2022 | 2023–2026 |
|---|---|---|---|
| **T-LONG** (tech bulls, liquidity UP) | **+23.8% / −21.9% / 1.09** | +16.9% / −21.7% / 0.78 | +31.3% / −21.9% / 1.43 |
| T-LONG, both filters (+ SPY trend) | +18.4% / −17.0% / 1.09 | +12.7% / −17.0% / 0.75 | +24.5% / −16.7% / 1.47 |
| T-EQ (all tech, liquidity UP) | +20.9% / −23.0% / 0.91 | +17.0% / −23.0% / 0.74 | +25.0% / −19.5% / 1.28 |
| LiquidityBulls v1 | +14.8% / −11.9% / 1.25 | +10.2% / −11.9% / 0.86 | +19.7% / −5.7% / 3.45 |
| SPY | +16.3% / −33.7% / 0.48 | +13.1% / −33.7% / 0.39 | +19.6% / −18.8% / 1.05 |

- **T-LONG returned the most of any book**, +7.5 points a year above SPY, with two-thirds of SPY's drawdown.
- **Its worst drawdown came in liquidity UP:**
  - first-Friday formation: from 2024-03-07 to the tariff fall of 2025-04-08 (liquidity had turned UP on 2025-03-13);
  - as-run formation: the 2020 crash, −29.0% (liquidity UP since 2019-12-02).

  The 2008 lesson holds in the trusted window too.
- **The bull label's edge in tech is recent.** Held ungated with no stop, the bulls lagged all tech in 2019–2022
  (+20.0% vs +22.1%) and led in 2023–2026 (+50.1% vs +39.4%).
- **The 10% stop was the best stop for T-LONG:** return ÷ drawdown of 1.09, against 0.79 at 15% and 0.71 with none.

**X-HEDGE** holds the top thirds always, and shorts the bottom thirds in DOWN. It gave +8.4% / −20.5% / 0.41: the
hedge cost return and did not cut the drawdown.

### 6.4 Calendar years

| Year | T-LONG | T-SWITCH | T-SHORT | X-LS | LiquidityBulls v1 | SPY | Liquidity UP |
|---|---|---|---|---|---|---|---|
| 2019 | +8.2% | −31.5% | −35.3% | −3.3% | +7.5% | +31.2% | 8% |
| 2020 | +30.3% | +13.6% | −12.5% | +5.1% | +9.9% | +18.3% | 83% |
| 2021 | +49.2% | +49.2% | +0.1% | +0.5% | +31.1% | +28.7% | 100% |
| 2022 | −11.5% | −2.1% | +12.5% | +7.1% | −4.8% | −18.2% | 7% |
| 2023 | +36.8% | −8.6% | −29.6% | −0.5% | +19.9% | +26.4% | 49% |
| 2024 | +12.8% | −12.7% | −18.4% | −1.9% | +17.3% | +24.9% | 37% |
| 2025 | +39.6% | +51.7% | +13.5% | +6.8% | +12.7% | +17.9% | 46% |
| 2026 | +38.2% | +53.2% | +15.1% | −5.6% | +29.7% | +10.0% | 62% |

The liquidity regimes since 2019 (switches at the close):

| UP from | DOWN from |
|---|---|
| 2019-12-02 | 2020-09-30 |
| 2020-12-01 | 2022-01-27 |
| 2023-03-24 | 2023-08-24 |
| 2023-12-05 | 2024-05-13 |
| 2025-03-13 | 2025-08-28 |
| 2026-03-31 | 2026-11-09 |

That is twelve switches in eight years.

### 6.5 The candidates now (latest models)

- **Tech bulls (long, 14):** MU, INTC, AVGO, TXN, PLTR, NVDA, ORCL, AMAT, LRCX, GLW, ACN, CSCO, AMD, MSFT.
- **Tech bear-labelled (2):** CRM and NOW, both at a composite of 1.60. The bottom third adds HPQ, QCOM, PANW, ADBE, MRVL
  and INTU.
- **Other sectors:** the top and bottom thirds are in the report's `now` table.

Liquidity is DOWN, so T-LONG is in cash. These are not short recommendations: the shorts lost money in the backtest.

### 6.6 The hindsight in these results

- The 2019 window was chosen after the 2008 failure (section 1).
- The verdicts that failed did so in the window most favourable to the long side.
- None of this enters a model, a fact sheet or a method rule.

