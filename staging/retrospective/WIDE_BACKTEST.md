# The chosen strategies on 68 stocks (HINDSIGHT)

Every rule tested here was chosen after looking at the 24 tickers of the earlier staging studies (PE_PCTL_HEDGE.md,
STYLE_SWITCH.md, BASKET_SELECTION.md, TILT_SWITCH.md, COMBO_BOOK.md, COMBO_RISK.md). This file re-runs them **without
change** on every US-listed retrospective series built so far: 68 tickers. 44 of them were built after the rules
were chosen and never used to choose anything.

This is a label, not an input. Nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). `wide_backtest.py` reads only. No new date was built, so no point-in-time
validation was needed.

    python3 staging/retrospective/wide_backtest.py                    # all three universes, then every table below
    python3 staging/retrospective/wide_backtest.py --json out.json    # also the chart data

## The universes and the rules

| Universe | Tickers | What it tests |
|---|---|---|
| **ORIG24** | the 24 the rules were chosen on | reproduces the earlier documents |
| **WIDE68** | the 24 + the 44 built later | the rules on everything we have |
| **NEW44** | the 44 alone | **out of sample across stocks**, over the same years |

- **BMW is left out.** Its series is in euros on Xetra, and these books are in dollars with a SPY hedge.
- **The rules, checks and stats were fixed in `wide_backtest.py`'s docstring before the first run.** The baskets are
  still thirds of whichever universe is loaded: about 21 growth and 21 value names on WIDE68, 13 on NEW44 and 7 on
  ORIG24.
- **Engine changes.** The engine now loads any of the three universes, with these changes:
  - `cross_ticker_oos.py` gained `RETRO_UNIVERSE=wide` and `wide_new`.
  - The other modules take the universe from the environment and default to `all`, so every earlier result is
    unchanged.
  - One regex now also reads the "since the listing range" line, which PM's and PYPL's first-year reports use.
- **Reproduction.** ORIG24's main book is +27.3% / 1.18 / −39%, against COMBO_BOOK.md's +27.5% / 1.19 / −39%. The
  only difference is three more weeks of prices, to 2026-12-04, over which the book fell 3.1% (SPY fell 3.5%).

## 1. Every strategy on every universe, 2008-01-07 to 2026-12-04

Each cell gives annual return / Sharpe / worst drawdown, after 0.10% costs unless stated.

| Strategy | WIDE68 | NEW44 (out of sample) | ORIG24 (where chosen) |
|---|---|---|---|
| SPY | +11.1% / 0.63 / −51% | +11.1% / 0.63 / −51% | +11.1% / 0.63 / −51% |
| **EQUAL weight, monthly (no costs)** | **+17.3% / 0.90 / −45%** | **+17.3% / 0.89 / −46%** | +17.1% / 0.89 / −47% |
| TOP3 P/E + HEDGE | +13.1% / 0.77 / −34% | +9.5% / 0.57 / −34% | +18.1% / 1.00 / −34% |
| Y6 WHOLE SWITCH | +15.8% / 0.81 / −37% | +15.4% / 0.77 / −39% | +19.1% / 0.93 / −38% |
| YIELD SWITCH | +11.2% / 0.54 / −39% | +13.0% / 0.60 / −66% | +29.1% / 1.13 / −37% |
| COMBINED 50/50 | +18.4% / 0.85 / −41% | +17.4% / 0.83 / −46% | +24.8% / 1.12 / −42% |
| **COMBINED + YIELD TILT** (the main book) | +15.4% / 0.73 / −36% | +15.6% / 0.75 / −56% | **+27.3% / 1.18 / −39%** |
| + VOL25 50% | +15.2% / 0.77 / −35% | +15.4% / 0.79 / −59% | +27.1% / 1.28 / −30% |
| + MA200 50% | +13.7% / 0.73 / −36% | +14.0% / 0.75 / −58% | +25.5% / 1.26 / −27% |
| + MA100 50% | +13.1% / 0.71 / −37% | +13.3% / 0.72 / −57% | +24.8% / 1.24 / −29% |
| FIX10 + DD10 50% | +15.0% / 0.80 / −34% | +13.1% / 0.71 / −57% | +25.9% / 1.27 / −27% |

