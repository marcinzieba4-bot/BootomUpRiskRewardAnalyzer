# Tech and health bulls above their 50-day average, in liquidity UP regimes (HINDSIGHT)

**Status: pre-declared, before the first run.** Sections 1–5 were written and committed before any result existed.
Results go in section 6.

Code: `tech_health_ma50.py` (`compute OUT.json`, then `report OUT.json`). It uses the LiquidityBulls engine on the 182
US-dollar series (`RETRO_UNIVERSE=wide182`).

The repository's one rule applies: nothing here enters a model, a fact sheet, a builder or a method rule. Results are
labels and hypotheses.

## 1. The owner's proposal, and the hindsight in it

The owner proposed this book:

- **Be invested** only while the net-liquidity regime is UP.
- **Hold** the tech and health stocks rated bullish whose price is above their 50-day average.
- **Stop** each position at a loss of 10–15%.

Part of the idea is already seen, so it is not out of sample:

- **Tech and health** come from `SECTOR_SPLIT.md`. There, tech and health bulls beat their equal-weight basket in both
  eras (6.4).
- **The bull label lost on the 13 tech names added later** (`SECTOR_SPLIT.md` 6.2). The out-of-sample test (H4) is
  therefore likely to be hard.
- **The liquidity filter alone failed** its pre-declared test in `NET_LIQUIDITY_GATE`. It kept the 2020 crash, which
  came while liquidity was rising.

Part of it is new:

- **The 50-day average filter** has not been tried on these books. Its length (50) is the owner's choice, not tuned.
- **The stops** come from the owner's range.

## 2. The selection

Each month's picks are made at the formation:

- **Sectors:** the TECH (24) and HEALTH (24) buckets of `regime_select.py`, 48 of the 182 series. HEALTH includes the
  insurers and pharmacies (UNH, ELV, CVS), as the bucket stands.
- **The bull label:** the composite (`metrics.proxy_composite`) of the stock's first model of the month is at least
  2.375.
- **Above the 50-day average:** at the close of the trading day before the entry, the stock's total-return level is
  above its own 50-day average (`tilt_switch.MA50`). A stock needs at least 60 trading days of prices before that day.
  Otherwise it does not qualify.
- **Weighting:** equal weight across the names that pass. The book holds the last three monthly sets together. A month
  with no name adds nothing to the mix, and the book holds cash only when all three months are empty. There is no
  minimum number of names and no fallback.

**Formation: first Friday.** The picks are read from the models dated by the 7th (`RETRO_FORM=first7`), as in
`SECTOR_SPLIT.md`. The as-run formation is reported as a sensitivity.

## 3. Stops, the gate and the books

**Stops.** Each stop is a fixed loss from the purchase price, checked at each close; the stock is sold at the next
close. A stopped name is not bought back within the month. Costs are 0.10% a trade.

| Stop | Status |
|---|---|
| FIX10 (10%) | Primary |
| FIX12 (12.5%) | Reported |
| FIX15 (15%) | Reported |

**The gate (primary): liquidity UP alone.** The BAND25 regime (`NET_LIQUIDITY_SMOOTH`): the 20-day change of the
100-day average of net liquidity, with a ±0.25% band. While it is DOWN, the book holds cash at the fed funds rate.
Each switch costs 0.10%.

Each book is also shown three other ways:

- under both filters (liquidity UP and SPY above its 200-day average, as LiquidityBulls);
- under the trend filter alone;
- ungated.

**The books** (sectors are tech and health, in every universe):

| Book | What it holds |
|---|---|
| **MAIN** | Bulls above the 50-day average |
| NO-MA | Bulls, no 50-day filter (does the filter add?) |
| EQ-MA | Every name above the 50-day average, no label (does the label add?) |
| EQ | Every name, equal weight |
| LiquidityBulls v1 | The live strategy: bull label in all sectors, OLD68, both filters, FIX10 (also shown on W182) |

**Universes:**

| Universe | Tech and health names |
|---|---|
| W182 (primary) | 48 |
| OLD68 | 19 |
| MORE114 | 29 (the names built after LiquidityBulls was frozen) |

**Eras:** 2008–2026, 2008–2016 and 2017–2026.

## 4. The verdicts, fixed in advance

All four are judged on W182 unless stated, with the liquidity gate and FIX10.

| | Test | Pass if |
|---|---|---|
| **H1** | Does the 50-day filter help? | MAIN's return ÷ max drawdown is at least NO-MA's in both 2008–2016 and 2017–2026 |
| **H2** | Does the bull label help on top of the 50-day filter? | MAIN returns more a year than EQ-MA in both eras |
| **H3** | Is it better than the live strategy? | MAIN's return ÷ max drawdown is at least that of LiquidityBulls v1 (OLD68, both filters, FIX10) in both eras |
| **H4** | Does it hold out of universe? | On the 29 MORE114 names, MAIN returns more a year than EQ over 2008–2026 |

**Stop robustness.** Each verdict is also computed with FIX12 and FIX15 (for H3, LiquidityBulls keeps its own FIX10).
A verdict "holds across stops" only if it passes under all three.

**What follows from the verdicts:**

- If H1–H4 all pass, and H3 holds across stops, the book can be proposed to the owner as a new strategy for paper
  tracking.
- If H3 fails, LiquidityBulls stays the live strategy.

## 5. Explorations (post-hoc labels)

These are named in advance, and every result is a hypothesis:

- the other gates (both filters, trend alone, ungated);
- FIX10 with re-entry after a close above the 50-day average (`FIX10+MA50`);
- trailing stops of 10% and 15%;
- tech alone and health alone;
- the number of names per month, and the months with none;
- the as-run formation;
- the picks now: tech and health bulls on their latest model, above their 50-day average at the close of 2026-12-24.

---

## 6. Results

*(Filled in after the run.)*
