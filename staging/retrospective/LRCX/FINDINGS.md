# LRCX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 LRCX weekly dates from 2008-01-04 to 2009-12-31 (Lam Research Corporation, Nasdaq: LRCX). They are **labels and hypotheses**: never feed them back into the method or
the fact sheet. The batch was scored only after its point-in-time build (825daa9b4b), controls and sensitivities (8d4b87a8a4) and README section with the firewall result (417954eaf0) were committed and pushed; the
outcomes were computed on 2026-12-24. Every date has its 6-month, 1-, 2- and 3-year horizons. Lam paid no dividend in any of them, so total returns are price returns. The 15%/yr hurdle is +32.2% over two years and
+52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). Medians of an even count take the upper middle value. The tables come from
`python3 retro/generators/lrcx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +8.4% | -17.4% to +161.0% | 14 | 47 | -4.1% | 47 |
| FY07E $2.34 (2008-01-04 to 2008-03-28) | 13 | -11.1% | -17.4% to +9.2% | 0 | 9 | -23.2% | 9 |
| FY08E $4.85 (2008-04-04 to 2008-07-25) | 17 | +0.6% | -14.3% to +35.1% | 1 | 16 | -11.0% | 16 |
| FY09E $3.47 (2008-07-31 to 2008-12-26) | 22 | +95.8% | -2.2% to +161.0% | 13 | 22 | +71.4% | 22 |
| latest print Q1 FY08 (2008-01-04 to 2008-01-18) | 3 | -0.3% | -11.5% to +9.2% | 0 | 2 | -28.2% | 2 |
| latest print Q2 FY08 (2008-01-25 to 2008-04-18) | 13 | -11.1% | -17.4% to -3.3% | 0 | 9 | -21.8% | 9 |
| latest print Q3 FY08 (2008-04-25 to 2008-07-25) | 14 | +6.3% | -8.9% to +35.1% | 1 | 14 | -6.2% | 14 |
| latest print Q4 FY08 (2008-07-31 to 2008-10-17) | 12 | +17.3% | -2.2% to +95.8% | 3 | 12 | +15.6% | 12 |
| latest print Q1 FY09 (2008-10-24 to 2008-12-26) | 10 | +135.0% | +104.8% to +161.0% | 10 | 10 | +94.0% | 10 |

- **CHEAP held on 47 of 52 dates, mostly by falling less far behind than the market.** Only 14 cleared the hurdle: 2008-07-25 and the 13 from 2008-10-03. SPY's own two-year return from these dates was -18.7% to +56.9%. The five
  misses are 2008-01-18, 02-29, 03-07, 03-14 and 04-04 ($38-44).
- **The class did not see the fall coming.** Every entry to 2008-09-19 sat through a drawdown of 55-66% (the low is $15.00 on 2008-11-19), while the model said CHEAP and BUY, robust 8 of 8, throughout.
- **The higher the anchor, the emptier the discount.** On FY07's $4.85 the price read as 6.5-9.0 times earnings and sat under the EPP floor on 16 of 17 dates; the median two-year return was +0.6%. FY2008 brought $3.47 and FY2009 a loss.
- **Within the year the price ranked the outcomes:** the entry price ranks the two-year return at Spearman -0.90 and the average price of months 12-24 at -0.94; the EPP gap at -0.77 and -0.71. Ratio B (-0.12) and the adjusted gap (+0.23) say little,
  and the proxy composite has the wrong sign (-0.63), since it fell with the quarters while entries got cheaper.
- Over three years all 52 dates beat SPY and 12 cleared the hurdle (-6.4% to +147.6%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +68.1% | -5.6% to +202.1% | 32 | 40 | +65.7% | 42 |
| FY09E $3.47 (2009-01-02 to 2009-07-24) | 30 | +100.9% | +38.2% to +202.1% | 30 | 28 | +83.9% | 30 |
| FY10E $3.47 (2009-07-31 to 2009-12-31) | 23 | +16.7% | -5.6% to +36.0% | 2 | 12 | +36.1% | 12 |
| latest print Q1 FY09 (2009-01-02 to 2009-01-23) | 4 | +134.9% | +100.9% to +137.7% | 4 | 4 | +83.9% | 4 |
| latest print Q2 FY09 (2009-01-30 to 2009-04-17) | 12 | +141.5% | +86.6% to +202.1% | 12 | 12 | +91.6% | 12 |
| latest print Q3 FY09 (2009-04-24 to 2009-07-24) | 14 | +75.5% | +38.2% to +94.6% | 14 | 12 | +78.5% | 14 |
| latest print Q4 FY09 (2009-07-31 to 2009-10-16) | 12 | +19.1% | +7.0% to +36.0% | 2 | 8 | +48.1% | 8 |
| latest print Q1 FY10 (2009-10-23 to 2009-12-31) | 11 | +11.8% | -5.6% to +31.4% | 0 | 4 | +28.2% | 4 |

- **CHEAP held on 42 of 53 dates.** All 30 entries to 2009-07-24 cleared the hurdle (+38.2% to +202.1%). Of the 23 after, two cleared it (2009-07-31 and 08-14) and 12 beat SPY. The 11 misses are 2009-09-04 to 09-25, 2009-10-23 and 2009-11-27 to 12-31
  ($32-39).
- **The best returns came with the worst quarters.** The entries on the December 2008 quarter (revenue -53.6%, a loss) have a median of +141.5%; those on the September 2009 quarter, the first back in profit, +11.8%.
- **The price ranked them again:** Spearman -0.95 on the two-year return and -0.98 on the months 12-24 average; the EPP gap the same, on one constant anchor; Ratio B -0.89. The adjusted gap (+0.20) and the proxy composite (-0.35, wrong sign) do not.
- Over three years 22 of 53 cleared the hurdle but only 13 beat SPY (-11.2% to +114.3%).

## Across 2008-2009

- **One class for two years, two outcomes.** CHEAP and BUY on all 105 dates; the call held on 89, but the hurdle was cleared on 46. Two-year returns ran from -17.4% to +202.1%, and the entry price alone ranks them at -0.96.
- **BULL never came near.** The BULL price rests on growth from FY2004's trough. No two-year price reached more than 0.38 times it; prices landed nearest BEAR on 73 dates and BASE on 32. Ratio B near zero was a statement about that trough.
- **The variants that turned RICH were no better guide.** The 22 dates on which one robustness variant read RICH (2009-04-24 to 07-24 and 08-28 to 10-16) include 14 that all cleared the hurdle.
- **The first 13 dates, on FY06's old $2.34,** returned -17.4% to +9.2%; 9 beat SPY. The later, higher anchor of April to July 2008 did little better.
- Hypotheses only, to test on other tickers and periods and never to fold into LRCX's method or fact sheet: (1) for a cyclical supplier, a low multiple of peak earnings under the floor is weak evidence before the downturn's first loss quarters;
  (2) a history that starts in a trough year gives a BULL growth rate that turns Ratio B, and with it the tier, into a constant; (3) once anchor and window stand still, only price-driven measures rank the outcomes.
