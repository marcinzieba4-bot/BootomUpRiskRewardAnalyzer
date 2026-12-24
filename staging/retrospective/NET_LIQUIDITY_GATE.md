# NET LIQUIDITY GATE: bullish stocks only while liquidity rises, since 2017 (HINDSIGHT)

The owner asked to play the smoothed liquidity regimes since 2017: hold the stocks our models read as bullish on
fundamentals while the regime reads UP, nothing otherwise, with the aim of cutting drawdowns.

**Read this first.**
- **Fixed before the first run** (116ed17d2f): the pick, the gate, the books, the variants, the drawdown measures and
  the verdict.
- **In sample:** the regime (BAND25) was chosen on the 2008-2026 liquidity path. NET_LIQUIDITY_SMOOTH.md had already
  shown SPY rising +24% a year in UP stretches against +6% in DOWN since 2017, so gating on it since 2017 was bound to
  look good. The stock pick uses no return.
- **Post-hoc:** section 5 (the SPY trend filter alone against the liquidity gate), added after the run and labelled.
- **Labels only:** nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The one
  rule").

    python3 staging/retrospective/net_liquidity_gate.py           # every pre-declared table
    python3 staging/retrospective/net_liquidity_gate.py posthoc   # section 5

## 1. The rule

- **The regime:** BAND25 (NET_LIQUIDITY_SMOOTH.md). UP once net liquidity's 100-day average has risen more than 0.25%
  over 20 trading days, DOWN once it has fallen more than 0.25%, else unchanged.
- **The bullish stocks:** every listed stock whose fundamental composite reads Bull or Extreme Bull (at least 2.375),
  equal weight, from each month's first model. That is 15 to 42 of the 63-68 names (median 26). The book holds the
  last three monthly sets, with the 10% stop and 0.10% costs.
- **The gate:** in the book on a day if the regime read UP at the previous close; in cash otherwise, at the effective
  federal funds rate. Each switch costs 0.10%. Since 2017 that is 48% of the days and 14 switches.

## 2. The result, 2017-2026 (all 68)

| Book | Return a year | Volatility | Sharpe | Worst drawdown | Calmar | Ulcer | Invested |
|---|---|---|---|---|---|---|---|
| **Gated bulls (10% stop)** | +16.9% | 11.4% | 1.43 | **−21%** | 0.80 | 3.5% | 48% |
| Bulls always (10% stop) | +20.5% | 15.8% | 1.26 | −22% | 0.94 | 6.0% | 100% |
| Equal weight (10% stop) | +17.8% | 15.3% | 1.15 | −23% | 0.79 | 5.3% | 100% |
| SPY | +14.4% | 18.2% | 0.83 | −34% | 0.43 | 7.2% | 100% |
| Gated SPY | +12.5% | 13.5% | 0.94 | −34% | 0.37 | 4.8% | 48% |

Calmar is the annual return over the worst drawdown. Ulcer is the root mean square of the daily drawdown, so it
measures how deep and how long the typical drawdown runs.

Variants (shown, not chosen among):

| Variant | Return | Sharpe | Worst drawdown | Calmar |
|---|---|---|---|---|
| No stop | +17.5% | 1.24 | −34% | 0.52 |
| Monthly gate | +16.2% | 1.38 | −21% | 0.76 |
| Half in DOWN | +18.9% | 1.43 | −21% | 0.89 |
| Cash at 0% | +15.1% | 1.29 | −21% | 0.71 |
| **+ SPY trend (SPY above its 200-day average)** | +15.1% | **1.72** | **−12%** | **1.25** |

By period, gated bulls against bulls always:
- **2017-2021:** −21% against −21%.
- **2022-2026:** −14% against −22% (Calmar 1.11 against 0.85).

## 3. The verdict: NO

- **(a) Worst drawdown shallower than all three:** yes, but only just (−21.2% against −21.9%, −22.5%, −33.7%).
- **(b) Higher Calmar than all three:** no (0.80 against bulls always 0.94).
- **(c) Shallower than bulls always in both halves:** yes on the letter, but 2017-2021 is a tie (−21.2% both).
- **The same on the other stock sets:** (a) and (b) fail on A, B and NEW44 too.

The gate lowered the volatility (15.8% to 11.4%) and nearly halved the ulcer index (6.0% to 3.5%). It did not cut the
worst drawdown, the 2020 crash, because liquidity was rising through it. It cost 3.6 points a year.

