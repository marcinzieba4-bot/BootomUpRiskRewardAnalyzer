# LiquidityBulls

Of 182 US stocks, the ten our AI-written company models rate bullish with the fastest quarterly earnings growth,
held only while Fed net liquidity is rising and the market trend is up. Otherwise the book is in cash.

*Strategy document v2.0 · 27 December 2026 · backtest through 24 December 2026 · version 2.0 paper-tracked from
28 December 2026 in an append-only live journal, refreshed every weekday after the US close.* The research behind it is in
`staging/retrospective/` of the BootomUpRiskRewardAnalyzer repository (NET_LIQUIDITY_SMOOTH.md, NET_LIQUIDITY_GATE.md,
LIQUIDITY_BULLS_WIDE.md, BULL_SELECTION_182.md). Model output, not investment advice.

## 1. Summary

**What it trades.** A long-only book of US stocks, or cash.

- Each month it picks ten stocks. The book holds the last three monthly picks together, equally weighted: 10 to 30 names,
  16 today.
- Each position has a 10% stop.
- The whole book is either in the market or in cash at the federal funds rate. There is no leverage, no shorting and no
  partial exposure.

**Where the ideas come from.** Two independent sources: one picks the stocks, the other decides when to hold them.

- **Company research.** Each of the 182 companies has a point-in-time model written by an AI analyst from its SEC filings.
  A stock qualifies when its model rates it Bull or Extreme Bull. Of those, the strategy takes the ten with the highest
  earnings-per-share growth in their latest reported quarter, at most three from one sector.
- **Market conditions.** The Fed's weekly balance sheet gives net liquidity: the Fed's assets less the Treasury's cash
  account and reverse repos. The strategy holds stocks only while net liquidity is in a rising regime and SPY is above its
  200-day average.

**What makes it a strategy.**

- **Fixed rules.** The picks, the book, the stop, both filters, the costs and the cash rate are all written down
  (section 3). No step is left to judgement.
- **Point-in-time signals.** Every input is used only after it was published. A company model dated D uses only filings
  public before D. A Fed release is used from the Monday after it.
- **Pre-declared tests.** Each change since version 1.0 was tested against checks fixed before its first run (section 6).
- **A live record that cannot be edited.** From 28 December 2026 each trading day goes into a journal once, after the
  close. A later recomputation that differs is logged as a revision and never overwrites the record. Each month's picks are
  frozen when formed (section 4).

**Backtest, after costs** (daily; cash at the federal funds rate; return a year compounded):

| | Return / yr | Volatility | Sharpe | Max drawdown | Return / max DD | Invested |
|---|---|---|---|---|---|---|
| **LiquidityBulls, 2019–2026** (liquidity data trusted) | **+15.5%** | 10.6% | **1.42** | **−11.1%** | **1.40** | 44% |
| LiquidityBulls, 2008–2018 | +11.6% | 14.2% | 0.84 | −27.5% | 0.42 | 50% |
| LiquidityBulls, 2008–2026 (full history) | +13.2% | 12.8% | 1.03 | −27.5% | 0.48 | 48% |
| All bulls of the 182, same filters, 2019–2026 | +11.8% | 8.1% | 1.42 | −12.2% | 0.97 | 44% |
| The ten picks always held, 2019–2026 | +26.3% | 18.5% | 1.36 | −20.0% | 1.32 | 100% |
| SPY, 2019–2026 | +16.3% | 19.3% | 0.88 | −33.7% | 0.48 | 100% |
| SPY, 2008–2026 | +11.2% | 19.8% | 0.63 | −51.5% | 0.22 | 100% |

**Monthly figures** (calendar months; months in cash count, and earn the federal funds rate):

