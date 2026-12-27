# LiquidityBulls

US stocks that our AI-written company models rate bullish, held only while Fed net liquidity is rising and the
market trend is up. Otherwise the book is in cash.

*Strategy document v1.0 · 9 December 2026 · backtest through 8 December 2026 · paper-tracked from 7 December 2026.*
The research behind it is in `staging/retrospective/` of the BootomUpRiskRewardAnalyzer repository
(NET_LIQUIDITY_SMOOTH.md, NET_LIQUIDITY_GATE.md). Model output, not investment advice.

## 1. Summary

**What it holds.** The stocks among 68 US large caps whose fundamental model reads Bull or Extreme Bull. That is
usually 15 to 40 names each month (4 to 42 since 2008), equally weighted, with a 10% stop on each position.

**When it holds them.** Only while two filters are both on:

1. **Liquidity.** The Fed's net liquidity (balance sheet less the Treasury's cash account and reverse repos) is in a
   rising regime. Its 100-day average must have risen more than 0.25% over 20 trading days, and the regime holds until
   it falls more than 0.25%.
2. **Trend.** SPY is above its 200-day average.

When either filter is off, the whole book is in cash at the federal funds rate. In the backtest the book was invested
on 44% of the days since 2017 and 48% since 2008.

**Why two filters.** They catch different falls:

- the liquidity regime sat out the slow, Fed-driven bear markets of 2018 and 2022;
- the trend filter sat out the fast crashes that came while liquidity was still rising (2020, spring 2025).

**Backtest, after costs** (daily; cash at the federal funds rate; return a year compounded):

| | Return / yr | Volatility | Sharpe | Max drawdown | Return / max DD | Invested |
|---|---|---|---|---|---|---|
| **LiquidityBulls, 2017–2026** (the era the version was chosen on) | **+15.1%** | 8.4% | **1.72** | **−12.1%** | **1.25** | 44% |
| LiquidityBulls, 2008–2016 (before that era) | +7.5% | 10.3% | 0.76 | −28.1% | 0.27 | 52% |
| LiquidityBulls, 2008–2026 (full history) | +11.5% | 9.4% | 1.21 | −28.1% | 0.41 | 48% |
| Bull stocks always held, 2017–2026 | +20.4% | 15.8% | 1.25 | −21.9% | 0.93 | 100% |
| SPY, 2017–2026 | +14.3% | 18.2% | 0.83 | −33.7% | 0.43 | 100% |
| SPY, 2008–2026 | +11.0% | 19.7% | 0.63 | −51.5% | 0.21 | 100% |

**The trade-off.** Since 2017 the filters gave up about five points a year against holding the bull stocks all the
time. In exchange they cut the worst drawdown from −22% to −12% and nearly halved the volatility. This is a
drawdown-first strategy.

