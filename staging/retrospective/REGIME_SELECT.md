# REGIME SELECT: do some stocks do better in some macro regimes? (HINDSIGHT)

The question: do some of the 68 stocks do better in some macro regimes, and can that choose stocks? The study tests
five regimes:
- liquidity (the Fed's balance sheet);
- hiking or cutting (the fed funds rate);
- gold above its 100-day average;
- the dollar above its 100-day average;
- the ISM rising or falling.

Each regime is read only from data public before the month's purchase. The study runs 2008-2026.

**Read this first.**
- **Fixed before the first run:** Part 1 (the map) and Part 2 (the selection rules), in the script's docstring.
  Every cell is printed.
- **Post-hoc:** Part 3 was designed after reading Part 1 and is labelled.
- **Labels, not inputs:** everything here is a hypothesis. Nothing here may enter a model, a fact sheet, a builder
  or a method rule (retro/README.md, "The one rule"). The script reads only. No new date was built.

    python3 staging/retrospective/regime_select.py            # the regimes, Parts 1-2, the current states
    python3 staging/retrospective/regime_select.py posthoc    # POST-HOC, labelled (Part 3)

## The regimes

Each regime is read on the trading day before the month's purchase, from data public by then.

| Regime | States | Rule | Source (file) | Used from | Months 2008-2026 |
|---|---|---|---|---|---|
| LIQ | EASY / TIGHT | Fed total assets above / below 26 weeks earlier | H.4.1, RESPPMA_N.WW (`data/fed_total_assets_h41.csv`) | Wednesday level + 2 days | EASY 131, TIGHT 95 |
| RATES | HIKING / CUTTING / HOLD | Effective fed funds rate vs 182 days earlier: up ≥ 0.25, down ≥ 0.25, else HOLD | H.15, RIFSPFF_N.B (`data/fed_funds_effective_h15.csv`) | the day + 3 days | HOLD 131, HIKING 50, CUTTING 45 |
| GOLD | UP / DOWN | Gold futures close (Yahoo GC=F) above / below its 100-day average | Yahoo | the last close before | UP 139, DOWN 87 |
| USD | UP / DOWN | Dollar index (Yahoo DX-Y.NYB) above / below its 100-day average | Yahoo | the last close before | UP 119, DOWN 107 |
| ISM | UP / DOWN | PMI proxy above / below 3 months earlier | OECD US manufacturing confidence (`data/us_mfg_confidence_oecd.csv`, the STYLE_SWITCH.md proxy) | the 5th of the next month | UP 117, DOWN 109 |

**Data notes**
- **The two Fed files are new.** They came from the Fed's Data Download Program on 2026-12-06, and each file's
  header names its series.
- **Holiday rows removed.** The funds file's holiday rows (-9999) were removed before any run that is reported.
  The loader refuses the marker.
- **2003-2007 are training history only.** The walk-forward rules use those 60 months to build their first scores.
  The months are never traded or scored.

## 1. The map (fixed before the run)

The table shows each group's monthly excess over equal weight of all 68 in one state, minus the excess in the other
state. Each cell gives the annualised difference and its t, then the difference in 2008-16 and in 2017-26.

A cell **replicates** (in bold) if both halves have the same sign and |t| ≥ 2.

| Group | LIQ: EASY − TIGHT | RATES: HIKING − CUTTING | GOLD: UP − DOWN | USD: UP − DOWN | ISM: UP − DOWN |
|---|---|---|---|---|---|
| TECH | −3.9%, −0.5 ; −1 ; −2 | +1.9%, +0.1 ; − ; −4 | **+18.0%, +2.4 ; +11 ; +24** | **−20.8%, −2.8 ; −4 ; −36** | +3.6%, +0.5 ; +8 ; +1 |
| MEDIA | −2.5%, −0.3 ; +5 ; −20 | −4.9%, −0.4 ; − ; +2 | +0.2%, +0.0 ; −5 ; +9 | −15.0%, −1.8 ; −8 ; −21 | −6.6%, −0.8 ; +1 ; −15 |
| ENERGY | −4.4%, −0.4 ; −16 ; +6 | +19.1%, +1.0 ; − ; +11 | +8.3%, +0.8 ; +13 ; +2 | −5.0%, −0.5 ; −17 ; +6 | −2.2%, −0.2 ; +4 ; −7 |
| MATERIALS | −1.0%, −0.2 ; −4 ; −1 | −9.3%, −1.0 ; − ; −11 | −0.6%, −0.1 ; −10 ; +9 | **+13.6%, +2.2 ; +19 ; +8** | **−14.4%, −2.3 ; −19 ; −10** |
| INDUSTRIALS | +1.5%, +0.4 ; +2 ; +1 | −2.9%, −0.4 ; − ; −3 | −2.3%, −0.6 ; −2 ; −3 | +4.0%, +1.0 ; −0 ; +8 | +3.0%, +0.8 ; +2 ; +4 |
| DISCRETIONARY | −0.9%, −0.1 ; −5 ; −3 | −10.3%, −0.6 ; − ; +2 | +5.1%, +0.7 ; +15 ; −3 | +1.2%, +0.2 ; −4 ; +6 | **−19.1%, −2.4 ; −20 ; −19** |
| STAPLES | +7.2%, +1.1 ; +25 ; −3 | −6.2%, −0.5 ; − ; −7 | −11.2%, −1.7 ; −12 ; −10 | **+16.5%, +2.5 ; +13 ; +19** | +4.3%, +0.6 ; +6 ; +3 |
| HEALTH | +9.2%, +1.5 ; +1 ; +19 | +7.4%, +0.6 ; − ; +4 | **−20.6%, −3.4 ; −15 ; −27** | +9.3%, +1.5 ; +5 ; +13 | **+16.0%, +2.6 ; +10 ; +21** |
| FINANCIALS | −2.7%, −0.5 ; −8 ; −1 | −5.5%, −0.4 ; − ; +3 | −2.2%, −0.4 ; +3 ; −7 | −2.5%, −0.4 ; −6 ; +0 | +1.0%, +0.2 ; −4 ; +5 |
| UTILITIES | +2.5%, +0.3 ; +17 ; −5 | +4.6%, +0.3 ; − ; +0 | −10.9%, −1.4 ; −19 ; −3 | **+19.3%, +2.5 ; +13 ; +25** | +2.8%, +0.4 ; −2 ; +7 |
| CYCLICAL | −6.3%, −1.3 ; −11 ; −0 | −3.3%, −0.4 ; − ; −11 | +9.1%, +1.8 ; −5 ; +22 | −8.0%, −1.7 ; +0 ; −16 | −6.7%, −1.4 ; −12 ; −2 |
| DURABLE | +1.0%, +1.0 ; +2 ; −0 | +0.4%, +0.2 ; − ; +2 | −1.9%, −1.7 ; +1 ; −5 | +1.6%, +1.5 ; −0 ; +3 | +1.5%, +1.4 ; +2 ; +1 |
| HIGH VOL third | −4.6%, −0.9 ; −12 ; +2 | −4.5%, −0.5 ; − ; −5 | **+12.9%, +2.5 ; +12 ; +13** | **−11.3%, −2.2 ; −6 ; −17** | −3.5%, −0.7 ; −6 ; −1 |
| LOW VOL third | +3.5%, +0.8 ; +10 ; −1 | +3.9%, +0.5 ; − ; +3 | **−11.8%, −2.8 ; −13 ; −11** | **+11.0%, +2.6 ; +6 ; +16** | +2.0%, +0.5 ; +3 ; +1 |

**13 of 70 cells replicate, against about 2 by chance. They are not 13 separate findings:**
1. **Gold and the dollar are one risk-appetite axis.** They agree, gold up with the dollar down or the reverse, in
   148 of 226 months.
   - When gold is above its trend or the dollar below it, TECH and the high-volatility third lead.
   - When the dollar is strong or gold weak, STAPLES, UTILITIES, HEALTH and the low-volatility third lead.
   - The gaps are large: 11 to 21 points a year.
2. **The ISM works the contrarian way.**
   - MATERIALS and DISCRETIONARY do better while the ISM is *falling*: by 14 and 19 points a year.
   - HEALTH does better while it is rising: by 16 points.
   - Cyclical stocks seem to rally ahead of the turn, not after it.
3. **Liquidity and rates show nothing.**
   - The Fed balance sheet, EASY or TIGHT, moves no group reliably.
   - HIKING against CUTTING cannot be tested in 2008-2016: too few hiking months, as the first hike came in December
     2015. No rates cell reaches |t| 1.1.
   - The business kind (CYCLICAL / DURABLE) shows nothing either.
4. **One surprise against the usual story.** MATERIALS did better when the dollar was strong, not weak.

## 2. The selection rules (fixed before the run): none passes

Each month, each stock (or sector) gets a score from the past only: its mean excess in past months in the same regime
state as now. A book holds the top third of stocks (W-) or the top 3 sectors (S-). The control (C-) uses every past
month, with no regime. W-ALL and S-ALL average the five regime scores.

**To pass, a book must:**
- beat EQUAL in all four cells (stock halves A and B, each in 2008-16 and in 2017-26);
- have a t of at least 2 on all 68;
- AND beat its control in all four cells.

Excess over EQUAL is in %/yr. The Sharpe is on monthly returns; EQUAL's is 0.99.

| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe | vs control (4 cells) | Passes |
|---|---|---|---|---|---|---|---|---|
| C-STOCK (control) | +7.5 | +1.0 | −1.8 | +9.7 | +2.7, 1.26 | 0.96 | | |
| W-LIQ | +5.4 | +1.5 | −1.8 | +4.6 | +2.1, 0.99 | 0.96 | −2.1, +0.4, −0.0, −5.2 | no |
| W-RATES | +1.4 | +1.3 | −3.8 | +3.5 | +1.3, 0.70 | 0.94 | −6.1, +0.3, −2.0, −6.3 | no |
| W-GOLD | +7.7 | +4.2 | −2.6 | +9.4 | +3.9, 1.91 | 0.99 | +0.3, +3.1, −0.8, −0.4 | no |
| W-USD | +5.8 | +6.9 | −2.9 | +6.0 | +3.6, 1.94 | 1.08 | −1.7, +5.9, −1.1, −3.7 | no |
| W-ISM | +6.0 | +3.0 | −1.6 | +5.7 | +3.6, 1.74 | 1.01 | −1.5, +2.0, +0.2, −4.1 | no |
| W-ALL | +5.3 | +4.0 | −5.4 | +7.8 | +3.4, 1.69 | 1.01 | −2.2, +3.0, −3.6, −2.0 | no |
| C-SECTOR (control) | +10.0 | +0.2 | −1.7 | +0.8 | +0.5, 0.24 | 1.02 | | |
| S-LIQ | +8.7 | +0.7 | −3.4 | −1.2 | +1.9, 0.83 | 1.11 | −1.3, +0.5, −1.7, −2.0 | no |
| S-RATES | +6.6 | −3.6 | −6.8 | −0.4 | −1.4, −0.71 | 0.85 | −3.4, −3.8, −5.1, −1.1 | no |
| S-GOLD | +6.9 | −0.9 | −2.6 | +2.1 | +0.7, 0.31 | 0.96 | −3.0, −1.1, −0.9, +1.3 | no |
| S-USD | +9.7 | +1.3 | −5.3 | −4.6 | +4.9, 2.30 | 1.31 | −0.3, +1.1, −3.7, −5.4 | no |
| S-ISM | +4.9 | +1.8 | −3.3 | +0.7 | +0.7, 0.34 | 1.01 | −5.1, +1.6, −1.6, −0.1 | no |
| S-ALL | +9.0 | −1.5 | −5.3 | −2.1 | +1.9, 0.87 | 1.07 | −1.0, −1.7, −3.6, −2.9 | no |

**0 of 12 regime books pass. None beats its own control in all four cells.**
- **Why the stock books fail:** a stock's past average in one regime state is mostly noise plus the stock's own
  long-run trend. The control already captures that trend: past winners kept winning, in this survivor set.
- **S-USD comes closest.** On all 68 it made +4.9%/yr (t 2.30) with a Sharpe of 1.31 against 0.99, but it lost in
  both of stock half B's periods.

## 3. POST-HOC: a volatility switch on gold and the dollar (labelled)

The map's clearest axis is high-volatility stocks against low-volatility stocks, switched by gold and the dollar. The
tests below were designed after seeing it. Each book holds a third of the 68 by 252-day volatility, equal weight,
monthly, after costs.

### H1. The plateau

HIGH VOL minus LOW VOL, UP minus DOWN. Each cell gives the annualised difference and t, then 2008-16 ; 2017-26.

| Regime | 50-day average | 100-day | 200-day |
|---|---|---|---|
| GOLD | +11.2%, 1.2 ; +11 ; +11 | +23.8%, 2.6 ; +23 ; +24 | +20.4%, 2.2 ; +22 ; +18 |
| USD | −15.4%, −1.7 ; −7 ; −23 | −21.7%, −2.4 ; −10 ; −33 | −12.8%, −1.4 ; −0 ; −24 |

- **Gold:** the sign holds at every length and in both halves; the 100-day average is the strongest.
- **The dollar:** its effect sits mostly in 2017-2026.

### H2. Fixed rules read from the map: IN SAMPLE

| Rule | Holds |
|---|---|
| GOLD->VOL | gold UP: the high third; DOWN: the low third |
| USD->VOL | dollar DOWN: the high third; UP: the low third |
| BOTH | the third the two agree on, else equal weight |

**Why each rule needs its own MIX.** Holding the high third *always* also beats equal weight (+8.0%/yr), because
today's high-volatility survivors include NVDA, AMD and AVGO. A switch must therefore beat its **MIX**: the same
average holdings, held every month. GOLD->VOL's MIX holds the high third with 62% of the book and the low third with
38%.

Daily, all 68 stocks. Each cell gives return / Sharpe / worst drawdown ; Sharpe 2008-16 ; 2017-26.

| Book | No stop | 10% stop (FIX10) |
|---|---|---|
| EQUAL | +17.3% / 0.90 / −45% ; 0.78 ; 1.04 | +16.6% / 1.02 / −40% ; 0.90 ; 1.15 |
| **GOLD->VOL** | +24.8% / 1.04 / −43% ; 0.92 ; 1.16 | **+23.4% / 1.13 / −29% ; 0.99 ; 1.27** |
| GOLD->VOL MIX | +19.6% / 0.93 / −47% ; 0.81 ; 1.07 | +18.7% / 1.05 / −39% ; 0.92 ; 1.19 |
| USD->VOL | +23.1% / 1.08 / −45% ; 0.86 ; 1.30 | +22.3% / 1.18 / −38% ; 0.96 ; 1.40 |
| USD->VOL MIX | +17.7% / 0.92 / −44% ; 0.80 ; 1.05 | +16.9% / 1.04 / −38% ; 0.92 ; 1.16 |
| BOTH | +23.8% / 1.09 / −40% ; 0.92 ; 1.26 | +22.6% / 1.18 / −34% ; 1.00 ; 1.38 |
| BOTH MIX | +18.4% / 0.92 / −45% ; 0.80 ; 1.06 | +17.6% / 1.04 / −39% ; 0.92 ; 1.17 |
| ALWAYS LOW VOL | +10.8% / 0.74 / −38% ; 0.71 ; 0.77 | +11.0% / 0.85 / −33% ; 0.84 ; 0.86 |
| ALWAYS HIGH VOL | +24.6% / 0.93 / −56% ; 0.79 ; 1.09 | +22.8% / 1.02 / −44% ; 0.87 ; 1.18 |

**In sample, all three switches beat their MIX and EQUAL in both halves, with or without the stop.**
- **Excess over EQUAL:** positive in all four stock-and-time cells for each rule; t from 2.2 to 3.2.
- **GOLD->VOL with the stop:** it keeps the high third's return (+23.4%) while cutting the worst drawdown to −29%,
  against −44% for always holding the high third.
- **The caveat:** it was read from these months.

### H3. The rule chosen on 2008-2016 alone, then traded in 2017-2026

Using only 2008-2016, the gold split had the largest t among the regimes (+23.0%/yr, t 1.72). That is too weak to
trust on its own, but it would have picked GOLD->VOL. In 2017-2026, which played no part in the choice:
- **Excess over EQUAL:** +7.6%/yr in stock half A and +8.2% in half B. On all 68 it was +8.4%/yr, t 2.37.
- **Sharpe:** on daily returns, 1.16 against EQUAL's 1.04 and its MIX's 1.07. With the stop, 1.27 against 1.15
  and 1.19.
- **But on monthly returns** its Sharpe equals EQUAL's (1.18 against 1.18). It earned more by taking more risk, and
  the gain per unit of risk is not clear.

### H4 and H5. Walk-forward versions (decisions from the past only; the design is post-hoc)

**H4: score the three thirds by level.** This learns only that the high third won in every state. It holds the high
third in 210-226 of 226 months, so it is the ALWAYS HIGH VOL book, and it adds nothing over its control.

**H5: switch on the difference.** In state s, hold the high third if HIGH minus LOW was larger in past s months
than in past months of the other state. Each state needs at least 12 past months, and 2003-2007 count as training.

| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t |
|---|---|---|---|---|---|
| SWITCH-GOLD | −0.1 | +7.6 | +3.1 | +8.2 | +5.0, 1.94 |
| SWITCH-USD | −0.8 | +9.8 | −8.4 | −1.6 | +2.9, 1.22 |
| SWITCH-BOTH | −0.9 | +8.0 | −3.5 | +2.7 | +3.6, 2.16 |

Each cell gives return / Sharpe / worst drawdown ; Sharpe 2008-16 ; 2017-26.

| Book | No stop | FIX10 |
|---|---|---|
| SWITCH-GOLD | +21.5% / 0.92 / −56% ; **0.69** ; 1.16 | +21.7% / 1.07 / −40% ; **0.88** ; 1.27 |
| SWITCH-GOLD MIX | +19.6% / 0.93 / −47% ; 0.80 ; 1.07 | +18.6% / 1.05 / −39% ; 0.92 ; 1.19 |

**The honest version fails in 2008-2016.**
- **Why:** with 2003-2007 as its only past, the walk-forward had not yet learned the gold rule. Gold was rising in
  42 of those 60 months.
- **After 2016:** by then it had learned the rule and traded exactly like GOLD->VOL, so its 2017-2026 is H3's
  result.
- **The dollar switch:** it never learned a stable rule. Its half-B cells are negative.

### H6. Is gold just the stock market's trend? No.

- **Agreement:** SPY above its own 100-day average agrees with the gold state in 128 of 226 months, close to a coin
  flip.
- **SPY's trend explains nothing:** used as the regime, it gives no high-minus-low split (−8.9%/yr, t −0.70; the
  halves disagree).
