# ASML retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 ASML weekly dates from 2008-01-04 to 2009-12-31 (ASML Holding N.V., Euronext Amsterdam, euros). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
The outcomes were computed on 2026-12-24, only after the point-in-time build with its controls and sensitivities (ea7e30c622) and the README section with the firewall result (370a6d5b9a) were committed and pushed. All 6-month, 1-, 2- and 3-year horizons
are complete. The 15%/yr hurdle is +32.2% over two years and +52.1% over three. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark, RICH should do neither. The benchmark is SPY in dollars, the stock is in euros.
Medians of an even count take the upper middle value. The tables come from `python3 retro/generators/asml/findings_tables.py 2008,2009`.

**Dividends in the labels are gross.** Yahoo lists those paid in 2008, 2010 and 2011 after 15% Dutch withholding tax. `retro_tool.py` (`MISSTATED_DIVIDENDS`) puts back the €0.25, €0.20 and €0.40 that the 20-F for 2011 (0001193125-12-058548) prints. All 105 dates were scored again on 2026-12-24
with that correction: two-year returns rose by 0.1 to 0.7 points and three-year returns by 0.2 to 0.9. No "call held" changed; 2009-08-07 now clears the two-year hurdle (+32.4%), and 2008-03-07 changed side against SPY over six months.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-24) | 52 | +57.3% | +21.5% to +148.9% | 41 | 52 | +41.8% | 52 |
| FY07E €1.27 (2008-01-04 to 2008-01-11) | 2 | +25.2% | +24.6% to +25.2% | 0 | 2 | -7.4% | 2 |
| FY08E €1.47 (2008-01-17 to 2008-01-25) | 2 | +31.0% | +21.5% to +31.0% | 0 | 2 | -3.5% | 2 |
| FY08E €1.44 (2008-02-01 to 2008-12-24) | 48 | +60.4% | +22.3% to +148.9% | 41 | 48 | +43.5% | 48 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-11) | 2 | +25.2% | +24.6% to +25.2% | 0 | 2 | -7.4% | 2 |
| latest print Q4 FY07 (2008-01-17 to 2008-04-11) | 13 | +45.5% | +21.5% to +77.6% | 10 | 13 | +14.1% | 13 |
| latest print Q1 FY08 (2008-04-17 to 2008-07-11) | 13 | +39.2% | +22.3% to +69.9% | 8 | 13 | +15.4% | 13 |
| latest print Q2 FY08 (2008-07-17 to 2008-10-10) | 13 | +54.9% | +27.7% to +96.6% | 12 | 13 | +54.4% | 13 |
| latest print Q3 FY08 (2008-10-16 to 2008-12-24) | 11 | +121.6% | +77.3% to +148.9% | 11 | 11 | +97.3% | 11 |

- **CHEAP held on all 52 dates against SPY, and 41 cleared the hurdle.** The 11 that did not are 2008-01-04 to 02-01, 2008-05-02 to 05-30 and 2008-08-29: entries at €16-20. SPY's own two-year return from the CHEAP dates was -18.7% to +56.9%.
- **It was no call on timing.** Entries of the first half sat through a fall of 36-46% to €10.68 on 2008-11-21, while the model said CHEAP and BUY throughout.
- Over three years all 52 beat SPY and 43 cleared the hurdle (+43.9% to +192.4%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-01-09) | 2 | +129.5% | +124.7% to +129.5% | 2 | 2 | +91.2% | 2 |
| class RICH, legacy tier WATCHLIST (2009-01-16 to 2009-04-03) | 10 | +137.0% | +127.0% to +161.0% | 10 | 10 | +95.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-02-20 to 2009-03-06) | 2 | +187.3% | +173.9% to +187.3% | 2 | 2 | +120.2% | 0 |
| class RICH, legacy tier AVOID (2009-04-09 to 2009-12-31) | 39 | +48.6% | +23.4% to +105.0% | 35 | 39 | +44.2% | 0 |
| FY08E €1.44 (2009-01-02 to 2009-01-09) | 2 | +129.5% | +124.7% to +129.5% | 2 | 2 | +91.2% | 2 |
| FY09E €0.74 (2009-01-16 to 2009-12-31) | 51 | +68.3% | +23.4% to +187.3% | 47 | 51 | +66.3% | 0 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-09) | 2 | +129.5% | +124.7% to +129.5% | 2 | 2 | +91.2% | 2 |
| latest print Q4 FY08 (2009-01-16 to 2009-04-09) | 13 | +137.0% | +105.0% to +187.3% | 13 | 13 | +95.9% | 0 |
| latest print Q1 FY09 (2009-04-16 to 2009-07-10) | 13 | +83.5% | +65.5% to +101.3% | 13 | 13 | +75.2% | 0 |
| latest print Q2 FY09 (2009-07-16 to 2009-10-09) | 13 | +34.5% | +23.4% to +54.7% | 9 | 13 | +38.5% | 0 |
| latest print Q3 FY09 (2009-10-15 to 2009-12-31) | 12 | +44.2% | +33.0% to +68.3% | 12 | 12 | +34.0% | 0 |

- **RICH failed on all 51 dates.** Every one beat SPY over two years, 47 cleared the hurdle and all 51 cleared it over three years (+96.3% to +202.8%).
- **The switch came at the worst moment.** On 2009-01-16 FY2008's €0.74 replaced €1.44, and the class went from CHEAP to RICH at €12.40, 16% above the cycle low. The twelve RICH dates to 2009-04-03 then returned +127% to +187%, the best of the series.
  On 2009-03-06, at €11.50, the label was RICH and the two-year return +187%.
- **A trough anchor reads a low price as a high multiple.** The model prices 2009 on FY2008's earnings, which hold the restructuring charges, and lets BEAR repeat that year's fall. It cannot see that earnings are near a low. This is the cost of the rule for a cyclical company; the
  sensitivities, made before the outcomes, show it: with FY2008 left out 40 of the 51 dates would have been CHEAP.

## Hypotheses to test on other tickers and periods (never rules here)

- For a cyclical company, a change from CHEAP to RICH that comes from a new, lower EPS while the price barely moves says little about value. The change of the anchor and the change of the price should be read apart.
- A RICH label at a P/E near its median (16-19x here, percentiles 33-50) was the weakest label of the series: it came from the growth inputs, not from the multiple.
- Orders turned before the label did: net bookings rose from €127M (Q4 2008) to €207M, €394M and €777M during 2009, while the class stayed RICH. The model shows these figures and does not score them.
- Within each year the entry price ranked the two-year returns best (Spearman -0.92 in 2008, -0.91 in 2009). The adjusted gap had the right sign (+0.76, +0.69) but not across the two years together (+0.25), as the anchor changed between them; the proxy composite says nothing (0.00, +0.13).
- One stock and one cycle: 105 overlapping weekly dates are about two independent two-year observations, not 105.