**The edge was in the 24 stocks, not in the rules.**
- On ORIG24 the main book makes 10 points a year more than equal weight. On the 44 stocks it never saw, it makes 1.7
  points *less*, with a worse Sharpe (0.75 against 0.89) and a deeper drawdown (−56% against −46%).
- **No strategy beats plain equal weight on Sharpe**, in either the wide universe or the out-of-sample one.
  COMBINED 50/50 earns about one point more on WIDE68 (+18.4%), with a lower Sharpe (0.85 against 0.90).

## 2. The halves

Each cell gives annual return / Sharpe for 2008-2016 ; 2017-2026.

| Strategy | WIDE68 | NEW44 | ORIG24 |
|---|---|---|---|
| SPY | +7.5% / 0.45 ; +14.4% / 0.83 | same | same |
| EQUAL (no costs) | +15.7% / 0.78 ; +18.8% / 1.04 | +15.8% / 0.77 ; +18.8% / 1.03 | +15.5% / 0.78 ; +18.6% / 1.02 |
| TOP3 P/E + HEDGE | +12.3% / 0.68 ; +13.8% / 0.87 | +7.6% / 0.45 ; +11.3% / 0.72 | +17.5% / 0.97 ; +18.7% / 1.02 |
| Y6 WHOLE SWITCH | +13.9% / 0.68 ; +17.6% / 0.97 | +12.7% / 0.61 ; +18.0% / 0.95 | +17.1% / 0.81 ; +20.9% / 1.06 |
| YIELD SWITCH | +8.9% / 0.45 ; +13.4% / 0.62 | +18.4% / 0.76 ; +8.2% / 0.44 | +25.0% / 0.97 ; +32.9% / 1.29 |
| COMBINED 50/50 | +15.8% / 0.72 ; +20.9% / 1.00 | +20.2% / 0.88 ; +15.0% / 0.78 | +21.9% / 0.96 ; +27.5% / 1.30 |
| COMBINED + YIELD TILT | +12.8% / 0.62 ; +17.8% / 0.85 | +19.8% / 0.87 ; +12.0% / 0.63 | +23.7% / 1.00 ; +30.7% / 1.38 |
| + VOL25 50% | +14.2% / 0.72 ; +16.0% / 0.82 | +21.3% / 0.99 ; +10.4% / 0.59 | +25.3% / 1.17 ; +28.7% / 1.38 |
| + MA200 50% | +12.0% / 0.65 ; +15.2% / 0.81 | +19.0% / 0.94 ; +9.6% / 0.57 | +23.0% / 1.13 ; +27.8% / 1.39 |
| + MA100 50% | +10.4% / 0.58 ; +15.5% / 0.83 | +17.3% / 0.87 ; +9.9% / 0.58 | +21.2% / 1.05 ; +28.1% / 1.42 |
| FIX10 + DD10 50% | +13.9% / 0.74 ; +16.1% / 0.85 | +17.3% / 0.86 ; +9.3% / 0.56 | +23.2% / 1.14 ; +28.4% / 1.40 |

- **On NEW44 the picking books do well in 2008-2016 and then fall behind in 2017-2026.** The main book drops from
  +19.8% to +12.0%, while equal weight rises from +15.8% to +18.8%.
- On NEW44, the combined books (50/50, the main book, its three hedged versions and FIX10 + DD10) have a better Sharpe
  than equal weight in the first half (0.86-0.99 against 0.77). In the second half every book that picks stocks is
  worse (0.44-0.78 against 1.03). The early edge did not last. The whole-basket Y6 switch is the closest, at 0.95.

## 3. Beta to SPY and years positive

| Strategy | WIDE68 | NEW44 | ORIG24 |
|---|---|---|---|
| EQUAL (no costs) | 0.97 ; 16 of 19 | 0.98 ; 17 of 19 | 0.95 ; 16 of 19 |
| TOP3 P/E + HEDGE | 0.61 ; 16 of 19 | 0.59 ; 15 of 19 | 0.63 ; 15 of 19 |
| Y6 WHOLE SWITCH | 0.93 ; 16 of 19 | 0.96 ; 15 of 19 | 0.91 ; 17 of 19 |
| YIELD SWITCH | 0.76 ; 14 of 19 | 0.74 ; 13 of 19 | 0.80 ; 18 of 19 |
| COMBINED 50/50 | 0.83 ; 15 of 19 | 0.78 ; 15 of 19 | 0.85 ; 16 of 19 |
| COMBINED + YIELD TILT | 0.80 ; 15 of 19 | 0.76 ; 15 of 19 | 0.82 ; 18 of 19 |
| + VOL25 50% | 0.55 ; 15 of 19 | 0.51 ; 16 of 19 | 0.57 ; 18 of 19 |
| + MA200 50% | 0.47 ; 16 of 19 | 0.43 ; 16 of 19 | 0.49 ; 18 of 19 |
| + MA100 50% | 0.46 ; 14 of 19 | 0.42 ; 15 of 19 | 0.48 ; 18 of 19 |
| FIX10 + DD10 50% | 0.42 ; 15 of 19 | 0.41 ; 15 of 19 | 0.48 ; 18 of 19 |

