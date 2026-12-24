# What works on 68 stocks? A replication test (HINDSIGHT)

WIDE_BACKTEST.md showed that the books chosen on 24 stocks were fitted to them. This file asks the question again, in
a way designed not to fit:
- **Broad books.** The top third of the universe, never 2 picks.
- **Two independent halves of the stocks.** A and B, alternating in alphabetical order.
- **Two halves of time.** 2008-2016 and 2017-2026.
- **A fair benchmark.** Equal weight of the same stocks. The 68 were all chosen in 2026, and that survivorship
  flatters both sides of the comparison; against SPY it would look like skill.
- **Fixed in advance.** Every candidate, its direction and the pass rules are in `robust_search.py`'s docstring,
  written before the first run.

This is a label, not an input. Nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). The script reads only. No new date was built.

    python3 staging/retrospective/robust_search.py            # the pre-declared tables (sections 1-7)
    python3 staging/retrospective/robust_search.py posthoc    # the post-hoc checks, labelled (P1-P3)

**The pass rules, fixed in advance**
- **A reading REPLICATES** if its top-third book beats equal weight after costs in all four cells (A and B, each in
  2008-2016 and 2017-2026), with t ≥ 2 on all 68.
- **A stop is ADOPTED** if COMBO_RISK.md's rule passes on all 68, on A and on B: a higher Sharpe in both time halves
  and a shallower worst drawdown.
- **Something WORKS** only if it beats plain equal weight on Sharpe in both time halves on A, on B and on NEW44 (the
  44 stocks never used to choose a rule).

## 1. Thirteen readings, one replicates

Each cell is the top-third book's annual excess over equal weight, after 0.10% costs.

| Reading (direction, source) | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe book / EQUAL | NEW44: excess, t | Replicates |
|---|---|---|---|---|---|---|---|---|
| epp_gap + (the 24) | +4.1% | +2.3% | −0.4% | +0.7% | +0.7%, +0.36 | 0.95 / 0.99 | −0.1%, −0.05 | no |
| pe_pctl + (the 24) | −0.3% | −1.9% | −1.4% | −3.5% | −1.0%, −0.54 | 0.93 / 0.99 | −1.1%, −0.51 | no |
| **vol + (the 24)** | +9.4% | +3.9% | +5.8% | +12.1% | **+7.7%, +2.88** | 0.95 / 0.99 | +7.8%, +2.63 | **yes** |
| dy − (the 24) | +8.4% | +1.3% | +2.1% | +6.0% | +4.1%, +1.71 | 0.98 / 0.99 | +5.1%, +1.92 | no |
| mom_12_1 + (literature) | −1.1% | −0.3% | −1.6% | +2.5% | +0.1%, +0.03 | 0.95 / 0.99 | +1.0%, +0.39 | no |
| dd_52w + (literature) | −3.2% | −5.4% | −8.9% | −7.4% | −6.1%, −2.80 | 0.78 / 0.99 | −7.2%, −3.11 | no |
| e2_rev + (literature) | +0.4% | −1.8% | −4.0% | +1.9% | −1.8%, −1.29 | 0.89 / 0.99 | −1.8%, −1.01 | no |
| eps_q_g + (literature) | +0.9% | −3.3% | −4.9% | +3.6% | −0.4%, −0.22 | 0.94 / 0.99 | +0.1%, +0.03 | no |
| eps_downyears − (literature) | −0.2% | −6.9% | −4.9% | +0.8% | −3.3%, −2.23 | 0.82 / 0.99 | −4.7%, −2.57 | no |
| peg − (literature) | −0.2% | +2.2% | −0.8% | +2.2% | +0.1%, +0.04 | 0.90 / 0.99 | −0.8%, −0.42 | no |
| rb − (house: Ratio B) | +4.4% | +1.0% | −1.4% | +6.5% | +2.7%, +1.59 | 0.99 / 0.99 | +2.9%, +1.41 | no |
| cons2y + (house) | +3.9% | −0.0% | +2.9% | +7.2% | +4.9%, +2.59 | 0.99 / 0.99 | +5.1%, +2.20 | no (one cell) |
| base_up + (house) | +3.1% | −0.7% | +2.8% | +10.4% | +4.7%, +3.15 | 1.08 / 0.99 | +5.2%, +2.66 | no (one cell) |

**One pattern runs through the table: riskier stocks did better.**
- High volatility replicates: +7.7% a year over equal weight on all 68 and +7.8% on NEW44.
- Stocks far below their 52-week high beat those near it (dd_52w, t −2.80).
- Unsteady earnings beat steady ones (eps_downyears, t −2.23).
- None of these carries a better Sharpe than equal weight. Each is more return for more risk, not an edge per
  unit of risk.
- The classic factors do nothing here: price momentum (t +0.03), earnings revisions (−1.29), PEG (+0.04).

## 2. Why the "riskier did better" pattern is not tradable (POST-HOC P1)

The 68 stocks were chosen in 2026, as companies worth studying. Volatile stocks that recovered are in the sample;
volatile stocks that failed are not. That is exactly where survivorship would show.

