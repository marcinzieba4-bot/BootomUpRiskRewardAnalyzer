# NET LIQUIDITY SMOOTH: a smoother liquidity regime (HINDSIGHT)

NET_LIQUIDITY_SLOPE.md's regime is the direction of net liquidity's 100-day average over 20 trading days. Since 2017
it flipped 23 times, several times for under a month. The owner asked for a smoother regime that holds the multi-month
swings.

**Read this first.**
- **Fixed before the first run:** seven causal candidates, an ex-post target of the swings, and a choice made on
  shape alone (no stock return), committed in 36ec73c5b4.
- **Changed after the shape table, before any return was looked at** (1c1813b480): the pre-declared shape score chose
  the unsmoothed rule, so a second shape rule chooses. Both are printed.
- **Then:** the strategy test, unchanged.
- **Post-hoc:** the SPY table in section 3 (descriptive), added after the run and labelled.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The
  one rule").

    python3 staging/retrospective/net_liquidity_smooth.py          # every table
    python3 staging/retrospective/net_liquidity_smooth.py shape    # the shape tables only

## 1. The candidates and the choice

MA = the 100-day average; c20 = its change over 20 trading days. Every candidate uses only data usable that day.

| Candidate | Rule | Agreement with the swings 2008- / 2017- | Stretches 2008- / 2017- | Shortest since 2017 | Median stretch | Mean lag | Turns missed |
|---|---|---|---|---|---|---|---|
| RAW | UP if c20 > 0 | 89.4% / 92.9% | 56 / 23 | 7 days | 44 days | 11.1 days | 0 |
| SLOW40 | the change over 40 days | 88.7% / 89.8% | 40 / 15 | 39 | 72 | 18.4 | 0 |
| SLOW60 | the change over 60 days | 86.2% / 84.1% | 30 / 15 | 31 | 120 | 28.2 | 0 |
| **BAND25 (chosen)** | **switch only when c20 passes ±0.25%** | 88.9% / 90.6% | **32 / 15** | **43** | **107** | **17.7** | 0 |
| BAND50 | the same at ±0.50% | 89.1% / 88.0% | 25 / 14 | 41 | 145 | 22.7 | 0 |
| CONF10 | switch after 10 days the other way | 86.9% / 88.5% | 46 / 21 | 11 | 47 | 18.9 | 0 |
| CONF20 | after 20 days | 84.8% / 84.5% | 32 / 15 | 44 | 110 | 30.1 | 0 |
| BAND25+CONF10 | both | 85.6% / 85.9% | 32 / 15 | 43 | 107 | 26.7 | 0 |

**The swings (the target)** are a 1% zigzag on the 100-day average, which uses hindsight and so is used only for
scoring. It has 13 turns since 2017: up 2017-02, down 2017-12, up 2019-09, down 2020-09, up 2020-11, down 2022-01, up
2023-02, down 2023-08, up 2023-11, down 2024-04, up 2025-02, down 2025-08, up 2026-02. Most of the recent swings last
4-8 months, the "six-month periods" the owner saw.

**The choice:**
- **The pre-declared score (agreement) chose RAW.** Its few-day flips cost little agreement, while every smoothing
  adds lag.
- **The second rule** takes the lowest lag among the candidates that miss no swing and have no stretch under 30
  trading days since 2017. It chose **BAND25**:
  - half the stretches (32 against 56 since 2008; 15 against 23 since 2017);
  - nothing shorter than 43 trading days since 2017, and a median stretch of 107 trading days (about five months);
  - it switches about 7 trading days later than RAW on average (17.7 against 11.1).

**BAND25's stretches since 2017** (newest first; SPY is its total return over the stretch):

| Regime | From | To | Trading days | 100-day average ($T) | SPY | Raw flips absorbed |
|---|---|---|---|---|---|---|
| **DOWN** | 2026-11-09 | now | 19 | 5.830 → 5.823 | −3.3% | 0 |
| UP | 2026-03-31 | 2026-11-06 | 154 | 5.711 → 5.831 | +13.6% | 1 (Aug-Sep 2026) |
| DOWN | 2025-08-28 | 2026-03-30 | 147 | 6.071 → 5.708 | −1.8% | 0 |
| UP | 2025-03-13 | 2025-08-27 | 116 | 5.961 → 6.072 | +18.0% | 1 (May 2025) |
| DOWN | 2024-05-13 | 2025-03-12 | 208 | 6.210 → 5.959 | +8.3% | 0 |
| UP | 2023-12-05 | 2024-05-10 | 109 | 5.990 → 6.213 | +14.9% | 0 |
| DOWN | 2023-08-24 | 2023-12-04 | 71 | 6.068 → 5.989 | +4.9% | 0 |
| UP | 2023-03-24 | 2023-08-23 | 105 | 5.945 → 6.071 | +12.4% | 0 |
| DOWN | 2022-01-27 | 2023-03-23 | 290 | 6.944 → 5.940 | −7.0% | 0 |
| UP | 2020-12-01 | 2022-01-26 | 291 | 5.392 → 6.947 | +20.5% | 0 |
| DOWN | 2020-09-30 | 2020-11-30 | 43 | 5.450 → 5.388 | +8.1% | 0 |
| UP | 2019-12-02 | 2020-09-29 | 209 | 3.612 → 5.452 | +8.7% | 0 |
| DOWN | 2018-01-22 | 2019-11-29 | 469 | 4.192 → 3.611 | +14.9% | 2 (Mar 2018, Oct-Nov 2019) |
| UP | 2017-03-07 | 2018-01-19 | 221 | 3.927 → 4.192 | +20.6% | 0 |