The hedges cut beta from about 0.8 to 0.4-0.55 on every universe, so their mechanics still work. What did not carry
over is the return they leave behind.

## 4. Check: picks a sleeve

This is the main book, after costs. The first cell for each universe is return / Sharpe / worst drawdown over the
full period; the next two are the annual returns for 2008-2016 ; 2017-2026.

| Picks a sleeve | WIDE68 | NEW44 | ORIG24 |
|---|---|---|---|
| 2 | +15.4% / 0.73 / −36% ; +12.8% ; +17.8% | +15.6% / 0.75 / −56% ; +19.8% ; +12.0% | **+27.3% / 1.18 / −39%** ; +23.7% ; +30.7% |
| 4 | +14.8% / 0.79 / −38% ; +15.1% ; +14.5% | +15.3% / 0.81 / −34% ; +16.7% ; +14.1% | +16.3% / 0.88 / −41% ; +14.8% ; +17.6% |
| 7 | +14.8% / 0.82 / −37% ; +15.5% ; +14.2% | +14.2% / 0.80 / −37% ; +13.5% ; +14.8% | +16.7% / 0.95 / −40% ; +14.8% ; +18.4% |

**ORIG24's +27% exists only at exactly 2 picks a sleeve.** With 4 picks it falls to +16.3%, close to every other
cell in the table (+14.2% to +16.7%). That is the signature of a result fitted to a few names. Wider sleeves raise the
Sharpe slightly on the new stocks, but they still trail equal weight.

## 5. Check: COMBO_RISK.md's rule re-judged

A control passes if it has a higher Sharpe in both 2008-2016 and 2017-2026 **and** a shallower worst drawdown.

| Control | WIDE68 | NEW44 | ORIG24 |
|---|---|---|---|
| FIX10 stop vs no stop | **passes** | **passes** | passes |
| TRAIL15 stop vs no stop | **passes** | **passes** | passes |
| VOL25 50% SPY hedge on TRAIL15 | fails | fails | passes |
| MA200 50% SPY hedge on TRAIL15 | fails | fails | passes |
| MA100 50% SPY hedge on TRAIL15 | fails | fails | passes |
| (no stop, no hedge: the base) | +13.8% / 0.64 / −51% | +15.2% / 0.68 / −59% | +26.4% / 1.08 / −58% |

**The per-stock stops are the one control that survives.** TRAIL15 lifts the Sharpe in both halves on all three
universes, and does not cost return: WIDE68 goes from +13.8% to +15.4%, and NEW44 from +15.2% to +15.6%.
- On WIDE68 it cuts the worst drawdown from −51% to −36%.
- On NEW44 it cuts the worst drawdown only from −59% to −56%. NEW44's worst loss comes from many names falling
  together, which a per-stock stop cannot prevent.

The SPY hedges were chosen on ORIG24 and pass only there.

## 6. Check: each sleeve, and inside the two yield regimes

1-month hold, no stop, no costs, annualised. Each cell gives all ; yields up ; yields down.

| Sleeve | WIDE68 | NEW44 | ORIG24 |
|---|---|---|---|
| GROWTH PICKS | +19.3% ; +18.5% ; +20.2% | +20.6% ; +19.1% ; +22.0% | +28.5% ; +14.1% ; +44.7% |
| VALUE PICKS | +15.6% ; **+4.4%** ; +28.1% | +13.0% ; **+9.9%** ; +16.1% | +22.2% ; +18.9% ; +25.6% |
| WHOLE GROWTH | +20.2% ; +14.3% ; +26.5% | +21.0% ; +17.5% ; +24.6% | +19.5% ; +9.7% ; +30.2% |
| WHOLE VALUE | +15.0% ; +11.3% ; +18.9% | +15.9% ; +12.2% ; +19.8% | +15.5% ; +14.2% ; +16.9% |
| SPY | +11.1% ; +6.8% ; +15.6% | +11.1% ; +6.9% ; +15.4% | +11.1% ; +7.4% ; +14.9% |

