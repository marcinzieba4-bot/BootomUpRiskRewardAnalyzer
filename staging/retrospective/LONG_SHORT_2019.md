# Tech long, tech short and sector long/short in liquidity regimes, 2019–2026 (HINDSIGHT)

**Status: pre-declared, before the first run.** Sections 1–5 were written and committed before any result existed.
Results go in section 6.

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