**The vol book's edge comes from a few big survivors.** Five names carry 72% of its excess:

| Name | Share of the excess |
|---|---|
| AMD | 16% |
| MU | 16% |
| NVDA | 15% |
| NFLX | 14% |
| RCL | 11% |

Remove those five and the excess falls to +4.8% (t 2.05), with a Sharpe of 0.86 against equal weight's 0.94.

**The house readings mostly ride the same names (POST-HOC P2).** base_up and cons2y missed the replication rule by
one cell each. A vol-neutral version of each (split at the median vol, top third inside each half) loses most of
the edge:

| Reading, vol-neutral | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe book / EQUAL | NEW44: excess, t |
|---|---|---|---|---|---|---|---|
| base_up + | −0.8% | −1.0% | −1.6% | +8.2% | +2.1%, +1.53 | 1.02 / 0.99 | +3.1%, +1.74 |
| cons2y + | −1.3% | −0.7% | +4.2% | +4.7% | +1.6%, +0.97 | 0.91 / 0.99 | +2.1%, +1.04 |

What is left is concentrated in half B after 2017. **base_up** stays a hypothesis worth watching live.

## 3. What does work: equal weight with a per-stock stop

Daily books, one-month cohorts. A stopped position sits in cash at 0% until the next month. Each cell gives return /
Sharpe / worst drawdown ; 2008-16 Sharpe ; 2017-26 Sharpe.

| Book | All 68 | A | B | NEW44 |
|---|---|---|---|---|
| EQUAL, no stop | +17.3% / 0.90 / −45% ; 0.78 ; 1.04 | +16.9% / 0.91 / −43% ; 0.83 ; 1.00 | +17.6% / 0.87 / −49% ; 0.72 ; 1.03 | +17.3% / 0.89 / −46% ; 0.77 ; 1.03 |
| **EQUAL TRAIL15** | +16.5% / 0.98 / −43% ; 0.85 ; 1.12 | +16.1% / 0.97 / −40% ; 0.91 ; 1.05 | +16.7% / 0.94 / −46% ; 0.77 ; 1.13 | +16.3% / 0.95 / −44% ; 0.83 ; 1.09 |
| **EQUAL FIX10** | +16.6% / 1.02 / −40% ; 0.90 ; 1.15 | +16.5% / 1.04 / −34% ; 0.99 ; 1.09 | +16.6% / 0.96 / −45% ; 0.80 ; 1.14 | +16.4% / 0.99 / −40% ; 0.88 ; 1.12 |
| vol top third, no stop | +24.2% / 0.92 / −56% ; 0.77 ; 1.09 | +22.7% / 0.90 / −51% ; 0.95 ; 0.85 | +25.1% / 0.87 / −63% ; 0.65 ; 1.13 | +24.3% / 0.90 / −51% ; 0.78 ; 1.04 |
| vol top third, FIX10 | +22.5% / 1.01 / −45% ; 0.84 ; 1.18 | +21.6% / 0.99 / −36% ; 1.06 ; 0.92 | +22.8% / 0.93 / −56% ; 0.66 ; 1.22 | +20.8% / 0.92 / −45% ; 0.78 ; 1.06 |
| SPY | +11.1% / 0.63 / −51% ; 0.45 ; 0.83 | | | |

**The stop rule, against the same book without the stop:**

| Book, stop | All 68 | A | B | NEW44 | Adopted |
|---|---|---|---|---|---|
| EQUAL TRAIL15 | passes | passes | passes | passes | yes |
| EQUAL FIX10 | passes | passes | passes | passes | yes |
| vol top third TRAIL15 | fails | fails | fails | fails | no |
| vol top third FIX10 | passes | passes | passes | fails | yes |

**WORKS?** Each cell is the book's Sharpe / plain equal weight's Sharpe.

| Candidate | A 08-16 | A 17-26 | B 08-16 | B 17-26 | NEW44 08-16 | NEW44 17-26 | Works |
|---|---|---|---|---|---|---|---|
| **EQUAL TRAIL15** | 0.91 / 0.83 | 1.05 / 1.00 | 0.77 / 0.72 | 1.13 / 1.03 | 0.83 / 0.77 | 1.09 / 1.03 | **yes** |
| vol top third, no stop | 0.95 / 0.83 | 0.85 / 1.00 | 0.65 / 0.72 | 1.13 / 1.03 | 0.78 / 0.77 | 1.04 / 1.03 | no |
| vol top third, FIX10 | 1.06 / 0.83 | 0.92 / 1.00 | 0.66 / 0.72 | 1.22 / 1.03 | 0.78 / 0.77 | 1.06 / 1.03 | no |

**What passes the test**
- **Equal weight with TRAIL15** is the only book that passed the pre-declared WORKS test: a higher Sharpe in every
  cell.
- **Equal weight with FIX10** is even more consistent in the table above, though the declared order meant it was not
  run through WORKS. Its Sharpe is 0.08-0.16 higher than plain equal weight's in every one of the six stock-by-time
  cells (TRAIL15: 0.05-0.10), and its worst drawdown is 4-9 points shallower.