## 2. The strategy test on BAND25: smoothing does not help

The same test as NET_LIQUIDITY_SWITCH.md. The measure chosen on 2008-2016 is XUP again; the bull pick is held when UP,
the calmest third when DOWN.

| Book, all 68, 10% stop | Full | 2008-16 | 2017-26 |
|---|---|---|---|
| **Switch on BAND25** | +17.2% / 0.99 / −40% | +15.9% / 0.86 / −40% | +18.4% / 1.14 / −26% |
| Switch on RAW (NET_LIQUIDITY_SLOPE.md) | +18.2% / 1.03 / −38% | +16.7% / 0.90 / −38% | +19.6% / 1.19 / −26% |
| Static mix | +16.7% / 1.03 / −37% | +15.7% / 0.94 / −37% | +17.7% / 1.12 / −24% |
| Equal weight | +16.6% / 1.02 / −40% | +15.4% / 0.90 / −40% | +17.8% / 1.15 / −23% |
| FLIP (the reverse) | +13.5% / 0.89 / −34% | +13.0% / 0.89 / −34% | +14.0% / 0.89 / −22% |
| Half switch, half gold sleeve | +20.1% / 1.10 / −37% | +19.0% / 0.98 / −37% | +21.0% / 1.24 / −25% |

- **It fails the pass rule** on all four sets of stocks.
- **Smoothing costs a little:** every smoothed regime's switch book scored a Sharpe of 0.99-1.04 against RAW's 1.03,
  with none clearly better. The lag gives back what the fewer switches save.
- **The regime matters only after 2016:** 1.14 against the reverse's 0.89. Before 2017 the reverse did better, 0.89
  against 0.86.
- **The bull half after 2016 is unchanged:** in UP months FEV beat equal weight by 0.87 points a month (t 3.1). The
  calm third again lagged equal weight in every regime and period.
- **Now:** the October and November formations were UP (bulls), December's is DOWN (calm). The target holds 43 names:
  - 4.3% each: NEE, PFE, SBUX;
  - 2.9% each: the 20 bulls;
  - 1.4% each: the calm third.

## 3. ADDED AFTER THE RUN (descriptive): SPY by regime

SPY's return a year on the days after each reading (trading days; volatility):

| Rule | Period | UP | DOWN |
|---|---|---|---|
| RAW | 2008-2016 | +4.9% (1,645; 23.3%) | +13.0% (622; 14.9%) |
| RAW | 2017-2026 | +23.4% (1,206; 19.5%) | +6.6% (1,289; 17.0%) |
| BAND25 | 2008-2016 | +5.7% (1,682; 23.2%) | +11.1% (585; 14.6%) |
| BAND25 | 2017-2026 | +24.0% (1,205; 19.5%) | +6.1% (1,290; 17.1%) |

- **Since 2017** the market rose four times as fast in smoothed-UP stretches as in DOWN ones, and SPY rose in every UP
  stretch.
- **Before 2017** it was the reverse: QE kept the measure rising through the 2008-2011 crises.
- One era, a description, not a test.

## Conclusion (hindsight; a hypothesis, never an input)

1. **For reading the regime, use BAND25:** switch only when the 100-day average's 20-day change passes ±0.25%.
   - It keeps every multi-month swing and drops the whipsaws: 15 stretches since 2017 against 23, none shorter than 43
     trading days.
   - It describes the roughly six-month liquidity cycles of 2023-2026 cleanly.
2. **For trading, smoothing buys calm, not return.** The smoothed switch earned about a point a year less than the raw
   one, as it turns about a week later.
3. **The regime describes the market's tone since 2017 well:** SPY +24% a year in UP stretches against +6% in DOWN.
   That is one era of evidence.
4. **Today:** the smoothed regime turned DOWN on 2026-11-09. It turns UP only when the average's 20-day change passes
   +0.25%. For the January purchase that needs net liquidity to average about $5.95 trillion over the next 20 trading
   days, about $160 billion above the latest week.

## Limits

- **Hindsight about the signal:** the candidates, the band of 0.25% and the 1% target were chosen with the 2008-2026
  liquidity path in view.
- **The 68 stocks were chosen in 2026.**
- **The H.4.1 data run to 2026-12-02,** prices to 2026-12-04.