- **The gold split holds inside each SPY state:** +19.2%/yr in SPY-up months and +37.6%/yr in SPY-down months, with
  the same sign in both halves.
- **The regime changes often enough to test:** gold has 52 spells in 226 months (median 4 months) and the dollar 58,
  so the split does not rest on one or two long episodes.

## 4. Now

| Date | LIQ | RATES | GOLD | USD | ISM |
|---|---|---|---|---|---|
| Latest formation (2026-10, bought 2026-10-05) | EASY | HOLD | DOWN | UP | UP |
| Data to 2026-12-04 | EASY | **HIKING** (fed funds 3.62% in June to 3.89%) | DOWN | UP | UP (the proxy ends 2026-05 and carries) |

**What the map favours now:**
- **Gold down and the dollar up:** the low-volatility third, STAPLES, UTILITIES and HEALTH.
- **ISM up:** HEALTH again. It is against DISCRETIONARY and MATERIALS, though MATERIALS gains from the strong dollar.
- **Against:** TECH and the high-volatility third.
- **Rates:** hiking has no reliable effect in this data.

Every post-hoc switch (GOLD, USD, BOTH, fixed or walk-forward) holds the **low-volatility third** now:

AAPL, AWK, AXP, CB, ETR, JPM, KMI, MMM, MNST, NEE, PEP, PFE, PG, SCHW, SO, UNP, V, WFC, WM, WMB, WMT, XOM.

