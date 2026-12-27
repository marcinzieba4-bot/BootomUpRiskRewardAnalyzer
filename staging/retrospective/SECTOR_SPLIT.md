# Sector split: the bull label for growth sectors, value for the rest (HINDSIGHT)

**Status: pre-declared, before the first run.** Sections 1–5 were written and committed before any result existed.
Results go in section 6.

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

*(Filled in after the run.)*
