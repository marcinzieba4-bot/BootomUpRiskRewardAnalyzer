# EPP distance, Ratio B and EPS growth together, on 68 stocks (HINDSIGHT)

Two earlier studies left hypotheses about these three readings. Each was found on a few stocks and never tested
elsewhere.
- **RATIO_EPP_FINDINGS.md** read three zones of the engine's own cuts as better or worse two-year entries, on eleven
  stocks: ACN, UNP, LOW, AAPL, AVGO, MSFT, NKE, PEP, SHW, WMT, XOM.

  | Zone | Rule | Result on the eleven |
  |---|---|---|
  | CUSHION | Ratio B < 0 (price below BEAR) | +16pp, lost money on 1% of dates |
  | SWEET SPOT | Ratio B 0-0.75 and EPP gap 0-40% | +6pp |
  | WARNING | above BULL and EPP gap > 100% | −12pp |

- **EPP_SHORT.md** found that a small EPP gap alone does not mark a structural loser. It asked for "a filter that
  recognises a business in decline", such as falling EPS. That filter was never tested.

**The test**
- The 57 tickers outside the eleven are out of sample for the zones. The EPS split is new everywhere.
- Every hypothesis, direction and rule was fixed in `epp_rb_eps.py`'s docstring before the first run.
- Post-hoc checks were added after reading the first run and are labelled. None of them changes a verdict.

This is a label, not an input. Nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). The script reads only. No new date was built.

    python3 staging/retrospective/epp_rb_eps.py            # the pre-declared tables (Parts 1-4)
    python3 staging/retrospective/epp_rb_eps.py posthoc    # the labelled post-hoc checks (P1-P4)

**How it is measured**
- **Rows:** each ticker's first as-of date of each month.
- **EPS state:** RISING if both the latest quarter and the last full year are above a year earlier, FALLING if both
  are below, MIXED otherwise. This is RATIO_B_EPS_24.md's filter.
- **Outcome:** the total return over the next 24 months, dividends reinvested.
- **vs own base:** the return minus that ticker's median 24-month return. It asks whether this was a better entry
  into the same stock, the RATIO_EPP measure.
- **vs EW:** the return minus equal weight of all 68 over the same window. Medians of single stocks sit below the
  equal-weight mean, because a few big winners lift the mean. So compare each group with the "every row" line:
  −10pp on the 57.
- **A zone replicates on the 57** only if:
  - the median vs own base has the declared sign overall, in both date halves and in both stock halves;
  - and more than half of the tickers agree.

## 1. The zones out of sample: only the cushion holds

Each cell is the 24-month median vs own base / vs EW / share of rows that lost money.

| Zone | the eleven | 57: all | 57: 2008-16 | 57: 2017-24 | A57 | B57 | Replicates |
|---|---|---|---|---|---|---|---|
| **CUSHION (Ratio B < 0)** | +16pp / −15pp / 1% | **+24pp / −4pp / 20%** | +14pp | +44pp | +36pp | +18pp | **yes** (27 of 34 tickers) |
| SWEET SPOT | +6pp / +4pp / 8% | +0pp / −13pp / 24% | +6pp | −6pp | −3pp | +2pp | no |
| WARNING | −12pp / +2pp / 20% | −9pp / −7pp / 21% | +3pp | −13pp | −12pp | −6pp | no (25 of 40 tickers down) |
| every row | +0pp / −3pp / 12% | +0pp / −10pp / 21% | | | | | |

The 57-column rows rest on 462 cushion rows (126 episodes), 1,765 sweet-spot rows and 814 warning rows.

- **Price below BEAR is a better entry, out of sample.** On stocks it was never seen on, it beat the same stock's
  typical 2-year return by 24 points. It was positive in every date half and stock half, and it was 6 points better
  than the typical row against equal weight.
- **But it is not protection.** On the 57, 20% of cushion entries lost money over 2 years, the same as any row
  (21%). The eleven's 1% did not carry over.
- **The sweet spot is no edge.** **The warning zone leans negative (−9pp)** but turned positive in 2008-2016, so it
  fails the rule.

## 2. EPS growth works the opposite way from the "decline filter" idea