- **The yield filter points the wrong way off ORIG24.** When the 10-year yield is rising, the filter tilts to
  value, but growth beat value in that regime on WIDE68 (+18.5% against +4.4% for the picks) and on NEW44 (+19.1%
  against +9.9%). Only on ORIG24 did value win while yields rose (+18.9% against +14.1%).
- **Off the 24, the picks trail their own whole basket in three of four cases.**
  - WIDE68 growth: +19.3% against +20.2%.
  - NEW44 growth: +20.6% against +21.0%.
  - NEW44 value: +13.0% against +15.9%.
  - The fourth case, WIDE68 value, wins by 0.6 points (+15.6% against +15.0%).

  So selection inside a sleeve adds nothing measurable. ORIG24's growth picks beat their whole basket by 9 points,
  and that gap is the fit.

## 7. Check: concentration of the main book

Each name's share of the summed monthly returns, before stops. TECH is AAPL, MSFT, AVGO, ACN, NVDA, ADBE, AMD, CRM,
IBM, INTC, MU, GOOG, META and NFLX.

| Universe | Names ever held | Tech share of weight ; of return | Top names |
|---|---|---|---|
| WIDE68 | 65 | 27% ; 35% | NVDA 19%, OKE 10%, MNST 8%, LLY 8%, AVGO 7%, SHW 6%, V 6%, TRGP 5% |
| NEW44 | 41 | 24% ; 29% | INTC 12%, OKE 10%, MNST 9%, NFLX 8%, V 8%, CRM 7%, TRGP 7%, WMB 6% |
| ORIG24 | 24 | 30% ; 52% | NVDA 23%, AVGO 13%, MSFT 9%, F 8%, MAR 7%, AAPL 7% |

On ORIG24 half the return came from tech, NVDA and AVGO above all. That concentration, not the rule, is what WIDE68
and NEW44 lacked.

## 8. Calendar years

| Year | WIDE68 main | WIDE68 + VOL25 | NEW44 main | ORIG24 main | WIDE68 EQUAL | SPY |
|---|---|---|---|---|---|---|
| 2008 | −17.0% | −8.5% | −1.8% | +1.0% | −25.9% | −34.6% |
| 2009 | +34.8% | +31.6% | +73.2% | +55.4% | +46.9% | +26.4% |
| 2010 | +16.6% | +23.2% | +41.7% | +15.2% | +20.6% | +15.1% |
| 2011 | +8.0% | +4.9% | +12.6% | +16.7% | +7.1% | +1.9% |
| 2012 | +22.8% | +22.8% | +7.3% | +20.5% | +18.7% | +16.0% |
| 2013 | +19.4% | +19.4% | +32.6% | +30.3% | +40.9% | +32.3% |
| 2014 | +7.3% | +7.3% | +9.6% | +26.5% | +21.6% | +13.5% |
| 2015 | +7.5% | +8.9% | +11.5% | +17.9% | +3.6% | +1.3% |
| 2016 | +23.5% | +23.5% | +7.3% | +36.5% | +25.3% | +12.0% |
| 2017 | +13.5% | +13.5% | +3.4% | +33.0% | +29.1% | +21.7% |
| 2018 | −12.7% | −13.1% | +4.8% | −21.2% | −1.3% | −4.6% |
| 2019 | +29.3% | +25.8% | +28.5% | +48.7% | +37.6% | +31.2% |
| 2020 | +73.3% | +68.8% | +63.0% | +88.6% | +20.9% | +18.4% |
| 2021 | +36.2% | +36.2% | +33.3% | +62.3% | +33.0% | +28.7% |
| 2022 | −19.7% | −20.4% | −6.5% | +9.6% | −9.2% | −18.2% |
| 2023 | +27.0% | +27.0% | +21.7% | +29.7% | +23.9% | +26.2% |
| 2024 | +27.2% | +27.2% | −12.1% | +56.1% | +19.8% | +24.9% |
| 2025 | −16.3% | −22.2% | **−34.5%** | +7.8% | +15.3% | +17.7% |
| 2026 to Dec 4 | +53.6% | +52.5% | +54.9% | +23.8% | +25.3% | +7.6% |

