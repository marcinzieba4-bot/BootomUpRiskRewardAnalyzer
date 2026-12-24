# ABNB 2023-2026: findings (HINDSIGHT)

Computed on 2026-12-23, after the models, the README section and the firewall result were committed. These are labels and hypotheses,
**never inputs**: nothing here may change a rule, a fact or an ABNB model (CLAUDE.md, "Outcomes"). Tables by
`python3 retro/generators/abnb/findings_tables.py`; "vs SPY" is total return less SPY's over the same span. Completed closes only: that
day's unfinished bar was dropped before scoring, and Yahoo gives no close for 2026-12-22.

201 dates: 97 are scored over two years (to 2024-12-20), 149 over one, 44 over three. The windows overlap, so they hold few independent events.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 116 | +13.1 | -11.6 | +18.1 | -25.5 | +16.5 | -59.5 | +22.1 | -21.5 | 10/32 |
| FAIR | 14 | +3.5 | -26.6 | +1.9 | -50.2 | +33.4 | -51.9 | +4.3 | -37.2 | 2/13 |
| RICH | 71 | -8.6 | -28.7 | -8.2 | -50.5 | +14.3 | -61.5 | -11.1 | -34.8 | 50/52 |
| 2023 H1 | 20 | +32.9 | +3.5 | +8.6 | -35.5 | +11.8 | -62.4 | +13.4 | -37.2 | 3/20 |
| 2023 H2 | 26 | -1.4 | -30.1 | -4.9 | -57.2 | +32.7 | -43.6 | -1.8 | -37.2 | 15/26 |
| 2024 H1 | 26 | -12.1 | -29.3 | -10.6 | -52.5 | n/a | n/a | -14.1 | -36.1 | 26/26 |
| 2024 H2 | 26 | -4.2 | -20.9 | +27.8 | +5.7 | n/a | n/a | +7.6 | -34.5 | 18/25 |
| 2025 H1 | 26 | +2.3 | -18.7 | n/a | n/a | n/a | n/a | +22.8 | -21.5 | 0/0 |
| 2025 H2 | 26 | +38.9 | +21.9 | n/a | n/a | n/a | n/a | +41.3 | -21.5 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -21.5 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -10.5 | 0/0 |
| all | 201 | +2.4 | -18.9 | -0.1 | -45.5 | +17.3 | -59.5 | +11.4 | -32.8 | 62/97 |

2-year scenario landing by class: CHEAP BASE 16, CHEAP BEAR 10, CHEAP BULL 6, CHEAP None 84, FAIR BASE 7, FAIR BEAR 6, FAIR None 1, RICH BASE 32, RICH BEAR 19, RICH BULL 1, RICH None 19

"None" in the landing line: the two-year window is still open.

**Reading it**
- **RICH was right on 50 of 52 dates.** The 34-week run from 2023-12-01 to 2024-07-19 was followed mostly by lower prices and a wide gap to SPY.
- **CHEAP was right on 10 of 32,** all between 2024-08-08 and 2024-12-20. The 17 CHEAP dates of 2023 were all wrong against SPY, though most ended above their price.
- **The CHEAP run of 2025 is not scored yet.** Over one year, its dates split: the first half's median is +2.3%, the second half's +38.9%.

## Across all years, 2023-2026 (HINDSIGHT)

`python3 retro/tools/all_years_summary.py ABNB`; its `--check` compares these tables with the archive. 201 dates, 97 of them scored over two years (2023-02-16 to 2024-12-20).

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 32 | 10 (31%) | 13% | +18.1% | -25.5 | 31% |
| FAIR | 13 | 2 (15%) | 15% | +1.9% | -50.2 | 8% |
| RICH | 52 | 50 (96%) | 87% | -8.2% | -50.5 | 4% |
| All | 97 | 62 (64%) |  | -0.1% | -45.5 | 13% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2023 | 106.81-153.33 | 17/11/18 | +0.3% | -47.3 | 0 | 18 of 46 |
| 2024 | 114.28-167.86 | 15/2/34 | -1.4% | -40.7 | 10 | 44 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 52 | +15.0% | -30.5 | 25% |
| tier ACCUMULATE | 20 | -4.9% | -49.2 | 0% |
| tier WATCHLIST | 21 | -13.3% | -53.8 | 0% |
| tier AVOID | 4 | -9.1% | -50.2 | 0% |
| price above the EPP floor | 97 | -0.1% | -45.5 | 13% |
| CHEAP on the highest EPS of the history | 32 | +18.1% | -25.5 | 31% |
| label holds in every robustness variant | 29 | -2.8% | -49.3 | 21% |
| label changes in some variant | 68 | +0.3% | -45.0 | 10% |

**What the years say**
- **62 of 97 calls were right (64%),** but RICH on every date would have been right 84 times (87%). The stock lagged SPY on 84 of 97 dates, at a median of 45.5 points.
- **Each label beat or matched the same call on every date:** RICH 96% against 87%, CHEAP 31% against 13%, FAIR 15% against 15%.
- **The price measures ranked the dates well** in both scored years: P/E percentile -0.80, Ratio B -0.72, adjusted gap +0.70. The entry price alone did almost as well (-0.69).
- **The signals did not help:** the proxy composite had the wrong sign (-0.39) in both years. Its bands come from the start-up and pandemic years and hardly move.
- **Tiers ranked in part:** BUY had a median of +15.0%, the other three were negative; AVOID (4 dates) was not worse than WATCHLIST.
- **The EPP floor was never tested:** no scored date had a price at or below it.
- **Robust labels did no better** (66% right against 63%).
- **This is one stock over two scored years,** with overlapping windows and one long sideways range: a handful of independent events, not 97.

**Hypotheses across the range** (never inputs)
1. In a short history the stock's own P/E percentile carries most of the result. Test it on other recent listings.
2. RICH on an anchor two years old still worked, although the company earned more than the anchor said. Test whether that holds where the stock did not lag.
3. Rule T over a shock leaves bands too wide to score. Test thresholds without shock years on tickers with a longer history before using them anywhere.

**For the live position (hindsight, no rule):** the last date reads RICH, tier WATCHLIST, at $184.37 with a gap of -1.05. RICH has the better record here, but almost
every scored date fell in a period when the stock lagged SPY. The anchor is also stale: nine months of 2026 already earned $4.77 a share against the $4.03 in use, so the Q4 2026 letter
should lower the P/E at one stroke. That letter is the next point to re-read the call.