Each cell is the 24-month median vs own base, on the 57 / on the eleven. Row counts on the 57 are in brackets.

| Zone | EPS RISING | EPS MIXED | EPS FALLING |
|---|---|---|---|
| Near the floor (EPP gap <= 40%) | +1pp / −2pp (2,648) | +6pp / +5pp (2,188) | +6pp / +9pp (644) |
| Cushion (Ratio B < 0) | +4pp / +9pp (186) | +32pp / +22pp (206) | +63pp / +25pp (24) |
| Sweet spot | −4pp / +2pp (740) | −0pp / +14pp (627) | +5pp / +8pp (146) |
| Warning | −6pp / −20pp (124) | −5pp / −7pp (406) | −13pp / −9pp (236) |

None of the declared EPS hypotheses replicates (H4: near the floor, RISING beats FALLING; H5: the same inside each
zone).

**The pattern runs the other way.** A low price with *falling or mixed* EPS was the better entry, and a low price with
*rising* EPS the weaker one. Only in the warning zone does falling EPS do worst, as expected: dear and declining.

**The whole map, all 68 stocks** (24 months: vs own base / vs EW / lost money, rows in brackets; descriptive, no test):

| EPP gap \ EPS | RISING | MIXED | FALLING |
|---|---|---|---|
| at or below the floor | +2pp / −11pp / 22% (1,189) | +11pp / −11pp / 17% (958) | **+21pp / +3pp / 13% (260)** |
| 0-40% | +1pp / −12pp / 20% (1,888) | +3pp / −11pp / 18% (1,532) | −2pp / −21pp / 29% (499) |
| 40-100% | −4pp / −8pp / 17% (1,806) | −1pp / −6pp / 18% (1,200) | −5pp / −10pp / 20% (423) |
| above 100% | −8pp / +1pp / 16% (647) | −6pp / −0pp / 19% (759) | **−11pp / −16pp / 27% (372)** |

- **Best cell:** price at or below the EPP floor while EPS is falling. It was the only near-floor cell to beat equal
  weight (+3pp against a typical −10pp), and only 13% of its entries lost money.
- **Worst cell:** price more than double the floor while EPS is falling, the lowest against its own base (−11pp).
- **The falling-EPS bonus needs a price already at the floor.** Just above the floor (0-40%), falling EPS was weak:
  −2pp against its own base, −21pp against equal weight (the worst of the grid) and 29% of entries lost money.

## 3. As portfolios, nothing beats equal weight

Every name meeting the condition, equal weight, monthly, 0.10% costs, against equal weight of the same stocks (the
robust_search.py rule). Each cell is the annual excess.

| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe book / EQUAL | NEW44: excess, t | Names a month |
|---|---|---|---|---|---|---|---|---|
| K1 EPP gap <= 40% and RISING | −3.1% | −9.1% | −5.7% | +0.1% | **−5.4%, −2.75** | 0.71 / 0.99 | −5.2%, −2.23 | 15.3 |
| K2 Ratio B < 0.75 and RISING | +2.6% | −6.1% | −4.6% | +5.5% | −2.2%, −1.02 | 0.81 / 0.99 | −2.1%, −0.80 | 12.2 |
| K3 RISING alone (control) | −0.9% | −4.7% | −5.5% | −0.1% | −2.9%, −2.03 | 0.90 / 0.99 | −3.1%, −1.92 | 27.8 |
| K4 EPP gap <= 40% alone (control) | −1.8% | +0.7% | −1.5% | +1.7% | −0.3%, −0.19 | 0.89 / 0.99 | +0.6%, +0.36 | 34.5 |

**POST-HOC (labelled; each book comes from reading this data):**

| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe book / EQUAL | NEW44: excess, t | Names | Vol vs universe |
|---|---|---|---|---|---|---|---|---|---|
| Q1 cushion, monthly | +5.5% | −3.3% | +0.5% | +10.5% | +2.5%, +0.44 | 0.60 / 0.99 | −0.2%, −0.03 | 2.8 | 1.17x |
| Q2 EPP gap <= 40%, EPS not rising | −1.7% | +6.2% | −1.4% | −1.1% | +1.4%, +0.58 | 0.85 / 0.99 | +2.9%, +1.07 | 16.0 | 1.00x |
| Q3 cushion, EPS not rising | +5.5% | +3.4% | +3.4% | +8.1% | +7.9%, +1.34 | 0.80 / 0.99 | +10.4%, +1.66 | 1.1 | 1.27x |
| Q4 at/below floor, EPS not rising | +2.0% | +3.3% | −4.4% | −1.4% | −5.8%, −1.10 | 0.37 / 0.99 | +3.6%, +0.59 | 5.7 | 1.11x |
| Q5 below BEAR in the last 12 months | +8.5% | +0.9% | +2.4% | +3.4% | +5.3%, +1.37 | 0.87 / 0.99 | +3.0%, +0.71 | 7.6 | 1.19x |
| Q5 below BEAR in the last 24 months | +9.1% | −0.6% | +7.4% | +8.4% | +4.9%, +1.42 | 0.90 / 0.99 | +4.1%, +1.13 | 11.2 | 1.17x |

- **"Cheap with rising EPS" is the one significant result, and it is negative.** K1 lagged equal weight by 5.4% a
  year (t −2.75), with the same sign on the 44 new stocks (t −2.23). It held lower-volatility names (0.92x) yet had
  a lower Sharpe, so its shortfall is not only a risk tilt.
- **The cushion earns more but not better.** Held 12 months from each dip below BEAR (Q5), it beat equal weight in
  all four cells by +5.3% a year. But t is 1.37, its Sharpe is lower (0.87 against 0.99), and its names are 19% more
  volatile. That is the extra-risk pattern of ROBUST_SEARCH.md, which survivorship flatters, not an edge per unit
  of risk.
- **Not a cyclical-only effect (P1).** Near the floor, rising EPS was about flat against the stock's own base for
  CYCLICAL and DURABLE businesses alike (+0pp, +1pp), while falling or mixed EPS was +5 to +7pp for both.

## 4. Where the stocks sit now (bought 2026-10-05)

| Zone | Stocks (EPS state) |
|---|---|
| CUSHION | ACN (n/a), ADBE (rising), AWK (n/a), CHTR (rising), HON (mixed) |
| SWEET SPOT | BKR (mixed), DOW (n/a), FANG (n/a), MSFT, OKE, SHW, SPGI and VMC (rising), PG (mixed) |
| WARNING | AAPL (rising), CAT (mixed), F (mixed), INTC (falling) |

## Conclusion (hindsight; a hypothesis, never an input)

1. **The cushion (price below BEAR) is the house reading that survived an out-of-sample test.** It was a better
   two-year entry into the same stock on 57 unseen tickers (+24pp, every half, 27 of 34 tickers). It is a timing
   tool for a stock already chosen, not protection: 1 in 5 entries still lost money. It is not a portfolio edge over
   equal weight either.
2. **Rising EPS is not confirmation at a low price; it is a mild warning.** Cheap names with rising trailing EPS
   lagged equal weight by about 5% a year, out of sample too. The best entries were at or below the EPP floor *while
   EPS was falling*: the market priced the trough, and the floor held. Just above the floor, falling EPS was among
   the weakest entries, so the floor itself has to be reached.
3. **The sweet spot and the warning zone do not replicate.** The warning leans negative and is worst when EPS is also
   falling (−11pp to −13pp).
4. **Nothing here beats equal weight with a per-stock stop** (ROBUST_SEARCH.md) as a portfolio. These readings help
   with *when* to buy a stock, not *which* stocks to hold.

## Limits and calls that could carry hindsight

- **Survivorship.** Every stock here survived to 2026. That flatters "buy the dip below BEAR" most of all, since the
  names that fell below BEAR and kept falling are missing.
- **Overlap.** Rows overlap: monthly rows, each with a 24-month outcome. The episode and ticker counts, not the row
  counts, are the evidence. The cushion's FALLING cell has only 24 rows.
- **The own base** is each ticker's median over its whole history, an outcome label used as in RATIO_EPP_FINDINGS.md.
- **Data gaps.** EPS states are missing where a ticker's facts lack a quarter's year-ago figure (shown as n/a).
- **The post-hoc books (Q1-Q5)** were built after seeing Part 2 and are leads to test forward, not findings.
