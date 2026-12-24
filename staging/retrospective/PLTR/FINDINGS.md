# PLTR 2024-2026: findings (HINDSIGHT)

Computed on 2026-12-24, after the models, the README section and the firewall result were committed. These are labels and hypotheses, **never inputs**: nothing here may change a rule, a
fact or a PLTR model (CLAUDE.md, "Outcomes"). Tables by `python3 retro/generators/pltr/findings_tables.py`; "vs SPY" is total return less SPY's over the same span. Completed closes only,
the last 2026-12-23.

150 dates: 46 are scored over two years (to 2024-12-20), 98 over one, none over three. The windows overlap, so the scored dates hold about one independent event: the rise of 2024 and 2025.

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 1 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -31.4 | 0/0 |
| FAIR | 57 | -2.0 | -8.0 | n/a | n/a | n/a | n/a | +6.5 | -33.2 | 0/0 |
| RICH | 92 | +139.3 | +123.9 | +440.7 | +399.4 | n/a | n/a | +111.4 | -48.2 | 0/46 |
| 2024 H1 | 21 | +387.6 | +364.1 | +515.8 | +473.4 | n/a | n/a | +573.8 | -40.6 | 0/21 |
| 2024 H2 | 26 | +379.9 | +360.4 | +363.2 | +325.1 | n/a | n/a | +308.4 | -48.2 | 0/25 |
| 2025 H1 | 26 | +39.0 | +16.6 | n/a | n/a | n/a | n/a | +63.5 | -48.2 | 0/0 |
| 2025 H2 | 26 | -2.1 | -13.2 | n/a | n/a | n/a | n/a | +6.0 | -48.2 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -33.2 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -31.4 | 0/0 |
| all | 150 | +126.4 | +110.7 | +440.7 | +399.4 | n/a | n/a | +99.0 | -44.8 | 0/46 |

2-year scenario landing by class: CHEAP None 1, FAIR None 57, RICH None 46, RICH XBULL 46

"None" in the landing line: the two-year window is still open.

**Reading it**
- **RICH was wrong on all 46 scored dates.** Every one landed on the XBULL price, with a median two-year return of +440.7%.
- **The reason is in the anchor.** The models of 2024 held EPS at $0.09 with growth capped at the guide (16-27%). The company then earned $0.19 and $0.63.
- **FAIR is not scored over two years.** Over one year its six dates have a median of -2.0%, and none beat SPY.
- **From 2025 the tier was the worse guide,** on one year: ACCUMULATE beside RICH (24 dates) returned a median of +6.7%, AVOID beside RICH (11 dates) +77.7%.

## Across all years, 2024-2026 (HINDSIGHT)

`python3 retro/tools/all_years_summary.py PLTR`; its `--check` compares these tables with the archive. 150 dates, 46 of them scored over two years (2024-02-07 to 2024-12-20).

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| RICH | 46 | 0 (0%) | 0% | +440.7% | +399.4 | 100% |
| All | 46 | 0 (0%) |  | +440.7% | +399.4 | 100% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2024 | 20.47-80.55 | 0/0/46 | +440.7% | +399.4 | 46 | 0 of 46 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier AVOID | 46 | +440.7% | +399.4 | 100% |
| price above the EPP floor | 46 | +440.7% | +399.4 | 100% |
| label holds in every robustness variant | 40 | +406.1% | +365.9 | 100% |
| label changes in some variant | 6 | +552.5% | +504.8 | 100% |

**What the years say**
- **0 of 46 calls were right,** and RICH is what every scored date says. The series tests one label on one stock in one bull run.
- **Within 2024 the price measures ranked the dates the right way:** P/E percentile -0.77, Ratio B -0.52, adjusted gap +0.82. A lower price earlier in one long rise does that by itself.
- **The EPP floor was never tested:** no date has a price at or below it.
- **Robust labels did no better:** 40 dates held in every variant and all 40 were wrong.

**Hypotheses across the range** (never inputs)
1. A RICH call on the first profitable year of a company whose sales growth is speeding up says that profit has just begun, not that the price is high. Test it on other loss-to-profit listings.
2. The next-quarter guide lagged: each quarter's revenue beat the range given for it. Test whether BASE on a guide understates growth when guides are beaten repeatedly.
3. A slope between the first profitable years turns the tier to BUY at any price. Test whether tiers from histories of two or three years are worth anything.

**For the live position (hindsight, no rule):** the last date reads FAIR, tier BUY, at $204.26. Neither word has a scored record here, so this is not evidence for a purchase. The BUY needs EPS to grow 165% a year for two
years. The useful output is the risk: 324 times FY2025's EPS, 249% above the EPP floor of $59, a fall of up to 48% inside earlier windows, and a class that turns RICH if the signals fall to their BEAR values. On the first
nine months' $1.19 the multiple is already lower than printed. The Q4 2026 release resets the anchor to FY2026's EPS, and is the next point to re-read the call.