**What it costs, and how big the gain is**
- **It is a modest edge, not a big one.** The stop gives up about 0.7-0.9 points of return a year. It does not
  protect a crash year: in 2008 TRAIL15 lost 29.5% against equal weight's 25.9%, as positions were stopped and then
  bought back. The gain comes from lower volatility in ordinary years.
- **Cash at 0%.** Cash earns 0% while a position is stopped out; T-bill interest would add a little.

**POST-HOC P3 (labelled):** base_up's top third with FIX10 has a Sharpe of 1.14 on all 68 against equal-weight
FIX10's 1.02. On half A, however, it scores 0.95 against 1.04, so it does not pass either.

## 4. Calendar years, all 68 (after costs)

| Year | EQUAL | EQUAL TRAIL15 | vol top third | vol top third FIX10 | SPY |
|---|---|---|---|---|---|
| 2008 | −25.9% | −29.5% | −33.6% | −34.6% | −34.6% |
| 2009 | +46.9% | +58.7% | +88.8% | +110.4% | +26.4% |
| 2010 | +20.6% | +19.3% | +32.7% | +32.3% | +15.1% |
| 2011 | +7.1% | +6.0% | −9.7% | −8.9% | +1.9% |
| 2012 | +18.6% | +18.5% | +20.1% | +17.9% | +16.0% |
| 2013 | +40.9% | +40.5% | +55.1% | +49.3% | +32.3% |
| 2014 | +21.6% | +19.7% | +22.3% | +15.8% | +13.5% |
| 2015 | +3.6% | +0.8% | +5.5% | −1.5% | +1.3% |
| 2016 | +25.3% | +23.3% | +48.7% | +40.7% | +12.0% |
| 2017 | +29.1% | +28.2% | +28.1% | +25.3% | +21.7% |
| 2018 | −1.3% | −3.1% | +1.4% | +0.2% | −4.6% |
| 2019 | +37.6% | +34.0% | +46.7% | +34.3% | +31.2% |
| 2020 | +20.9% | +21.8% | +26.6% | +34.2% | +18.4% |
| 2021 | +32.9% | +32.9% | +52.2% | +49.2% | +28.7% |
| 2022 | −9.2% | −8.9% | −14.6% | −8.4% | −18.2% |
| 2023 | +23.9% | +22.7% | +56.0% | +40.0% | +26.2% |
| 2024 | +19.8% | +19.7% | +23.3% | +24.3% | +24.9% |
| 2025 | +15.3% | +14.7% | +25.8% | +27.2% | +17.7% |
| 2026 to Dec 4 | +25.3% | +22.6% | +46.2% | +43.6% | +7.6% |

The vol book's big years (2009, 2016, 2021, 2023) came when volatile names surged, and the names in this sample are,
by construction, the ones that survived to do so. Its weak years (2008, 2011, 2022) are when the risk showed.

## 5. The newest month (bought 2026-10-05): the vol top third of all 68

MRNA, MU, INTC, AMD, CHTR, IBM, NEM, ACN, RCL, AVGO, CRM, PYPL, DOW, LYB, META, ADBE, CAT, EIX, F, NVDA, NKE, NFLX.

This is shown for completeness. Section 2 is the reason not to act on it.

## Conclusion (hindsight; a hypothesis, never an input)

1. **No stock-selection reading beats equal weight per unit of risk** across both halves of the stocks and of time.
   That includes the literature's factors, the house model's readings, and the four that replicated on the 24.
2. **The one replicating reading, volatility, is a risk-and-survivorship effect.** It is more return for more risk,
   72% of it from five names that survived to 2026. It cannot be expected forward, where some volatile names fail.
3. **What works is portfolio construction.**
   - Hold the whole broad set at equal weight.
   - Put a per-stock stop on each position (FIX10 or TRAIL15).
   - This raised the Sharpe in every one of the six stock-by-time cells, by 0.05-0.10 with TRAIL15 and 0.08-0.16 with
     FIX10, and gave up 0.7-0.9 points a year of return.
4. **The house model's upside to BASE is the best near-miss.** It has the highest Sharpe of the 13 (1.08 against 0.99)
   and t 3.15, but it fails half A after 2017 and weakens once volatility is controlled for. It is a hypothesis to
   track forward, not a rule.

## Limits and calls that could carry hindsight

- **Survivorship.** Every return here is flattered by it. The equal-weight benchmark removes it only from the
  comparisons, and it cannot be removed from a universe chosen in 2026.
- **The candidate list and directions.** The 24's four come from PATTERN_SEARCH_24.md, which was itself a search on
  24 of these 68 stocks; the rest come from the literature or the house model. The vol direction was the 24's
  finding, so half its evidence (the 24 inside A and B) is not independent.
- **Fixed settings.** The top third, the one-month hold, the 0.10% cost and cash at 0% were fixed in advance, not
  tuned. The stop rule and its order (TRAIL15 before FIX10) come from COMBO_RISK.md.
- **The post-hoc sections (P1-P3)** were added after reading the first run, are labelled, and change no verdict.
