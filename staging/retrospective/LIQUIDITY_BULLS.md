# LiquidityBulls

Of 182 US stocks, the ten our AI-written company models rate bullish with the fastest quarterly earnings growth,
held only while Fed net liquidity is rising and the market trend is up. Otherwise the book is in cash.

*Strategy document v2.0 · 27 December 2026 · backtest through 24 December 2026 · version 2.0 paper-tracked from
28 December 2026 (version 1.0 from 7 December 2026).* The research behind it is in `staging/retrospective/` of the
BootomUpRiskRewardAnalyzer repository (NET_LIQUIDITY_SMOOTH.md, NET_LIQUIDITY_GATE.md, LIQUIDITY_BULLS_WIDE.md,
BULL_SELECTION_182.md). Model output, not investment advice.

## 1. Summary

**What it holds.**

- **The stocks:** 182 US stocks with point-in-time company models.
- **Each month's picks:** ten of the stocks the models rate Bull or Extreme Bull. These are the ten with the highest
  earnings-per-share growth in their latest reported quarter, with at most three from one sector.
- **The book:** the last three monthly picks, equally weighted. That is 10 to 30 names, 20 today. Each position has a
  10% stop.

**When it holds them.** Only while two filters are both on:

1. **Liquidity.** The Fed's net liquidity (balance sheet less the Treasury's cash account and reverse repos) is in a
   rising regime. Its 100-day average must have risen more than 0.25% over 20 trading days, and the regime holds until
   it falls more than 0.25%.
2. **Trend.** SPY is above its 200-day average.

When either filter is off, the whole book is in cash at the federal funds rate. In the backtest the book was invested
on 44% of the days since 2019 and 48% since 2008.

**Why two filters.** They catch different falls:

- the liquidity regime sat out the slow, Fed-driven bear markets of 2018 and 2022;
- the trend filter sat out the fast crashes that came while liquidity was still rising: 2008, 2020 and spring 2025.

**Backtest, after costs** (daily; cash at the federal funds rate; return a year compounded):