| | Months positive | Worst month | Best month | 95% monthly VaR | Expected shortfall (worst 5%) | Longest drawdown |
|---|---|---|---|---|---|---|
| **LiquidityBulls, 2019–2026** | **83%** | **−6.7%** (Feb 2020) | +16.9% (May 2026) | **−3.5%** | **−5.6%** | 440 days |
| SPY, 2019–2026 | 66% | −12.5% (Mar 2020) | +12.7% (Apr 2020) | −7.9% | −9.7% | 708 days |
| LiquidityBulls, 2008–2026 | 79% | −10.3% (May 2010) | +20.1% (May 2013) | −4.6% | −7.0% | 1,125 days |
| SPY, 2008–2026 | 66% | −16.5% (Oct 2008) | +12.7% (Apr 2020) | −7.9% | −9.9% | 1,071 days |

The months-positive figure is flattered by cash months, which earn the cash rate. Of the 48 months since 2019 with at least
one invested day, 69% were positive.

**The trade-off.** Since 2019 it earned a little less than SPY (+15.5% against +16.3% a year), with a third of SPY's worst
drawdown (−11.1% against −33.7%) and about half its volatility. Holding the ten picks all the time earned +26.3% with a
−20.0% drawdown. This is a drawdown-first strategy: it gives up return to stay out of the large falls.

**The caveats.**

- Before 2019 its worst drawdown was −27.5% (2010–2011), when the trend filter switched in and out of a choppy market.
- Over the full history the trend filter alone did better than both filters together: +17.1% a year with a −23.4% worst
  drawdown. The liquidity filter earns its place only on the 2019–2026 drawdown.
- Part of the pre-2019 gain came from one stock: FNMA in 2013. Without it the full-history return is +11.9% a year.
- The stock rule was the one survivor of nine tried on this history. The full list of judgement calls is in section 6.

## 2. The signal sources

| Source | What it gives | How often | Used from |
|---|---|---|---|
| **The company models** | A point-in-time model of each of the 182 companies, written by an AI analyst from its SEC filings (10-K, 10-Q, earnings releases, guidance), with every fact dated by its publication. Each model scores its fundamental signals from 1 (Bear) to 4 (Extreme Bull) and weights them into a composite. Its fact sheet holds the reported quarterly EPS, each with its publication date. | Built in weekly editions, in batches by research sessions. | Each month, the latest model dated by the 7th. |
| **Fed H.4.1** | Total assets, the Treasury General Account (TGA) and reverse repos with others, each Wednesday. Net liquidity = total assets − TGA − reverse repos. | Weekly, released Thursday at 4:30 pm ET. | The Monday after: a Wednesday's level is used only after the Friday that follows it. |
| **SPY** | The total-return index (dividends reinvested) and its 200-day average. | Every close. | That close. |
| **Fed funds (H.15)** | The effective federal funds rate, earned on cash. | Daily. | The next day. |

The strategy reads two numbers from each company model:

- **The composite.** A stock is **bullish** when it is at least **2.375**. That is the midpoint between the Base (2.0) and
  Bull (2.75) scenario centres, so the stock reads closer to Bull or Extreme Bull than to Base.
- **Latest-quarter EPS growth.** The latest reported quarter's EPS against the same quarter a year earlier, from prints
  published by the model's date, capped at ±300%.

Prices come from Yahoo Finance's daily charts (adjusted for splits and dividends). The Fed series come from the Fed's Data
Download Program (packages H41 and H15).

## 3. Rules

### 3.1 The monthly picks

| Rule | Setting |
|---|---|
| Universe | The 182 US-dollar series with point-in-time company models, each from its listing or first year of earnings. Ten sector buckets: tech, media and telecom, energy, materials, industrials, consumer discretionary, staples, health, financials, utilities. |
| Input | Each company's latest model dated by the 7th of the month (in the backtest, the month's first edition dated by the 7th). Live, a company whose newest model by the 7th is more than 45 days old is left out that month. |
| Bulls | Composite ≥ 2.375. |
| Ranking | By latest-quarter EPS growth, highest first. A bull without a reading ranks last. Ties go to the higher composite, then the ticker. |
| Sector cap | Walk down the ranking and take each name unless its sector already has three. Stop at ten. |
| Fallback | With fewer than three bulls in all, take the top third by composite. This never happened. |

