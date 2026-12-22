# CEG 2024-2026: findings (HINDSIGHT)

**Everything below is hindsight.** It reads `outcome.json` (returns after each as-of date), which no model, builder, fact sheet or rule
may read. These are hypotheses for the live model, to be tested on other tickers and periods; nothing here feeds the CEG archive or any
other ticker's (CLAUDE.md, "Tickers are separate"; retro/README.md, "The one rule"). Written after the build, the validation outputs, the
README section and the firewall result were committed and pushed (commit 06b2b8e93b), by `retro/generators/ceg/findings_tables.py`
(`python3 retro/generators/ceg/findings_tables.py 2024,2025,2026`).

Coverage: 146 built dates (2024-02-28 to 2026-12-11). Outcomes run to the last close in Yahoo's cache (2026-12-15): 42 dates (2024-02-28 to
2024-12-13) have a two-year horizon, 92 more a one-year horizon only, and the latest ones none; no date has a three-year horizon.

## Two-year results, 2024 (42 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-02-28 to 2024-12-13) | 42 | +33.9% | -8.7% to +94.8% | 22 | 17 | +56.9% | 20 |
| latest print Q4 2023 (2024-02-28 to 2024-05-03) | 10 | +65.4% | +42.9% to +94.8% | 10 | 10 | +75.2% | 0 |
| latest print Q1 2024 (2024-05-10 to 2024-08-02) | 13 | +30.3% | +14.7% to +59.1% | 6 | 2 | +50.4% | 7 |
| latest print Q2 2024 (2024-08-07 to 2024-11-01) | 13 | +13.2% | -8.7% to +74.5% | 6 | 5 | +20.2% | 7 |
| latest print Q3 2024 (2024-11-05 to 2024-12-13) | 6 | -0.9% | -5.9% to +26.2% | 0 | 0 | +18.4% | 6 |

Every 2024 date was RICH and AVOID on FY23's $5.01 (33-57x against a window median of 19-24x). Over two years the stock still returned a
median +33.9%; 22 of 42 dates cleared the 15%/yr hurdle and 17 beat SPY. The RICH call held (a two-year return under the hurdle) on 20 of
42, all from mid-May 2024 on; the 10 dates before the Q1 2024 print, priced at 33-39x, returned +43% to +95%. Scenario landing: XBULL 37,
BULL 3, BEAR 2 (the two BEAR landings are the first two dates). The maximum drawdown inside every 2024 window was -50.8%.

## One-year results by class (every date with a one-year horizon)

| Year | Class | Dates | Median 1-yr total return | Beat SPY |
|---|---|---|---|---|
| 2024 | RICH | 44 | +43.6% | 43 |
| 2025 | CHEAP | 9 | +41.3% | 8 |
| 2025 | FAIR | 27 | -14.2% | 1 |
| 2025 | RICH | 14 | -16.4% | 1 |

## Hypotheses (for the live model; never inputs here)

- **A multiple on a GAAP year depressed by marks is not a valuation.** In 2024 the P/E was on FY2023's GAAP $5.01, which carried the
  unrealized hedge losses and trust results the company's adjusted operating earnings ($6.28) remove; the frozen rule read 33-57x and called
  every date RICH, while FY2024's GAAP EPS printed at $11.89. The adjusted reading (the sensitivity of the README section) moves 71 classes,
  but only from 2025-02-19: for 2024 no adjusted per-share year existed yet, so the call could not have been different on a filed figure.
  Worth testing on other generators and insurers whose GAAP EPS carries large recurring marks.
- **A one- or two-year P/E window gives a tiny reference.** CEG's window ran from 2023-01-01 (the first year with positive EPS) and held
  1.2 to 3.9 years of days, all of them in a re-rating; the medians it produced (19-24x) were not a history but the start of one.
- **The 2025 CHEAP dates did best and the RICH and FAIR ones worst** (one-year medians +41.3% against -14% to -16%), the reverse of 2024's
  pattern, on few dates. Too few and too correlated (one stock, one year) to be a finding about the method.
- **The profile drifted:** today's profile files Constellation CYCLICAL; every built date was DURABLE on the 10-Ks' own words (no 10-K
  uses "cyclical"). A label only; it changes no class.
