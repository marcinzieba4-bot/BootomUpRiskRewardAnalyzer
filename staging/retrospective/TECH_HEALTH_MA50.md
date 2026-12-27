# Tech and health bulls above their 50-day average, in liquidity UP regimes (HINDSIGHT)

**Status: run.** Sections 1–5 were written and committed (fb823183630) before any result existed. Section 6 has
the results; everything in it beyond the four verdicts is post-hoc.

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

First-Friday formation, prices to 2026-12-24, after costs. Each cell reads return a year / worst drawdown / return ÷
worst drawdown. Liquidity was UP on 60% of days. Tables: `tech_health_ma50.py report OUT.json`.

### 6.1 The verdicts (pre-declared): all four fail

| | FIX10 (primary) | FIX12 | FIX15 |
|---|---|---|---|
| **H1** 50-day filter helps (MAIN vs NO-MA) | FAIL: 0.26 vs 0.28; 0.98 vs 1.04 | FAIL | FAIL |
| **H2** label helps on top of it (MAIN vs EQ-MA) | FAIL: +10.5% vs +10.7%; +18.6% vs +13.9% | PASS (+12.0% vs +11.8%) | FAIL (tie in 2008–16) |
| **H3** beats LiquidityBulls v1 | FAIL: 0.26 vs 0.29; 0.98 vs 1.26 | FAIL | FAIL |
| **H4** holds on MORE114 (MAIN vs EQ) | FAIL: +9.8% vs +10.9% | FAIL | FAIL |

Each pair gives 2008–2016, then 2017–2026. The as-run formation fails all four under FIX10 too. By the rule of section
4, the book is not proposed, and LiquidityBulls stays the live strategy.

### 6.2 Why: the liquidity filter alone kept the 2008 crash

| W182, FIX10 | 2008–2026 | 2008–2016 | 2017–2026 |
|---|---|---|---|
| MAIN, liquidity gate (the proposal) | +14.7% / −39.7% / 0.37 | +10.5% / −39.7% / 0.26 | +18.6% / −19.0% / 0.98 |
| MAIN, both filters | +13.2% / −23.4% / 0.56 | +9.7% / −23.4% / 0.42 | +16.4% / −13.9% / 1.18 |
| MAIN, trend filter alone | +17.5% / −23.3% / 0.75 | +12.9% / −23.3% / 0.55 | +21.8% / −22.0% / 0.99 |
| LiquidityBulls v1 (OLD68, both filters) | +11.6% / −27.2% / 0.43 | +8.0% / −27.2% / 0.29 | +15.1% / −11.9% / 1.26 |

The worst drawdown ran from 2008-06-05 to 2009-03-03. **Liquidity was UP on every day of 2008**, because the Fed's
balance sheet grew as it lent into the crisis. The book lost 24.2% in 2008, against −0.3% for LiquidityBulls, whose
trend filter had it in cash. This repeats the finding of `NET_LIQUIDITY_GATE`: liquidity alone fails in a crash the
Fed fights. In 2020 the same happened on a smaller scale. The book fell 19.0% inside the year, its worst drawdown since 2017,
against −13.9% with both filters, and ended the year +12.2%.

**With the SPY trend filter added** (post-hoc), the same selection:

- has a worst drawdown of −23.4%;
- beats LiquidityBulls v1 in 2008–2016 (0.42 vs 0.29);
- trails it in 2017–2026 (1.18 vs 1.26 first Friday; 0.88 vs 1.10 as run).

### 6.3 The 50-day filter, the stops, and the sectors (post-hoc)

**The 50-day filter cost return and did not cut the drawdown under the liquidity gate.** Under both filters it trimmed
the worst drawdown a little:

| Universe, both filters | With 50-day filter | Without |
|---|---|---|
| W182 | −23.4% | −26.0% |
| OLD68 | −19.6% | −23.4% |

It also cut the return by about 0.7 points a year.

**No stop wins in both eras.** On W182 MAIN with the liquidity gate:

| Stop | 2008–2016 | 2017–2026 |
|---|---|---|
| FIX10 | 0.26 | **0.98** |
| FIX12 | **0.33** | 0.80 |
| FIX15 | 0.32 | 0.75 |
| TRAIL15 | **0.34** | 0.92 |
| No stop | 0.26 | 0.70 |

Any stop beats none since 2017, where a stop cuts the worst drawdown from −28.3% to −19 to −25%.

**The edge is in tech, and in the original names.**

| Sleeve, liquidity gate | Bulls above the 50-day average | Equal weight |
|---|---|---|
| Tech | +18.4% a year (2008–2026) | +15.1% |
| Health | +10.0% | +10.2% |

- In health, the selection added nothing.
- On the 29 later names, the bulls trailed equal weight under every gate except the trend filter alone.
- On OLD68's 19 names, MAIN under both filters gave +17.3% / −19.6% / 0.88 (2008–2026), against 0.43 for LiquidityBulls
  v1. Those are the names on which the tech and health idea was formed, so this is not evidence.

**Recent years are strong.** The book beat equal weight by +11.2 points in 2024 and +10.0 in 2025 and by +8.5 in
2026 (to 2026-12-24).

### 6.4 The picks now

Tech and health bulls on their latest models. The 50-day test is at the close of 2026-12-24.

| | Names |
|---|---|
| **Above the 50-day average (11)** | AVGO +18.0%, ABBV +1.2%, TXN +2.0%, PLTR +15.3%, ORCL +2.7%, ABT +2.0%, CSCO +23.7%, DHR +4.1%, TMO +4.8%, MRNA +8.2%, BAX +2.8% |
| Below (10) | MU, INTC, LLY, NVDA, AMAT, LRCX, GLW, ACN, AMD, MSFT |

Liquidity is DOWN (`liquidity_now.py`), so the proposal would be in cash now.

### 6.5 The hindsight in these results

- Tech and health were chosen after `SECTOR_SPLIT.md`, so the W182 and OLD68 results restate a seen effect. MORE114 is
  the only clean test, and it failed.
- Section 6.2's "add the trend filter" restates `NET_LIQUIDITY_GATE`. It is not a new finding.
- None of this enters a model, a fact sheet or a method rule.