### 3.2 The book

| Rule | Setting |
|---|---|
| Holdings | The last three monthly picks held together, each pick a third of the money, equal weight inside it: 10 to 30 names. A name in all three picks weighs 10%; a name in one weighs 3.3%. |
| Purchase day | The close of the first trading day after the month's picks are formed. The book rolls to the new mix that day, and every position's stop resets to that close. |
| Stop | A position whose total return since its purchase close reaches −10% at a close is sold at the next close. It sits in cash until the next purchase day. |

### 3.3 The two filters

| Rule | Setting |
|---|---|
| Filter 1: liquidity | MA = the 100-day average of daily net liquidity (each H.4.1 level carried forward from the day it is used). c20 = the change in MA over 20 trading days. The regime turns UP once c20 > +0.25% and DOWN once c20 < −0.25%; inside the band it holds. |
| Filter 2: trend | UP while SPY's total-return index closes above its 200-day average. |
| The gate | Invested on a day only if both filters read UP at the previous close. Buy or sell the whole book at the close on the day the gate changes. |

### 3.4 Portfolio

| Rule | Setting |
|---|---|
| Exposure | 100% in the book or 100% in cash. No leverage, no shorting. |
| Cash | Earns the effective federal funds rate (actual/360). |
| Costs | 0.10% of the money traded: on each purchase day (the turnover between the old and new mix), on each stop and on each switch in or out. The live book charges a stop on its day; the backtest books it on the purchase day (the same total, earlier). |
| Out of the market | The book is still tracked on paper, so stops and rebalances follow the rules and the book is in the right state when the gate opens. |

## 4. Operating procedure

### Daily refresh and live journal

A scheduled task runs `liquidity_bulls_refresh.py` every weekday at 23:23 Warsaw time (about 5:23 pm New York), after the
US close. In order, it:

1. **Restores the journal** from the site's copy if that copy is ahead. That happens when an earlier run published but
   could not save to the repository. If the two copies disagree, it stops.
2. **Appends new Fed data.** New H.4.1 weeks and H.15 days are taken from the Fed's packages. They are downloaded into a
   fresh folder and read as text only. A revised value replaces the old one and is counted.
3. **Runs the engine.** It loads prices, recomputes both filters and the whole backtest, forms the month's picks if due,
   and builds the live book.
4. **Writes the journal** (`staging/retrospective/live/liquiditybulls/`):
    - **nav.csv:** one line per trading day from 28 December 2026: invested or not, both filters, the book's return, the
      strategy's return, NAV (100 at the start) and the day's stops. A day is written once, only after 4:30 pm New York
      time that day, and never changed.
    - **revisions.csv:** a recorded day whose recomputation later differs by more than 0.5 bp, for example after a
      dividend adjustment. The record keeps its value; this file shows the difference.
    - **picks.csv:** each month's ten picks, frozen when formed, with the formation date, the purchase basis and each
      name's sector, EPS growth, composite and model date.
    - **runs.csv:** one line per run: the date, the filters, the journal counts, model freshness and the status.
5. **Publishes the site.** The four pages, the data files and the journal are uploaded. Every replaced file is backed up
   first. The run then checks that the live feed shows the new market date.
6. **Reports one status line:** `LIQUIDITYBULLS OK — …` or `FAILED: <step>: <reason>`.

Performance on the site is in two parts:

- **Since 28 December 2026:** the journal, version 2.0 as published.
- **Before that:** the backtest, version 2.0's rules on point-in-time signals.

Version 1.0 was paper-tracked from 7 to 24 December 2026 and was in cash throughout, since liquidity was DOWN.

### Monthly formation

- **When.** The first refresh on or after the 8th forms the month's picks. It uses each company's latest model dated by
  the 7th, and the picks are frozen in picks.csv from then on.
- **Purchase.** The book buys at the close of the next trading day.
- **Freshness record.** The formation records how many companies were usable, how many of their models are from that
  month, and the newest and oldest model dates.
- **Built only once.** A model dated by the 7th but built later cannot change a formed month.

