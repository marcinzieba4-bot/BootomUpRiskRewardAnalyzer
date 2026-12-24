# PANW 2023-2026: findings (HINDSIGHT)

Computed on 2026-12-24, after the models, the README section and the firewall result were committed. These are labels and hypotheses, **never inputs**: nothing here may change a rule, a
fact or a PANW model (CLAUDE.md, "Outcomes"). Tables by `python3 retro/generators/panw/findings_tables.py`; "vs SPY" is total return less SPY's over the same span. Completed closes only,
the last 2026-12-23.

174 dates: 70 are scored over two years (to 2024-12-20), 122 over one, 18 over three. The windows overlap, so they hold few independent events.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 39 | +86.5 | +68.2 | n/a | n/a | n/a | n/a | +98.0 | -26.9 | 0/0 |
| FAIR | 7 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -26.3 | 0/0 |
| RICH | 128 | +20.9 | +2.5 | +69.8 | +14.8 | +201.8 | +125.1 | +40.7 | -36.0 | 23/70 |
| 2023 H1 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0/0 |
| 2023 H2 | 19 | +44.1 | +11.7 | +63.9 | +10.9 | +201.8 | +125.1 | +52.8 | -30.5 | 5/19 |
| 2024 H1 | 26 | +22.2 | +13.1 | +19.6 | -20.6 | n/a | n/a | +26.1 | -36.0 | 18/26 |
| 2024 H2 | 26 | +11.2 | -5.0 | +104.9 | +66.8 | n/a | n/a | +33.5 | -36.0 | 0/25 |
| 2025 H1 | 26 | -1.2 | -22.9 | n/a | n/a | n/a | n/a | +82.5 | -36.0 | 0/0 |
| 2025 H2 | 26 | +85.2 | +67.5 | n/a | n/a | n/a | n/a | +98.2 | -36.0 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -26.3 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -26.3 | 0/0 |
| all | 174 | +24.9 | +7.8 | +69.8 | +14.8 | +201.8 | +125.1 | +51.9 | -35.9 | 23/70 |

2-year scenario landing by class: CHEAP None 39, FAIR None 7, RICH BASE 1, RICH BULL 14, RICH None 58, RICH XBULL 55

"None" in the landing line: the two-year window is still open.

**Reading it**
- **RICH was wrong on 47 of the 70 scored dates.** Every scored date is RICH, and 55 of them landed on the XBULL price.
- **The hits have one shape:** 18 of the 23 are in the first half of 2024, whose two-year windows end in the first half of 2026. The second half of 2024 has none (0 of 25).
- **No CHEAP or FAIR date is scored over two years.** The one-year view is early and favourable: the 18 CHEAP dates with a full year behind them all beat SPY, at a median of +86.5%.

## Across all years, 2023-2026 (HINDSIGHT)

`python3 retro/tools/all_years_summary.py PANW`; its `--check` compares these tables with the archive. 174 dates, 70 of them scored over two years (2023-08-22 to 2024-12-20).

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| RICH | 70 | 23 (33%) | 33% | +69.8% | +14.8 | 64% |
| All | 70 | 23 (33%) |  | +69.8% | +14.8 | 64% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2023 | 228.51-307.30 | 0/0/19 | +63.9% | +10.9 | 14 | 5 of 19 |
| 2024 | 186.78-405.90 | 0/0/51 | +79.5% | +39.8 | 33 | 18 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier ACCUMULATE | 1 | +63.9% | +13.1 | 100% |
| tier WATCHLIST | 8 | +74.2% | +14.8 | 88% |
| tier AVOID | 61 | +66.5% | +25.4 | 61% |
| price above the EPP floor | 70 | +69.8% | +14.8 | 64% |
| label holds in every robustness variant | 62 | +67.7% | +19.1 | 60% |
| label changes in some variant | 8 | +74.2% | +14.8 | 100% |
**What the years say**
- **23 of 70 calls were right (33%), the same as RICH on every date,** because RICH is what every scored date says. The series tests one label on one stock.
- **The price measures did not rank the dates:** P/E percentile +0.05, Ratio B +0.35, adjusted gap -0.40, each with the right sign in 2023 and the wrong one in 2024.
- **The proxy composite had the wrong sign** (-0.43).
- **Tiers did not help:** AVOID (61 dates) had a median of +66.5%.
- **The EPP floor was never tested:** no scored date had a price at or below it.
- **Robust labels did no better** (37% right against none of 8, all at positive returns).

**Hypotheses across the range** (never inputs)
1. RICH on the first profitable year of a fast grower says that GAAP profit has just begun, not that the price is high. Test it on other loss-to-profit listings.
2. The jump of the anchor on a Q4 release (2025-08-20) was followed by gains, over one year so far. Test whether a class change caused by the anchor alone behaves differently from one caused by the price.
3. A decade of start-up growth in rule T sets revenue bands that a mature grower fails for years. Test thresholds on the last five years elsewhere before using them anywhere.

**For the live position (hindsight, no rule):** the last date reads RICH, tier AVOID, at $487.45 with a gap of -1.33, under every encoding tested. RICH has a poor record here (33%), so it is weak evidence for
a sale. What the model does say is where the risk sits: the price is 305 times the FY2025 EPS and 193% above the EPP floor of $166, and BASE already carries 36-37% guided growth that includes CyberArk and
Chronosphere. The Q2 FY2027 release is the next point to re-read the call.