The pre-declared walk-forward book W-ALL would still hold mostly the long-run winners (MRNA, MNST, NFLX, AAPL, AVGO,
AMD, NVDA and others). Its stock scores reflect each stock's own history more than the regime.

## Conclusion (hindsight; a hypothesis, never an input)

1. **Yes, groups of stocks behave differently across regimes, but mainly along one axis.**
   - **Risk appetite, read from gold and the dollar:** high-volatility stocks and tech lead when gold is above its
     trend or the dollar below it; defensives and low volatility lead otherwise.
   - **The ISM, read the contrarian way:** cyclicals do better while the ISM is still falling.
   - **Nothing reliable:** liquidity (the Fed balance sheet) and the rate cycle.
2. **Regime-conditional stock picking does not work.** Every pre-declared selection rule, stock or sector, fails its
   own regime-free control. Per-stock regime histories are too short and noisy.
3. **The one usable rule is coarse.** Switch between the high- and low-volatility thirds on gold's 100-day trend,
   optionally confirmed by the dollar.
   - In sample, with a 10% stop: Sharpe 1.13 and a worst drawdown of −29%, against EQUAL FIX10's 1.02 and −40%.
   - Chosen on 2008-2016 alone, it held in 2017-2026: +8.4%/yr over EQUAL, t 2.37, and a better daily Sharpe.
   - Its honest walk-forward lost in 2008-2016, though. Treat it as a hypothesis to watch, not a proven edge.
4. **Cheapest test going forward:** the rule is fixed as of 2026-12-06, and every month from now is out of sample.
   Today it says to hold the defensive, low-volatility side.

## Limits

- **Survivorship.** All 68 stocks were chosen in 2026. That inflates the high-volatility third's return, and with it
  the size of any switch's gain. The MIX controls remove the level effect but not the inflated spread.
- **The t-statistics treat months as independent.** Regimes persist (52 gold spells), so the evidence is weaker than
  the t's suggest.
- **Many tests, one survivor.** 70 map cells and 12 books were run before the post-hoc part. It chose the strongest
  axis, and that choice flatters H2.
- **Data vintages.**
  - The PMI proxy and the Fed series are current vintages, not first releases.
  - The PMI proxy ends at 2026-05, so the recent ISM states are carried.
  - GC=F is a rolling futures series.
- **Costs and cash.** Costs are 0.10% of turnover, plus two trades per stop. Cash after a stop earns 0%. There are
  no taxes.