### When company models are late

The models are research, built in batches by separate research sessions. The refresh cannot build them (retro/README.md,
"Adding dates").

- **If no new edition is built,** a month's picks come from older models. A company whose newest model by the 7th is more
  than 45 days old is left out.
- **The Now page shows model freshness:** the newest model date and how many of the 182 are within 14 days.
- **Act on it.** If fewer than half are within 14 days on the 7th, build a new edition before the 8th. Research sessions
  follow retro/README.md for this.

### Going live: how the first sets were formed

The engine's backtest forms monthly picks through October 2026. The November and December 2026 picks were formed once, on
27 December 2026, with the live rule. Each counts as bought on the trading day after its newest model: 9 November and 7
December. That reproduces what an on-time formation would have held.

At the start of the record the book is the December rebalance (the October, November and December picks, 16 names). Five
of them had already been stopped out before 28 December: LYB, OXY, APA, BMY and TGT.

### Review triggers

- **Re-examine** the strategy if a live drawdown passes −15% (beyond the worst since 2019).
- **Re-examine** if 12 months of live signals trail all bulls under the same filters by more than 5 points.
- **Re-examine** if 12 months of live signals trail SPY by more than 10 points while invested over half the time.
- **Stop paper-tracking** if a live drawdown passes −28% (the worst in the full history).

## 5. Trade statistics

A trade is one spell in the market, from the gate opening to it closing. Inside a trade the book rebalances monthly and
stops single names.

| | Since 2019 | 2008–2026 |
|---|---|---|
| Trades | 11 | 38 |
| Winners | 73% | 50% |
| Average trade | +10.2% | +7.1% |
| Average winner / loser | +14.8% / −2.0% | +16.7% / −2.5% |
| Profit factor (gains ÷ losses) | 19.6 | 6.6 |
| Best / worst trade | +36.1% / −3.4% | +98.3% / −6.2% |
| Median length | 75 trading days | 12 trading days |
| Beat SPY over the trade | 8 of 11 | 18 of 38 |
| Ended by the trend filter / liquidity | 6 / 5 | 25 / 13 |

Most losing trades are short whipsaws of the trend filter, each costing 2–3%. The gains come from a few long spells:
December 2012 – October 2014 (+98.3%, the FNMA spell), July 2009 – May 2010 (+36.2%), April–November 2026 (+36.1%
against +11.9% for SPY) and March 2017 – January 2018 (+35.1%).

**SPY's worst falls:**

| | SPY | LiquidityBulls | The ten picks always held | How it was avoided |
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
| **LiquidityBulls** | **+8.3%** | **+10.6%** | **+12.9%** | **+2.2%** | **+17.0%** | **+16.4%** | **+21.5%** | **+38.1%** |
| All bulls, same filters | +6.3% | +1.5% | +25.6% | −2.0% | +19.0% | +16.2% | +14.0% | +15.9% |
| SPY | +31.2% | +18.4% | +28.7% | −18.2% | +26.2% | +24.9% | +17.7% | +9.8% |

Every year since 2019 was positive. Over the full history 15 of 18 full years were positive. The worst were 2011 (−11.8%),
2015 (−6.5%) and 2010 (−6.2%).

## 6. Why these rules

**Each filter alone, and both** (2019–2026, the same picks):

| | Return / yr | Max drawdown | Return / max DD | Invested |
|---|---|---|---|---|
| **Both filters (the strategy)** | +15.5% | **−11.1%** | **1.40** | 44% |
| Trend filter only | +19.7% | −17.0% | 1.15 | 81% |
| Liquidity filter only | +17.5% | −20.0% | 0.88 | 49% |
| No filter | +26.3% | −20.0% | 1.32 | 100% |

The two filters catch different falls:

- **Liquidity** sat out the slow, Fed-driven bear markets of 2018 and 2022.
- **Trend** sat out the fast crashes that came while liquidity was still rising: 2008, 2020 and spring 2025.