The picking books are lumpy. One great year (2020) carries much of the wide book's record, and the out-of-sample
book lost a third of its value in 2025, a year when WIDE68's equal weight rose 15% and SPY 18%.

## 9. The newest month (bought 2026-10-05; the yield trend favours VALUE)

| Universe | Book | Third picks |
|---|---|---|
| WIDE68 | NKE 37.5%, LOW 37.5%, AAPL 12.5%, INTC 12.5% | growth AMD, value RCL |
| NEW44 | PM 37.5%, AWK 37.5%, INTC 12.5%, AMD 12.5% | growth TMO, value DOW |
| ORIG24 | NKE 37.5%, LOW 37.5%, AAPL 12.5%, CAT 12.5% | growth AVGO, value BMY |

INTC and AMD land in the *growth* sleeve because their EPS collapsed, which pushes their own P/E percentile to
99. This is recorded as an observation, not fixed: changing the rule after seeing the outcomes would be the same
kind of fit this file exposes.

## Data checks

- **Listing dates.** No ticker's prices start after its first as-of date.
- **Daily moves over 35%.** Every one since 2008 was checked:

  | Ticker | Date | Move | Note |
  |---|---|---|---|
  | AMD | 2016-04-22 | +52% | |
  | FANG | 2020-03-09 | −45% | the March 2020 oil crash |
  | OKE | 2020-03-09 | −38% | the March 2020 oil crash |
  | TRGP | 2020-03-09 | −53% | the March 2020 oil crash |
  | TRGP | 2020-03-19 | +35% | the March 2020 oil crash |
  | NFLX | 2013-01-24 | +42% | |
  | NFLX | 2022-04-20 | −35% | |
  | MRNA | 2026-08-19 | +177% | the Phase 3 melanoma vaccine readout with Merck |

  All are real market moves. MRNA's built reports also print the move, at $63.32 on 2026-08-14 and $145.13 on
  2026-08-21.
- **MRNA's effect.** No picking book held MRNA from June to August 2026. The day adds about 2.6% to WIDE68's equal
  weight in 2026 and 4% to NEW44's, roughly 0.15-0.2 points a year over the 19 years.

## Conclusion (hindsight; a hypothesis, never an input)

1. **The selected books were fitted to the 24 stocks.** On the 44 stocks the rules never saw, the main book (+15.6%,
   Sharpe 0.75) trails plain equal weight (+17.3%, 0.89). Its ORIG24 edge rests on exactly 2 picks a sleeve and on
   half its return coming from tech, NVDA and AVGO above all.
2. **The yield filter does not generalise.** Off the 24, growth beat value while yields rose, the opposite of what
   the filter assumes. Selection inside a sleeve adds nothing over holding the whole sleeve.
3. **What survives is the risk control on each position.** FIX10 and TRAIL15 pass the pre-declared rule on all three
   universes. TRAIL15 cuts WIDE68's worst drawdown from −51% to −36% without giving up return. The SPY overlays
   still cut beta, but they fail the rule off the 24.
4. **Equal weight's +17% against SPY's +11% is probably mostly survivorship.** All 68 tickers were chosen in 2026 as
   companies worth studying, which is the main limit of this whole staging series.

## Limits and calls that could carry hindsight

- **Survivorship.** The 44 "new" tickers are out of sample across stocks but not in time, and they were also chosen
  in 2026. Every return here, equal weight's included, is flattered by it.
- **The universes.** NEW44 is a different mix from ORIG24: it has more utilities and financials, and it lacks NVDA,
  ORIG24's largest single contributor. A rule that needs one great stock to lead would fail there for that reason
  alone. That is part of the finding, not a defect of the test.
- **Pre-declared settings.** The basket thirds, the 1-month cohort, the 0.10% cost and the Sharpe-in-both-halves
  rule were all chosen earlier on ORIG24. They are reused as declared.
- **BMW** is excluded for currency, a choice made before the run.
- **The Yahoo prices** are adjusted total-return closes, refetched in this session through 2026-12-04.