## 4. Where the drawdowns went: SPY's five worst since 2017

| SPY peak → trough | SPY | Regime UP on | Gated bulls | Bulls always | Equal | Gated SPY |
|---|---|---|---|---|---|---|
| 2020-02-19 → 2020-03-23 | −33.7% | 100% of days | −21.2% | −21.2% | −21.4% | −33.7% |
| 2022-01-03 → 2022-10-12 | −24.5% | 9% | **−5.7%** | −20.4% | −18.0% | −9.0% |
| 2018-09-20 → 2018-12-24 | −19.3% | 0% | **+0.6%** | −20.4% | −18.2% | +0.6% |
| 2025-02-19 → 2025-04-08 | −18.8% | 53% | −10.7% | −13.5% | −14.6% | −9.5% |
| 2026-10-06 → 2026-11-20 | −11.5% | 73% | +5.7% | +0.8% | +1.1% | −3.4% |

- **The gate dodges slow, liquidity-driven bear markets:** 2018's quantitative tightening and 2022's.
- **It does not dodge fast shocks** that come while liquidity is rising: the 2020 crash, most of April 2025.
- **The 10% stop did the work in 2020:** −21% against SPY's −34%; without the stop the gated book fell 34%.

## 5. ADDED AFTER THE FIRST RUN: the liquidity gate against the SPY trend filter

The bulls with the 10% stop. The trend filter holds them only while SPY closed above its 200-day average.

| Book | 2017-2026: worst DD / Calmar / return | 2022-2026 worst DD | 2008-2016: worst DD / Calmar / return |
|---|---|---|---|
| Bulls always | −22% / 0.94 / +20.5% | −22% | −39% / 0.34 / +13.1% |
| Liquidity gate | −21% / 0.80 / +16.9% | −14% | −39% / 0.24 / +9.4% |
| SPY trend only | −21% / 0.78 / +16.7% | −21% | **−22% / 0.47 / +10.5%** |
| **Both** | **−12% / 1.25 / +15.1%** | **−7%** | −28% / 0.27 / +7.5% |

Over SPY's worst windows since 2017:

| Window | Liquidity gate | SPY trend only | Both |
|---|---|---|---|
| 2020 crash | −21.2% | −12.1% | −12.1% |
| 2022 | −5.7% | −10.4% | −5.9% |
| 2018 Q4 | +0.6% | −11.6% | +0.6% |
| 2025 Feb-Apr | −10.7% | −3.5% | −1.0% |

- **Since 2017 the two are complementary:** liquidity catches the slow bears, the trend catches the fast crashes.
  Together the worst drawdown is −11% to −13% on all four stock sets, against −22% to −26% always held.
- **Before 2017 only the trend filter helped:** −22% against −39%. The liquidity gate added nothing, and both together
  (−28%) were worse than the trend alone.
- **Switches since 2017:** liquidity 14, trend 52, both 24.

## 6. The bullish names in each UP stretch since 2017

| UP stretch | Gated bulls | SPY | Bullish names on its first day |
|---|---|---|---|
| 2017-03-07 → 2018-01-19 | +32.0% | +21.6% | 23: ACN, ADBE, AMD, AWK, BMY, CB, EIX, ETR, INTC, KMI, MMM, MU, NEM, NVDA, OKE, PM, RCL, SCHW, SPGI, TRGP, UPS, WM, WMB |
| 2019-12-02 → 2020-09-29 | +23.8% | +9.6% | 15: ACN, AVGO, BKR, FANG, MSFT, NEE, NEM, NKE, PYPL, SHW, SPGI, TMO, UPS, VMC, WM |
| 2020-12-01 → 2022-01-26 | +24.9% | +19.9% | 19: AMD, AVGO, AWK, BMY, CHTR, ETR, F, LOW, MSFT, MU, PEP, PG, PM, PYPL, SHW, TMO, TRGP, UPS, WMT |
| 2023-03-24 → 2023-08-23 | +10.9% | +10.8% | 20: ACN, AVGO, AXP, BKR, CAT, CTVA, EIX, F, HON, IBM, KMI, MAR, NEE, RCL, SHW, SO, TRGP, WM, WMB, XOM |
| 2023-12-05 → 2024-05-10 | +20.1% | +14.9% | 28: AVGO, AWK, AXP, BKR, CAT, CB, EIX, ETR, F, IBM, JPM, LLY, MAR, MSFT, NVDA, OKE, PEP, PG, RCL, SHW, SO, TMO, TRGP, VMC, WFC, WM, WMB, XOM |
| 2025-03-13 → 2025-08-27 | +14.2% | +18.4% | 26: ACN, AMD, AMGN, AVGO, AWK, BMY, CTVA, EIX, ETR, F, FANG, IBM, JPM, LLY, MMM, MU, NEM, NVDA, OKE, PFE, SCHW, SPGI, TMO, VMC, WM, XOM |
| 2026-03-31 → 2026-11-06 | +31.1% | +16.3% | 27: AMD, AVGO, BMY, CAT, CB, EIX, HON, IBM, INTC, KMI, LLY, LMT, MSFT, MU, NEE, NVDA, PEP, RCL, SCHW, SHW, SPGI, TMO, TRGP, WFC, WM, WMB, XOM |