**The caveat.** Before 2017 the liquidity filter did not help: the regime was rising through the 2008–2011 crises
(quantitative easing). The trend filter alone did better then (−22% worst drawdown against this strategy's −28%).
Section 6 lists the hindsight in these numbers.

## 2. The signal sources

| Source | What it gives | How often | Used from |
|---|---|---|---|
| **The company models** | A point-in-time model of each of the 68 companies, written by an AI analyst from its SEC filings (10-K, 10-Q, earnings releases, guidance) with every fact dated by its publication. Each model scores its fundamental signals from 1 (Bear) to 4 (Extreme Bull) and weights them into a composite. | Weekly editions; the strategy reads each month's first. | The next trading day after the month's set is complete. |
| **Fed H.4.1** | Total assets, the Treasury General Account (TGA) and reverse repos with others, each Wednesday. Net liquidity = total assets − TGA − reverse repos. | Weekly, released Thursday afternoon. | The Monday after: the level is used only after the Friday that follows its Wednesday. |
| **SPY** | The total-return index (dividends reinvested) and its 200-day average. | Every close. | That close. |
| **Fed funds (H.15)** | The effective federal funds rate, earned on cash. | Daily. | — |

The models are research written point in time: a model dated D uses only filings public before D. The strategy uses one
number from each, the fundamental composite. A stock is **bullish** when its composite is at least **2.375**, the
midpoint between the Base (2.0) and Bull (2.75) scenario centres, so it reads closer to Bull or Extreme Bull than to Base.

## 3. The rules

| Rule | Setting |
|---|---|
| Universe | 68 US large caps with point-in-time company models: AAPL, ACN, ADBE, AMD, AMGN, AVGO, AWK, AXP, BKR, BMY, CAT, CB, CHTR, CMCSA, CRM, CTVA, DOW, EIX, ETR, F, FANG, GOOG, HON, IBM, INTC, JPM, KMI, LLY, LMT, LOW, LYB, MAR, META, MMM, MNST, MRNA, MSFT, MU, NEE, NEM, NFLX, NKE, NVDA, OKE, PEP, PFE, PG, PM, PYPL, RCL, SBUX, SCHW, SHW, SO, SPGI, SYK, TMO, TRGP, UNH, UNP, UPS, V, VMC, WFC, WM, WMB, WMT, XOM; each from its listing or first year of earnings |
| Monthly bullish set | Every listed stock whose first model of the month has a composite of at least 2.375. Equal weight. If fewer than three qualify, the top third by composite (this never happened). |
| The book | The last three monthly sets held together, each set a third of the money, so a name in all three sets carries about three times the weight of a name in one. A median of 28 names (6 to 52 since 2008); a name's weight is usually under 5%, and at most 21% (in a month whose set had only four names). |
| Purchase day | The trading day after the month's last first model is public. The book rolls to the new set mix on that day. |
| Stop | 10% below each position's purchase price on its monthly purchase day. A stopped position sits in cash until the next purchase day. |
| Filter 1: liquidity | MA = the 100-day average of daily net liquidity; c20 = the change in MA over 20 trading days. UP once c20 > +0.25%, DOWN once c20 < −0.25%; inside the band the regime holds. |
| Filter 2: trend | UP while SPY's total-return index closes above its 200-day average. |
| The gate | Invested on a day only if both filters read UP at the previous close. Buy or sell the whole book at the close on the day the gate changes. |
| Cash | Earns the effective federal funds rate. |
| Costs | 0.10% of the money traded at each purchase day, each stop and each switch in or out. |

## 4. Sizing and risk

- **All in or all out.** There is no partial exposure and no leverage. A switch moves the whole book.
- **Diversified inside the book.** A median of 28 names, usually under 5% each, with no sector limit. In 2023–2026 the sets were heavy in
  energy and pipelines, utilities, semiconductors and industrials.
- **The stop caps single names, not the book.** In the 2020 crash the trend filter held the book to −12% (SPY
  −34%). The same stocks held throughout fell 21% with the stop and 34% without it.
- **What it does not protect against.**
    - A sudden fall while both filters are on. The April 2025 tariff shock began a week after a two-day re-entry
      ended; a later re-entry would have taken it in full.
    - Whipsaws. The trend filter can flip several times in a choppy month: 2022 and March 2025 had one- and two-day
      trades.
    - Choppy markets that switch the filters on near highs and off near lows. 2010–2011 produced the full history's
      worst drawdown: −28% from April 2010 to December 2011, recovered in September 2013.
- **Correlation.** When invested it is a long-only US equity book (beta 0.8–0.9 to SPY). The return comes from being
  out at the right times and from the bullish set beating SPY while in (it did in 6 of 7 liquidity-UP periods since
  2017).

## 5. The backtest

The Backtest tab has the charts, every period and calendar year, and the crash table. The main points:

| SPY's worst falls | SPY | LiquidityBulls | Bull stocks always held | How it was avoided |
|---|---|---|---|---|
| May 2008 – Mar 2009 | −51.5% | −1.6% | −38.6% | Trend filter (liquidity was rising) |
| Feb – Mar 2020 | −33.7% | −12.1% | −21.2% | Trend filter, about a week into the fall |
| Jan – Oct 2022 | −24.5% | −5.9% | −20.4% | Liquidity regime DOWN |
| Sep – Dec 2018 | −19.3% | +0.6% | −20.4% | Liquidity regime DOWN |
| Feb – Apr 2025 | −18.8% | −1.0% | −13.5% | Liquidity regime DOWN, then the trend filter |
| Apr – Oct 2011 | −18.6% | −6.8% | −12.3% | Trend filter |

**Other sets of stocks.** On each half of the 68 and on the 44 names added last, the worst drawdown since 2017 was
−11% to −14%, against −22% to −26% for the same stocks always held.

**Calendar years.** 13 of 18 full years were positive. The worst were 2011 (−10.7%) and 2010 (−8.9%). Since 2017 the
worst was 2022 (−4.8%), when SPY fell 18%.

## 6. How this version was chosen, and the hindsight in it

The strategy is the end of four studies, each with its rules written down before its first run:

1. NET_LIQUIDITY_SWITCH: net liquidity above or below its 100-day average. Failed.
2. NET_LIQUIDITY_SLOPE: the direction of the 100-day average. Better, still failed.
3. NET_LIQUIDITY_SMOOTH: the ±0.25% band that turns the direction into multi-month regimes.
4. NET_LIQUIDITY_GATE: four versions on the bull stocks.
    - **The liquidity filter alone failed its pre-declared test.** It kept the worst drawdown, the 2020 crash, which
      came while liquidity was rising.
    - **The version with both filters** was listed in advance as a variant and gave the shallowest drawdown since 2017
      on all four sets of stocks. **It was picked after the run.**

**What carries hindsight:**

- The liquidity regime (the 100-day average, the 20-day change, the 0.25% band) was chosen on the 2008–2026
  liquidity path, after seeing how its regimes lined up with markets since 2017.
- The version was picked on 2017–2026 results. Over 2008–2016 the trend filter alone did better.
- The 68 stocks were chosen in 2026. Today's large caps include the winners; losers that left the index are absent.
- The company models are point in time, but the method that builds them was refined with later data in view.

**What does not:**

- The bullish label is the models' own and was never fitted to returns.
- The trend filter is a standard 200-day average, not tuned.
- Every signal uses only data public at the time.
- Costs, the stop and the cash rate are applied every day.

**Review triggers.**

- **Re-examine** the strategy if a live drawdown passes −15% (beyond the worst since 2017).
- **Re-examine** if 12 months of live signals trail SPY by more than 10 points while invested over half the time.
- **Stop paper-tracking** if a live drawdown passes −28% (the worst in the full history).

**Review item from the 182-stock re-run (2026-12-27, `LIQUIDITY_BULLS_WIDE.md`).** The rules were re-run unchanged on
the 114 US stocks built after this version was frozen. The results:

- **The filters carried over.** On those stocks, the worst drawdown since 2017 was −15.6% under the filters, against
  −30.1% with the bull stocks always held.
- **The bullish label did not carry over.** On those stocks, over 2008–2026, the bulls returned +11.5% a year against
  +13.0% for an equal-weight basket of all of them. An equal-weight basket under the same two filters matched this
  strategy's return / max drawdown.

The strategy's edge is therefore its two filters, not its stock picking. The universe stays at 68, as that study
decided in advance. A version that changes it, or replaces the bull label with a broad basket, would need its own
pre-declared test.

## 7. Running it

| When | What |
|---|---|
| Every close | Read SPY's total-return index against its 200-day average. If the gate changes, trade the whole book at the close. |
| Thursday, 4:30 pm ET | The Fed publishes H.4.1 for Wednesday. Compute net liquidity; the rules use it from the following Monday. |
| Each month | The new bullish set follows the month's first company models. On the purchase day the book rolls to the three newest sets and the stops reset. |
| Each update of this page | What is on now shows the filters, the hurdle for liquidity to turn UP, the bullish names and the book the rules would buy. |

**Performance is reported in two parts:**

- **Since 7 December 2026:** paper-tracked, with each signal as published.
- **Before that:** the backtest, the same rules on point-in-time signals.

## 8. Glossary

- **Net liquidity:** Fed total assets − Treasury General Account − overnight reverse repos with others (H.4.1).
- **Composite:** a company model's weighted fundamental score, 1 (Bear) to 4 (Extreme Bull).
- **Return / max drawdown (Calmar):** the yearly return divided by the worst peak-to-trough fall.
- **Ulcer index:** the root mean square of the daily drawdown; it grows with both the depth and the length of
  drawdowns.