| | Return / yr | Volatility | Sharpe | Max drawdown | Return / max DD | Invested |
|---|---|---|---|---|---|---|
| **LiquidityBulls v2, 2019–2026** (liquidity data trusted) | **+15.5%** | 10.6% | **1.42** | **−11.1%** | **1.40** | 44% |
| LiquidityBulls v2, 2008–2018 | +11.6% | 14.2% | 0.84 | −27.5% | 0.42 | 50% |
| LiquidityBulls v2, 2008–2026 (full history) | +13.2% | 12.8% | 1.03 | −27.5% | 0.48 | 48% |
| All bulls of the 182, same filters (v1's pick), 2019–2026 | +11.8% | 8.1% | 1.42 | −12.2% | 0.97 | 44% |
| The ten picks always held, 2019–2026 | +26.3% | 18.5% | 1.36 | −20.0% | 1.32 | 100% |
| SPY, 2019–2026 | +16.3% | 19.3% | 0.88 | −33.7% | 0.48 | 100% |
| SPY, 2008–2026 | +11.2% | 19.8% | 0.63 | −51.5% | 0.22 | 100% |

**What version 2.0 changed.** Version 1.0 held every bull among 68 stocks picked at random. Version 2.0 has three changes:

- it widens the list to all 182 series;
- it keeps ten bulls a month, ranked by earnings growth;
- it caps each sector at three.

Against holding every bull of the 182 under the same filters, since 2019 it added 3.7 points a year (+15.5% against
+11.8%), with a slightly shallower drawdown. It beat all bulls before 2019 too.

**The trade-off.** Since 2019 it earned a little less than SPY (+15.5% against +16.3% a year), with a third of SPY's
worst drawdown (−11.1% against −33.7%) and about half its volatility. Holding the ten picks all the time earned
+26.3% with a −20.0% drawdown. This is a drawdown-first strategy.

**The caveats.**

- Before 2019 its worst drawdown was −27.5% (2010–2011), when the trend filter switched in and out of a choppy market.
- Part of the pre-2019 gain came from one stock: FNMA in 2013. Without it the full-history return is +11.9% a year.
- The ten picks were chosen from nine rules tried on this history.
- The full list is in section 6.

## 2. The signal sources

| Source | What it gives | How often | Used from |
|---|---|---|---|
| **The company models** | A point-in-time model of each of the 182 companies, written by an AI analyst from its SEC filings (10-K, 10-Q, earnings releases, guidance) with every fact dated by its publication. Each model scores its fundamental signals from 1 (Bear) to 4 (Extreme Bull) and weights them into a composite. Its fact sheet holds the reported quarterly EPS, each with its publication date. | Weekly editions; the strategy reads each company's first model dated by the 7th of the month. | The next trading day after the month's set is complete. |
| **Fed H.4.1** | Total assets, the Treasury General Account (TGA) and reverse repos with others, each Wednesday. Net liquidity = total assets − TGA − reverse repos. | Weekly, released Thursday afternoon. | The Monday after: the level is used only after the Friday that follows its Wednesday. |
| **SPY** | The total-return index (dividends reinvested) and its 200-day average. | Every close. | That close. |
| **Fed funds (H.15)** | The effective federal funds rate, earned on cash. | Daily. | — |

The models are research written point in time: a model dated D uses only filings public before D. The strategy uses two
numbers from each:

- **The composite.** A stock is **bullish** when it is at least **2.375**, the midpoint between the Base (2.0) and Bull
  (2.75) scenario centres, so it reads closer to Bull or Extreme Bull than to Base.
- **Latest-quarter EPS growth.** The latest reported quarter's EPS against the same quarter a year earlier, from
  prints published by the model's date, capped at ±300%.

## 3. The rules

| Rule | Setting |
|---|---|
| Universe | The 182 US-dollar series with point-in-time company models, each from its listing or first year of earnings. The ten sector buckets: tech, media and telecom, energy, materials, industrials, consumer discretionary, staples, health, financials, utilities. |
| Monthly picks | Each company's first model dated by the 7th of the month. Take the bulls (composite ≥ 2.375). Rank them by latest-quarter EPS growth; a bull without a reading ranks last; ties go to the higher composite, then the ticker. Walk down the ranking and take each name unless its sector already has three; stop at ten. Equal weight. With fewer than three bulls in all, the top third by composite (this never happened). |
| The book | The last three monthly picks held together, each a third of the money: 10 to 30 names. A name in all three picks weighs 10%; in one, 3.3%. |
| Purchase day | The trading day after the month's set of models is complete. The book rolls to the new mix on that day. |
| Stop | 10% below each position's purchase price on its monthly purchase day. A stopped position sits in cash until the next purchase day. |
| Filter 1: liquidity | MA = the 100-day average of daily net liquidity; c20 = the change in MA over 20 trading days. UP once c20 > +0.25%, DOWN once c20 < −0.25%; inside the band the regime holds. |
| Filter 2: trend | UP while SPY's total-return index closes above its 200-day average. |
| The gate | Invested on a day only if both filters read UP at the previous close. Buy or sell the whole book at the close on the day the gate changes. |
| Cash | Earns the effective federal funds rate. |
| Costs | 0.10% of the money traded at each purchase day, each stop and each switch in or out. |

## 4. Sizing and risk

- **All in or all out.** There is no partial exposure and no leverage. A switch moves the whole book.
- **Concentrated inside the book.** 10 to 30 names, at most 10% each, and at most three of each month's ten from one
  sector. Over the backtest the largest sector averaged 29% of a month's picks (35% without the cap). In 2025–2026
  the picks leaned to tech (semiconductors above all), then health, financials and energy.
- **One stock can move the book.** In 2013 FNMA, in conservatorship and quoted over the counter, rose about 476% in four
  months. It sat in six straight monthly picks, so it carried that year's +81.6% and caused the −23.4% drawdown that
  followed. Since 2019 the biggest movers among the picks rose 100–250% in a year (NVDA in 2023, MU in 2025):
  large, but nothing like FNMA. A ten-name pick can still lean on one or two names.
- **The stop caps single names, not the book.** In the 2020 crash the trend filter held the book to −9.8%, against
  −33.7% for SPY and −18.3% for the same picks always held.
- **What it does not protect against.**
    - A sudden fall while both filters are on.
    - Whipsaws. The trend filter can flip several times in a choppy month.
    - Choppy markets that switch the filters on near highs and off near lows. 2010–2011 produced the full history's
      worst drawdown: −27.5% from April 2010 to December 2011, recovered in March 2013.
- **Correlation.** When invested it is a long-only US equity book. The return comes from being out at the right times
  and from the picks beating SPY while in.

## 5. The backtest

The Backtest tab has the charts, every period and calendar year, the crash table and the sector-cap test. The main points:

| SPY's worst falls | SPY | LiquidityBulls v2 | The ten picks always held | How it was avoided |
|---|---|---|---|---|
| May 2008 – Mar 2009 | −51.5% | −0.2% | −44.0% | Trend filter (liquidity was rising) |
| Feb – Mar 2020 | −33.7% | −9.8% | −18.3% | Trend filter, about a week into the fall |
| Jan – Oct 2022 | −24.5% | +0.6% | +2.0% | Liquidity regime DOWN (and energy picks) |
| Sep – Dec 2018 | −19.3% | +0.6% | −17.7% | Liquidity regime DOWN |
| Feb – Apr 2025 | −18.8% | −1.7% | −15.0% | Liquidity regime DOWN, then the trend filter |
| Apr – Oct 2011 | −18.6% | −8.9% | −19.9% | Trend filter, late |

**Calendar years since 2019** (2026 to 24 December):

| | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|
| Invested | 8% | 60% | 100% | 6% | 49% | 37% | 31% | 60% |
| **LiquidityBulls v2** | **+8.3%** | **+10.6%** | **+12.9%** | **+2.2%** | **+17.0%** | **+16.4%** | **+21.5%** | **+38.1%** |
| All bulls, same filters | +6.3% | +1.5% | +25.6% | −2.0% | +19.0% | +16.2% | +14.0% | +15.9% |
| SPY | +31.2% | +18.4% | +28.7% | −18.2% | +26.2% | +24.9% | +17.7% | +9.8% |

Every year since 2019 was positive. Over the full history 15 of 18 full years were positive. The worst were 2011
(−11.8%), 2015 (−6.5%) and 2010 (−6.2%).

**Other sets of stocks** (both filters, 2019–2026):

| Stocks | Return / yr | Max DD | Return / max DD | All bulls, same filters |
|---|---|---|---|---|
| Half A of the 182 (top 5) | +17.5% | −10.9% | 1.60 | +12.2% |
| Half B of the 182 (top 5) | +12.0% | −13.8% | 0.86 | +11.4% |
| The original 68 (top 10) | +17.1% | −11.0% | 1.55 | — |
| The 114 added later (top 10) | +10.8% | −13.1% | 0.82 | +9.5% (the wide study) |

## 6. How this version was chosen, and the hindsight in it

**Version 1.0** (9 December 2026) is the end of four studies, each with its rules written down before its first run:

1. NET_LIQUIDITY_SWITCH: net liquidity above or below its 100-day average. Failed.
2. NET_LIQUIDITY_SLOPE: the direction of the 100-day average. Better, still failed.
3. NET_LIQUIDITY_SMOOTH: the ±0.25% band that turns the direction into multi-month regimes.
4. NET_LIQUIDITY_GATE: four versions on the bull stocks of 68.
    - **The liquidity filter alone failed its pre-declared test.** It kept the worst drawdown, the 2020 crash, which
      came while liquidity was rising.
    - **The version with both filters** was listed in advance as a variant and gave the shallowest drawdown since 2017
      on all four sets of stocks. **It was picked after the run.**

Version 1.0 held every bull among the 68: +15.1% a year since 2017 with a −12.1% worst drawdown.

**Version 2.0** (27 December 2026) came from three further studies:

5. LIQUIDITY_BULLS_WIDE: v1's rules on all 182 series. **The filters carried over; the bull label did not.** On the
   114 later names the bulls trailed an equal-weight basket.
6. BULL_SELECTION_182: nine ways to keep ten of each month's bulls, with four checks fixed before the first run:
   - beat all bulls before 2019 and since;
   - beat them under both filters;
   - beat them on both halves of the stocks.

   Only latest-quarter EPS growth passed all four.
    - Momentum earned the most since 2019 (+19.0% a year) but trailed all bulls before it.
    - The composite score and the score + momentum mix also failed before 2019.
7. The sector cap (BULL_SELECTION_182.md, section 7): added by the owner when v2 was adopted and tested before it was
   deployed. It passed all four checks. Against the uncapped rule it cost 0.6 points a year since 2019 and cut the
   largest sector's share from 35% to 29%.

**What carries hindsight:**

- The liquidity regime (the 100-day average, the 20-day change, the 0.25% band) was chosen on the 2008–2026
  liquidity path, after seeing how its regimes lined up with markets since 2017.
- The two filters were picked on 2017–2026 results. Before 2017 the trend filter alone did better.
- The EPS-growth rule was the one survivor of nine tried on 2008–2026, so its edge may be partly chance.
- One stock carries part of the pre-2019 record. Without FNMA (2012–2017 picks), v2's 2008–2026 return under the
  filters is +11.9% a year instead of +13.2%. With no filters in 2008–2018, its margin over all bulls falls from
  3.2 to 1.7 points. Since 2019 nothing changes (BULL_SELECTION_182.md, section 7.4).
- Its margin is thin on one test. If each month waits for every company's model instead of the first Friday, the
  uncapped rule misses one stock half by 0.2 points a year.
- The 182 stocks were chosen in 2026. They include the historical top-50 names the history needs, but today's large
  caps still include the winners.
- The company models are point in time, but the method that builds them was refined with later data in view.

**What does not:**

- The bullish label is the models' own and was never fitted to returns.
- The EPS growth figures are reported prints, each used only after its publication date.
- The trend filter is a standard 200-day average, not tuned.
- Every signal uses only data public at the time.
- Costs, the stop and the cash rate are applied every day.

**Review triggers.**

- **Re-examine** the strategy if a live drawdown passes −15% (beyond the worst since 2019).
- **Re-examine** if 12 months of live signals trail all bulls under the same filters by more than 5 points.
- **Re-examine** if 12 months of live signals trail SPY by more than 10 points while invested over half the time.
- **Stop paper-tracking** if a live drawdown passes −28% (the worst in the full history).

## 7. Running it

| When | What |
|---|---|
| Every close | Read SPY's total-return index against its 200-day average. If the gate changes, trade the whole book at the close. |
| Thursday, 4:30 pm ET | The Fed publishes H.4.1 for Wednesday. Compute net liquidity; the rules use it from the following Monday. |
| Each month, after the 7th | Rank the bulls of the company models dated by the 7th by latest-quarter EPS growth and take ten, at most three a sector. On the purchase day the book rolls to the three newest picks and the stops reset. |
| Each update of this page | What is on now shows the filters, the hurdle for liquidity to turn UP, today's ten picks and the book the rules would buy. |

**Performance is reported in three parts:**

- **Since 28 December 2026:** version 2.0, paper-tracked, with each signal as published.
- **7–24 December 2026:** version 1.0 was paper-tracked and in cash throughout, since liquidity was DOWN.
- **Before that:** the backtest, version 2.0's rules on point-in-time signals.

## 8. Glossary

- **Net liquidity:** Fed total assets − Treasury General Account − overnight reverse repos with others (H.4.1).
- **Composite:** a company model's weighted fundamental score, 1 (Bear) to 4 (Extreme Bull).
- **Latest-quarter EPS growth:** the most recent reported quarter's earnings per share against the same quarter a
  year earlier, capped at ±300%.
- **Return / max drawdown (Calmar):** the yearly return divided by the worst peak-to-trough fall.
- **Ulcer index:** the root mean square of the daily drawdown; it grows with both the depth and the length of
  drawdowns.