The gated book beat SPY in 6 of the 7 UP stretches (all but 2025).

**Most often bullish in the 56 UP months since 2017:** WM 49, AMD 47, AVGO 47, MU 44, MSFT 42, TMO 42, SHW 41, NVDA
38, EIX 37, ETR 37, LLY 35, SCHW 34, NEE 33. **Never bullish in an UP month:** CMCSA, CRM, META, NFLX, UNH.

**Other measures, gated the same way:** the top third by FUND, ADJ, GAP, FEV or XUP had worst drawdowns of −23% to
−27% and Calmar 0.59-0.79. None did better than the label.

## 7. Now (prices to 2026-12-04)

- **The regime:** DOWN since 2026-11-09, so the book is in cash.
- **What would turn it UP:** the 20-day change is −0.18%, and UP needs more than +0.25%. For that within 20 trading
  days, net liquidity must average about $5.95 trillion over them. The latest usable level is $5.808 trillion.
- **Bullish on fundamentals today, 33 of 68** (composite):
  - 3.0 and above: MU 3.70, SO 3.40, INTC 3.35, LLY 3.25, AVGO 3.20, UNP 3.10, CAT 3.00, ETR 3.00, NVDA 3.00;
  - 2.7-2.9: DOW 2.90, F 2.85, LYB 2.85, WM 2.85, KMI 2.75, MAR 2.70, SCHW 2.70;
  - 2.5-2.65: NEE 2.65, PM 2.60, BKR 2.55, MMM 2.55, WMT 2.55, ACN 2.50, AMD 2.50, TMO 2.50, TRGP 2.50, VMC 2.50;
  - 2.4-2.45: AXP 2.45, MRNA 2.45, MSFT 2.45, NEM 2.45, WFC 2.45, XOM 2.45, CHTR 2.40.

## Conclusion (hindsight; a hypothesis, never an input)

1. **The liquidity gate alone does not cut the worst drawdown.** It fails the verdict. The worst fall since 2017 (the
   2020 crash) came while liquidity rose, and the gate gave up 3.6 points a year.
2. **What the gate does cut:** volatility, from 15.8% to 11.4%, and the typical drawdown (ulcer 6.0% to 3.5%). It sat
   out 2018 Q4 and most of 2022 (+0.6% and −5.7% against −20%).
3. **The fast crashes need a price filter and the stop.** The 10% stop held the 2020 crash to −21%; without it, −34%.
   Adding the SPY 200-day trend filter cut the worst drawdown to −12% since 2017 on every set of stocks. That pairing is
   a shown variant whose strength was seen after the run.
4. **Only the trend filter has evidence in both eras.** Before 2017 it cut the worst drawdown from −39% to −22%, while
   the liquidity gate added nothing and pairing the two did worse than the trend alone.
5. **The bullish label picked well in UP stretches:** it beat SPY in 6 of the 7.

## Limits

- **Hindsight about the signal:** the regime and the 0.25% band were chosen on the 2008-2026 liquidity path, and SPY's
  2017-2026 return by regime was known.
- **The 68 stocks were chosen in 2026.**
- **Mechanics:**
  - Cash earns the federal funds rate.
  - Stopped positions earn 0% until the next monthly purchase.
  - Re-entry buys the book as the monthly rules hold it that day.
- **The data:** prices run to 2026-12-04, the H.4.1 data to 2026-12-02.