Together they gave the shallowest drawdown since 2019. That is the owner's priority, and the reason for both. Over the full
history, though, the trend filter alone did better: +17.1% a year with a −23.4% drawdown, against +13.2% and −27.5%.

**Why ten bulls ranked by earnings growth.** Holding every bull of the 182 (version 1.0's rule) earned +11.8% a year since
2019 under the same filters. The EPS-growth ten earned +15.5% with a slightly shallower drawdown, and beat all bulls before
2019 too (+11.6% against +8.3%, under the filters).

**How the rules were chosen.**

1. **NET_LIQUIDITY_SWITCH:** net liquidity above or below its 100-day average. Failed.
2. **NET_LIQUIDITY_SLOPE:** the direction of the 100-day average. Better, still failed.
3. **NET_LIQUIDITY_SMOOTH:** the ±0.25% band that turns the direction into multi-month regimes.
4. **NET_LIQUIDITY_GATE:** four versions on the bull stocks of 68.
    - The liquidity filter alone failed its pre-declared test. It kept the 2020 crash, which came while liquidity was
      rising.
    - The version with both filters was listed in advance as a variant. It gave the shallowest drawdown since 2017 on
      all four sets of stocks. **It was picked after the run.** This became version 1.0 (9 December 2026).
5. **LIQUIDITY_BULLS_WIDE:** version 1.0's rules on all 182 series. The filters carried over; the bull label did not. On
   the 114 later names the bulls trailed an equal-weight basket.
6. **BULL_SELECTION_182:** nine ways to keep ten of each month's bulls, against four checks fixed before the first run:
   beat all bulls before 2019 and since, under both filters, and on both halves of the stocks. Only latest-quarter EPS
   growth passed all four.
    - Momentum earned the most since 2019 (+19.0% a year) but trailed all bulls before it.
    - The composite score, and the score + momentum mix, also failed before 2019.
7. **The sector cap** (BULL_SELECTION_182.md, section 7). The owner added it when version 2.0 was adopted, and it was
   tested before it was deployed. It passed all four checks. Against the uncapped rule it cost 0.6 points a year since
   2019 and cut the largest sector's share of a month's picks from 35% to 29%.

**What carries hindsight:**

- The liquidity regime (the 100-day average, the 20-day change, the 0.25% band) was chosen on the 2008–2026 liquidity
  path, after seeing how its regimes lined up with markets since 2017.
- The two filters were picked on 2017–2026 results.
- The EPS-growth rule was the one survivor of nine tried on 2008–2026, so its edge may be partly chance.
- Its margin is thin on one test. If each month waits for every company's model instead of the first Friday, the
  uncapped rule misses one stock half by 0.2 points a year.
- The 182 stocks were chosen in 2026. They include the historical top-50 names the history needs, but today's large caps
  still include the winners.
- The company models are point in time, but the method that builds them was refined with later data in view.
- The 45-day age limit and the go-live formation of November and December are operating choices made at go-live. They
  were not tested against returns.

**What does not:**

- The bullish label is the models' own and was never fitted to returns.
- The EPS growth figures are reported prints, each used only after its publication date.
- The trend filter is a standard 200-day average, not tuned.
- Every signal uses only data public at the time.
- Costs, the stop and the cash rate are applied every day.

## 7. Risks and limitations

- **Concentrated inside the book.** 10 to 30 names, at most 10% each, at most three of each month's ten from one sector.
    - Over the backtest the largest sector averaged 29% of a month's picks.
    - In 2025–2026 the picks leaned to tech (semiconductors above all), then health, financials, energy and utilities.
    - The December 2026 book holds four energy and four tech names out of 16.
- **One stock can move the book.**
    - In 2013 FNMA, in conservatorship and quoted over the counter, rose about 476% in four months. It sat in six
      straight monthly picks, so it carried that year's +81.6% and caused the −23.4% drawdown that followed.
    - Since 2019 the biggest movers among the picks rose 100–250% in a year (NVDA in 2023 +246%, MU in 2025 +227%).
- **The stop caps single names, not the book.** In the 2020 crash the trend filter held the book to −9.8%, against −33.7%
  for SPY and −18.3% for the same picks always held.
- **What it does not protect against.**
    - A sudden fall while both filters are on.
    - Whipsaws. The trend filter can flip several times in a choppy month; a losing spell costs 2–3% on average.
    - Choppy markets that switch the filters on near highs and off near lows. 2010–2011 produced the full history's worst
      drawdown: −27.5% from April 2010 to December 2011, recovered in March 2013.
- **Long spells in cash.** Since 2019 the book was invested 44% of the time. In 2019 and 2022 it was invested less than
  10% of the year and trailed SPY badly in 2019 (+8.3% against +31.2%).
- **Data dependencies.**
    - The company models must be extended by research sessions. Without them the monthly picks age (section 4).
    - The Fed's H.4.1 can come late in holiday weeks. The liquidity filter then runs on the previous week until it does.
    - Yahoo prices can be revised. The journal records revisions but keeps the first value.
- **Correlation.** When invested it is a long-only US equity book. The return comes from being out at the right times and
  from the picks beating SPY while in.
- **Paper only.** The record is a paper track at closing prices with a flat 0.10% cost. Real fills, taxes and borrowing
  constraints are not modelled.

## 8. Reproduce

From the repository root, with Python 3, `pip install markdown boto3`, and network access to Yahoo Finance and
federalreserve.gov:

```
# append new Fed weeks and days (optional)
python3 -I staging/retrospective/fed_data_update.py "$(mktemp -d)"
# prices, signals, backtest, picks and the live book (about 10 minutes)
python3 staging/retrospective/liquidity_bulls_state.py compute OUT
# state.json, the CSVs and the journal
python3 staging/retrospective/liquidity_bulls_state.py assemble OUT
# the four pages, into OUT/site
python3 staging/retrospective/liquidity_bulls_site.py OUT
# all of it, as the scheduled task runs it, without publishing
python3 staging/retrospective/liquidity_bulls_refresh.py --no-deploy
```

- `LB_JOURNAL_DIR=/some/dir` points the journal at a scratch folder, so a test run cannot freeze picks into the real one.
- Environment: `RETRO_UNIVERSE=wide182` and `RETRO_FORM=first7` are set by the engine itself.
- Publishing (`--deploy`) needs the site's AWS keys in `AWS_Key` and `AWS_Pass`.

| File | What it is |
|---|---|
| `liquidity_bulls_state.py` | The engine stage (v2 picks, books, sets, the live book) and the state stage (statistics, trades, the journal). |
| `liquidity_bulls_site.py` | The four pages, the feed and the deploy (backup, upload, CloudFront invalidation). |
| `liquidity_bulls_refresh.py` | The daily refresh run by the scheduled task. |
| `fed_data_update.py` | Appends H.4.1 and H.15 from the Fed's Data Download Program. |
| `data/fed_*_h41.csv`, `data/fed_funds_effective_h15.csv` | The Fed series, each with its source in the header. |
| `live/liquiditybulls/` | The journal: nav.csv, picks.csv, revisions.csv, runs.csv. Also published under /discretionary-ai/liquiditybulls/data/journal/. |
| `BULL_SELECTION_182.md` | The stock-rule study, the sector-cap test and the FNMA check. |

### Glossary

- **Net liquidity:** Fed total assets − Treasury General Account − overnight reverse repos with others (H.4.1).
- **Composite:** a company model's weighted fundamental score, 1 (Bear) to 4 (Extreme Bull).
- **Latest-quarter EPS growth:** the most recent reported quarter's earnings per share against the same quarter a year
  earlier, capped at ±300%.
- **Return / max drawdown (Calmar):** the yearly return divided by the worst peak-to-trough fall.
- **95% monthly VaR:** the monthly return beaten in 95% of months. **Expected shortfall:** the average of the worst 5% of
  months.
- **Ulcer index:** the root mean square of the daily drawdown; it grows with both the depth and the length of drawdowns.
