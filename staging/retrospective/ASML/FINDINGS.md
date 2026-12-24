# ASML retrospective findings (hindsight)

The dates of 2010-2013, of 2014-2017, of 2018-2021 and of 2022-2026 have their own parts below, and the last part looks across all years. This part: patterns seen in `outcome.json` for the 105 ASML weekly dates from 2008-01-04 to 2009-12-31 (ASML Holding N.V., Euronext Amsterdam, euros). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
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

## Hypotheses to test on other tickers and periods (never rules here), from 2008-2009

- For a cyclical company, a change from CHEAP to RICH that comes from a new, lower EPS while the price barely moves says little about value. The change of the anchor and the change of the price should be read apart.
- A RICH label at a P/E near its median (16-19x here, percentiles 33-50) was the weakest label of the series: it came from the growth inputs, not from the multiple.
- Orders turned before the label did: net bookings rose from €127M (Q4 2008) to €207M, €394M and €777M during 2009, while the class stayed RICH. The model shows these figures and does not score them.
- Within each year the entry price ranked the two-year returns best (Spearman -0.92 in 2008, -0.91 in 2009). The adjusted gap had the right sign (+0.77, +0.69) but not across the two years together (+0.25), as the anchor changed between them; the proxy composite says nothing (0.00, +0.13).
- One stock and one cycle: 105 overlapping weekly dates are about two independent two-year observations, not 105.

# 2010-2013 (hindsight)

209 weekly dates, 2010-01-08 to 2013-12-31. The outcomes were computed on 2026-12-24, only after the build (78458d915c) and the README part with the firewall result (bc2a39d435) were committed and pushed. All horizons are complete. The tables come from
`python3 retro/generators/asml/findings_tables.py 2010,2011,2012,2013`.

**The exchange of November 2012 is in the labels.** The returns count the €9.18 repaid as a payment and put later prices on the share basis of the as-of date. Example: €44.60 on 2012-11-23 became €65.61 plus €10.06 of payments two years later, +69.7%.

| Class | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 113 | +79.2% | +25.0% to +171.2% | 111 | 105 | 111 |
| FAIR | 55 | +57.6% | +15.7% to +100.2% | 44 | 54 | 13 |
| RICH | 41 | +62.4% | +6.3% to +96.4% | 31 | 34 | 7 |

- **Every date made money over two years, whatever its label:** 186 of 209 cleared the hurdle and 193 beat SPY. SPY itself returned +14.6% to +60.6%.
- **CHEAP did best, but FAIR and RICH were not told apart:** the median of RICH is above that of FAIR.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2010-01-08 to 2010-01-15) | 2 | +44.9% | +40.4% to +44.9% | 2 | 2 | +23.3% | 0 |
| class FAIR, legacy tier BUY (2010-01-21 to 2010-12-30) | 41 | +62.0% | +39.7% to +100.2% | 41 | 41 | +31.3% | 1 |
| class CHEAP, legacy tier BUY (2010-08-13 to 2010-10-08) | 9 | +113.7% | +92.6% to +133.4% | 9 | 9 | +68.4% | 9 |
| FY09E €0.74 (2010-01-08 to 2010-01-15) | 2 | +44.9% | +40.4% to +44.9% | 2 | 2 | +23.3% | 0 |
| FY10E €0.74 (2010-01-21 to 2010-12-30) | 50 | +68.0% | +39.7% to +133.4% | 50 | 50 | +34.4% | 10 |
| latest print Q3 FY09 (2010-01-08 to 2010-01-15) | 2 | +44.9% | +40.4% to +44.9% | 2 | 2 | +23.3% | 0 |
| latest print Q4 FY09 (2010-01-21 to 2010-04-09) | 12 | +45.3% | +39.8% to +56.2% | 12 | 12 | +18.9% | 1 |
| latest print Q1 FY10 (2010-04-15 to 2010-07-09) | 13 | +61.8% | +39.7% to +89.4% | 13 | 13 | +27.5% | 0 |
| latest print Q2 FY10 (2010-07-15 to 2010-10-08) | 13 | +104.7% | +74.7% to +133.4% | 13 | 13 | +64.8% | 9 |
| latest print Q3 FY10 (2010-10-14 to 2010-12-30) | 12 | +78.2% | +61.7% to +87.7% | 12 | 12 | +54.7% | 0 |

- All 52 cleared the hurdle over two and three years. The nine CHEAP dates of August to October 2010 were the best entries of the year (€20-22): the price alone moved the class there.
- FAIR means within 15 points of SPY, and 40 of the 41 FAIR dates did better than that. The model held €0.74 for 2010; the year earned €2.33.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2011-01-07 to 2011-01-14) | 2 | +70.3% | +58.0% to +70.3% | 2 | 2 | +40.9% | 0 |
| class CHEAP, legacy tier BUY (2011-01-20 to 2011-12-30) | 50 | +111.7% | +57.9% to +171.2% | 50 | 50 | +56.0% | 50 |
| FY10E €0.74 (2011-01-07 to 2011-01-14) | 2 | +70.3% | +58.0% to +70.3% | 2 | 2 | +40.9% | 0 |
| FY11E €2.33 (2011-01-20 to 2011-12-30) | 50 | +111.7% | +57.9% to +171.2% | 50 | 50 | +56.0% | 50 |
| latest print Q3 FY10 (2011-01-07 to 2011-01-14) | 2 | +70.3% | +58.0% to +70.3% | 2 | 2 | +40.9% | 0 |
| latest print Q4 FY10 (2011-01-20 to 2011-04-08) | 12 | +66.8% | +57.9% to +80.2% | 12 | 12 | +30.2% | 12 |
| latest print Q1 FY11 (2011-04-14 to 2011-07-08) | 13 | +118.0% | +83.5% to +126.4% | 13 | 13 | +57.1% | 13 |
| latest print Q2 FY11 (2011-07-14 to 2011-10-07) | 13 | +150.7% | +139.0% to +171.2% | 13 | 13 | +73.4% | 13 |
| latest print Q3 FY11 (2011-10-13 to 2011-12-30) | 12 | +106.7% | +92.0% to +130.4% | 12 | 12 | +55.9% | 12 |

- CHEAP held on all 50 dates. The best entries (+139% to +171%) followed the release of July 2011, which guided orders to at most €500 million.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 52 | +62.9% | +25.0% to +89.7% | 50 | 44 | +32.1% | 50 |
| FY11E €2.33 (2012-01-06 to 2012-01-13) | 2 | +89.7% | +88.2% to +89.7% | 2 | 2 | +49.2% | 2 |
| FY12E €3.42 (2012-01-19 to 2012-12-28) | 50 | +62.3% | +25.0% to +88.8% | 48 | 42 | +31.7% | 48 |
| latest print Q3 FY11 (2012-01-06 to 2012-01-13) | 2 | +89.7% | +88.2% to +89.7% | 2 | 2 | +49.2% | 2 |
| latest print Q4 FY11 (2012-01-19 to 2012-04-13) | 13 | +70.9% | +58.5% to +82.3% | 13 | 13 | +39.4% | 13 |
| latest print Q1 FY12 (2012-04-19 to 2012-07-13) | 13 | +55.3% | +44.7% to +62.9% | 13 | 12 | +31.7% | 13 |
| latest print Q2 FY12 (2012-07-19 to 2012-10-12) | 13 | +46.8% | +25.0% to +70.0% | 11 | 6 | +13.4% | 11 |
| latest print Q3 FY12 (2012-10-18 to 2012-12-28) | 11 | +71.1% | +60.3% to +88.8% | 11 | 11 | +30.9% | 11 |

- CHEAP held on 50 of 52. The two misses, 2012-07-19 and 07-27 at €45-47, followed the jump on the co-investment program, and still returned +30% and +25%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2013-01-04 to 2013-01-11) | 2 | +81.4% | +77.6% to +81.4% | 2 | 2 | +44.3% | 2 |
| class RICH, legacy tier WATCHLIST (2013-01-18 to 2013-04-26) | 15 | +78.2% | +62.6% to +96.4% | 15 | 15 | +39.5% | 0 |
| class RICH, legacy tier AVOID (2013-05-03 to 2013-10-11) | 24 | +38.0% | +6.3% to +67.8% | 14 | 17 | +30.4% | 7 |
| class FAIR, legacy tier BUY (2013-10-17 to 2013-12-31) | 12 | +27.2% | +15.7% to +37.9% | 1 | 11 | +33.7% | 12 |
| FY12E €3.42 (2013-01-04 to 2013-01-11) | 2 | +81.4% | +77.6% to +81.4% | 2 | 2 | +44.3% | 2 |
| FY13E €2.68 (2013-01-18 to 2013-12-31) | 51 | +39.8% | +6.3% to +96.4% | 30 | 43 | +33.7% | 19 |
| latest print Q3 FY12 (2013-01-04 to 2013-01-11) | 2 | +81.4% | +77.6% to +81.4% | 2 | 2 | +44.3% | 2 |
| latest print Q4 FY12 (2013-01-18 to 2013-04-12) | 13 | +78.2% | +62.8% to +96.4% | 13 | 13 | +37.9% | 0 |
| latest print Q1 FY13 (2013-04-18 to 2013-07-12) | 13 | +62.6% | +39.8% to +78.2% | 13 | 13 | +36.4% | 0 |
| latest print Q2 FY13 (2013-07-18 to 2013-10-11) | 13 | +22.3% | +6.3% to +38.0% | 3 | 6 | +28.3% | 7 |
| latest print Q3 FY13 (2013-10-17 to 2013-12-31) | 12 | +27.2% | +15.7% to +37.9% | 1 | 11 | +33.7% | 12 |

- **RICH failed on 32 of 39 dates.** It was wrong on all 26 dates to mid-July, at €51-67, and held on 7 of the 13 from 2013-07-18 to 10-11, at the highest prices.
- The switch from CHEAP to RICH on 2013-01-18 came with FY2012's €2.68 in place of €3.42, again a new, lower anchor. The price was then €51.57, and the 13 dates to 04-12 returned +63% to +96%.
- FAIR held on all 12 dates of late 2013.

## Hypotheses from 2010-2013 (never rules here)

- The anchor did the work again: RICH after a lower EPS (January 2009, January 2013) was the weakest label twice in one stock. The two cases are not independent.
- An outlook on a collapsed year-ago quarter (+281%) gave a BUY tier in 2010 that proved right, for a reason the model does not see: earnings returned to a new high. A stock whose sales did not recover would have had the same tier.
- Entry price ranked the two-year returns within each year (Spearman -0.51, -0.83, -0.27, -0.93). The adjusted gap was right over the four years together (+0.45) but had the wrong sign in 2011 (-0.43) and said little in 2013 (+0.10).
- Low orders marked good entries in 2011 and early 2009, high ones in late 2010 did no harm. The models show orders and do not score them.
- One stock in one long rise: 209 overlapping weeks are about two independent two-year observations. A market in which every date gained cannot test RICH.

# 2014-2017 (hindsight)

208 weekly dates, 2014-01-10 to 2017-12-29. The outcomes were computed on 2026-12-24, only after the build (1ccf4dc8fe) and the README part with the firewall result (328ec163d9) were committed and pushed. All horizons are complete. The tables come from
`python3 retro/generators/asml/findings_tables.py 2014,2015,2016,2017`.

| Class | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 2 | +17.7% | +13.3% to +17.7% | 0 | 2 | 2 |
| FAIR | 17 | +34.8% | +13.3% to +52.4% | 11 | 17 | 2 |
| RICH | 189 | +53.8% | +9.4% to +124.0% | 139 | 185 | 4 |

- **RICH failed on 185 of 189 dates.** It should neither clear the hurdle nor beat SPY; it held only on 2014-12-05 and 12-12 and on 2015-03-06 and 03-13, by one or two points against SPY. An owner who followed AVOID from June 2014 missed the whole rise.
- **Every date made money over two years,** 150 of 208 cleared the hurdle and 204 beat SPY, which itself returned +5.8% to +55.2%. Over three years all 208 cleared the hurdle and beat SPY (+61.9% to +198.8%).
- **The way was not smooth.** 42 dates show a loss after one year, and the largest fall inside two years was 31%.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2014-01-10 to 2014-01-17) | 2 | +17.7% | +13.3% to +17.7% | 0 | 2 | +43.8% | 2 |
| class FAIR, legacy tier ACCUMULATE (2014-01-23 to 2014-04-11) | 12 | +33.8% | +13.3% to +41.1% | 6 | 12 | +36.1% | 2 |
| class FAIR, legacy tier WATCHLIST (2014-04-17 to 2014-05-16) | 5 | +45.6% | +41.7% to +52.4% | 5 | 5 | +46.4% | 0 |
| class RICH, legacy tier WATCHLIST (2014-05-23 to 2014-05-30) | 2 | +44.9% | +42.6% to +44.9% | 2 | 2 | +39.5% | 0 |
| class RICH, legacy tier AVOID (2014-06-06 to 2014-12-24) | 30 | +26.9% | +9.4% to +56.1% | 10 | 28 | +17.1% | 2 |
| FY13E €2.68 (2014-01-10 to 2014-01-17) | 2 | +17.7% | +13.3% to +17.7% | 0 | 2 | +43.8% | 2 |
| FY14E €2.34 (2014-01-23 to 2014-12-24) | 49 | +31.8% | +9.4% to +56.1% | 23 | 47 | +24.5% | 4 |
| latest print Q3 FY13 (2014-01-10 to 2014-01-17) | 2 | +17.7% | +13.3% to +17.7% | 0 | 2 | +43.8% | 2 |
| latest print Q4 FY13 (2014-01-23 to 2014-04-11) | 12 | +33.8% | +13.3% to +41.1% | 6 | 12 | +36.1% | 2 |
| latest print Q1 FY14 (2014-04-17 to 2014-07-11) | 13 | +41.7% | +25.9% to +52.4% | 9 | 13 | +34.9% | 0 |
| latest print Q2 FY14 (2014-07-17 to 2014-10-10) | 13 | +36.0% | +20.0% to +56.1% | 8 | 13 | +19.8% | 0 |
| latest print Q3 FY14 (2014-10-16 to 2014-12-24) | 11 | +20.5% | +9.4% to +31.8% | 0 | 9 | +4.0% | 2 |

- The two CHEAP dates were not the better entries: +13% and +18%. RICH entries of mid-July to early October (€63-79) returned +20% to +56%, those after the release of October, which guided fourth-quarter sales 30% lower (€71-89), +9% to +32%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-30) | 53 | +34.0% | +17.1% to +93.6% | 28 | 51 | +14.0% | 2 |
| FY14E €2.34 (2015-01-02 to 2015-01-16) | 3 | +23.5% | +22.1% to +25.9% | 0 | 3 | +2.7% | 0 |
| FY15E €2.72 (2015-01-22 to 2015-12-30) | 50 | +39.8% | +17.1% to +93.6% | 28 | 48 | +16.0% | 2 |
| latest print Q3 FY14 (2015-01-02 to 2015-01-16) | 3 | +23.5% | +22.1% to +25.9% | 0 | 3 | +2.7% | 0 |
| latest print Q4 FY14 (2015-01-22 to 2015-04-10) | 12 | +28.5% | +17.1% to +35.6% | 2 | 10 | +2.8% | 2 |
| latest print Q1 FY15 (2015-04-16 to 2015-07-10) | 13 | +24.8% | +19.4% to +39.8% | 1 | 13 | +6.3% | 0 |
| latest print Q2 FY15 (2015-07-16 to 2015-10-09) | 13 | +61.7% | +32.7% to +91.5% | 13 | 13 | +36.8% | 0 |
| latest print Q3 FY15 (2015-10-15 to 2015-12-30) | 12 | +81.0% | +73.3% to +93.6% | 12 | 12 | +49.5% | 0 |

- The best entries were in the second half, at €77-93, after a high of €104 in the spring: every date from 2015-07-16 cleared the hurdle, and those after the release of October, which guided sales down, returned most (+73% to +94%). The label was RICH before the fall and after it.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +88.6% | +28.1% to +124.0% | 50 | 52 | +67.6% | 0 |
| FY15E €2.72 (2016-01-08 to 2016-01-15) | 2 | +114.7% | +111.6% to +114.7% | 2 | 2 | +81.7% | 0 |
| FY16E €3.21 (2016-01-21 to 2016-12-30) | 50 | +88.5% | +28.1% to +124.0% | 48 | 50 | +67.3% | 0 |
| latest print Q3 FY15 (2016-01-08 to 2016-01-15) | 2 | +114.7% | +111.6% to +114.7% | 2 | 2 | +81.7% | 0 |
| latest print Q4 FY15 (2016-01-21 to 2016-04-15) | 13 | +97.2% | +80.9% to +112.1% | 13 | 13 | +59.3% | 0 |
| latest print Q1 FY16 (2016-04-21 to 2016-07-15) | 13 | +96.8% | +88.4% to +124.0% | 13 | 13 | +71.8% | 0 |
| latest print Q2 FY16 (2016-07-21 to 2016-10-14) | 13 | +83.3% | +64.8% to +98.2% | 13 | 13 | +67.0% | 0 |
| latest print Q3 FY16 (2016-10-20 to 2016-12-30) | 11 | +52.6% | +28.1% to +69.8% | 9 | 11 | +67.8% | 0 |

- RICH failed on all 52 dates, with +15 to +85 points against SPY.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +54.0% | +27.2% to +87.0% | 49 | 52 | +32.2% | 0 |
| FY16E €3.21 (2017-01-06 to 2017-01-13) | 2 | +32.1% | +29.3% to +32.1% | 0 | 2 | +54.1% | 0 |
| FY17E €3.44 (2017-01-19 to 2017-12-29) | 50 | +54.3% | +27.2% to +87.0% | 49 | 50 | +31.3% | 0 |
| latest print Q3 FY16 (2017-01-06 to 2017-01-13) | 2 | +32.1% | +29.3% to +32.1% | 0 | 2 | +54.1% | 0 |
| latest print Q4 FY16 (2017-01-19 to 2017-04-13) | 13 | +38.4% | +27.2% to +48.6% | 12 | 13 | +37.8% | 0 |
| latest print Q1 FY17 (2017-04-20 to 2017-07-14) | 13 | +53.8% | +44.7% to +64.1% | 13 | 13 | +36.0% | 0 |
| latest print Q2 FY17 (2017-07-20 to 2017-10-13) | 13 | +58.2% | +49.4% to +69.4% | 13 | 13 | +25.6% | 0 |
| latest print Q3 FY17 (2017-10-19 to 2017-12-29) | 11 | +65.9% | +54.3% to +87.0% | 11 | 11 | +19.2% | 0 |

- RICH failed on all 52 dates. Entries at the top of the stock's own P/E range returned +27% to +87%, and the later and dearer ones did better.

## Hypotheses from 2014-2017 (never rules here)

- **The method has no view on a multiple that rises for good.** It measures the price against the stock's own ten-year range of P/E, a range made by a cyclical company of 2004-2013. EPS went from €2.34 to €3.44 in the range, +47%, while the P/E went from 27x to 42x. If growth beyond the next quarter is what the
  market pays for, the last full year's EPS and one quarter's outlook cannot show it. A shorter P/E window would have moved up to 71 of these classes out of RICH; it is a sensitivity made before the outcomes, not a rule to adopt from them.
- The aims for 2020 (€10 billion of sales, more than €8 a share) were published and not scored. Whether such aims carry information needs companies that missed theirs as well.
- The level of the percentile still ranked entries: 26 dates below the 85th percentile returned a median of +98%, 84 dates at the 99th or above +34%. Within RICH the multiple said something; the label did not.
- Weak outlooks marked good entries once more: 54 dates with a guided fall in sales returned a median of +73%, the 154 others +50%. The class rules read the same outlook as a reason for RICH.
- Entry price ranked the two-year returns in 2014 to 2016 (Spearman -0.64, -0.86, -0.82) and the other way in 2017 (+0.72). The adjusted gap had the right sign in 2014 and 2015 (+0.44, +0.28) and the wrong one in 2016 and 2017 (-0.34, -0.71); over the four years it said nothing (-0.16).
- One stock in one long rise: 208 overlapping weeks are about two independent two-year observations. As in 2010-2013, a market in which every date gained cannot test RICH.

# 2018-2021 (hindsight)

209 weekly dates, 2018-01-05 to 2021-12-31. The outcomes were computed on 2026-12-24, only after the build (00d10746be) and the README part with the firewall result (e2e67389cd) were committed and pushed. All horizons are complete. The tables come from
`python3 retro/generators/asml/findings_tables.py 2018,2019,2020,2021`.

| Class | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| FAIR | 11 | +186.4% | +151.2% to +210.3% | 11 | 11 | 0 |
| RICH | 198 | +74.7% | -23.2% to +263.6% | 146 | 175 | 23 |

- **RICH failed on 175 of 198 dates.** All 23 on which it held lie between 2021-07-22 and 2021-12-31. AVOID kept its follower out of a rise from €152 to €707, and then, in the last five months, out of a fall.
- **188 of 209 dates made money over two years,** 157 cleared the hurdle and 186 beat SPY, which itself returned -9.3% to +99.2%. Over three years 184 cleared the hurdle and 187 beat SPY. The 21 losses all start on 2021-08-06 or later.
- **The way was not smooth.** 43 dates show a loss after one year (most of them from May 2021 on, down to -40%), and the largest fall inside two years was 48%.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-11-30) | 47 | +81.5% | +28.2% to +147.9% | 46 | 47 | +39.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2018-11-23 to 2018-12-28) | 5 | +177.3% | +151.2% to +194.6% | 5 | 5 | +109.5% | 0 |
| FY17E €3.44 (2018-01-05 to 2018-01-12) | 2 | +82.9% | +79.5% to +82.9% | 2 | 2 | +33.1% | 0 |
| FY18E €4.91 (2018-01-18 to 2018-12-28) | 50 | +84.4% | +28.2% to +194.6% | 49 | 50 | +41.9% | 0 |
| latest print Q3 FY17 (2018-01-05 to 2018-01-12) | 2 | +82.9% | +79.5% to +82.9% | 2 | 2 | +33.1% | 0 |
| latest print Q4 FY17 (2018-01-18 to 2018-04-13) | 13 | +63.6% | +28.2% to +92.3% | 12 | 13 | +34.0% | 0 |
| latest print Q1 FY18 (2018-04-19 to 2018-07-13) | 13 | +72.9% | +62.3% to +109.4% | 13 | 13 | +37.5% | 0 |
| latest print Q2 FY18 (2018-07-19 to 2018-10-12) | 13 | +88.4% | +71.1% to +127.9% | 13 | 13 | +54.3% | 0 |
| latest print Q3 FY18 (2018-10-18 to 2018-12-28) | 11 | +147.9% | +108.9% to +194.6% | 11 | 11 | +97.1% | 0 |

- The label cost most here: AVOID on 47 dates at €146-186, and every one returned at least 28%. The eight FAIR dates from late November 2018 to January 2019 (€133-145) returned +151% to +210%, more than most RICH dates of the year, so the class did mark the low, but it never said CHEAP.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2019-01-04 to 2019-01-18) | 3 | +208.1% | +198.8% to +210.3% | 3 | 3 | +118.8% | 0 |
| class RICH, legacy tier AVOID (2019-01-24 to 2019-12-27) | 49 | +203.5% | +151.7% to +263.6% | 49 | 49 | +120.6% | 0 |
| FY18E €4.91 (2019-01-04 to 2019-01-18) | 3 | +208.1% | +198.8% to +210.3% | 3 | 3 | +118.8% | 0 |
| FY19E €6.08 (2019-01-24 to 2019-12-27) | 49 | +203.5% | +151.7% to +263.6% | 49 | 49 | +120.6% | 0 |
| latest print Q3 FY18 (2019-01-04 to 2019-01-18) | 3 | +208.1% | +198.8% to +210.3% | 3 | 3 | +118.8% | 0 |
| latest print Q4 FY18 (2019-01-24 to 2019-04-12) | 12 | +199.8% | +170.9% to +214.9% | 12 | 12 | +104.9% | 0 |
| latest print Q1 FY19 (2019-04-18 to 2019-07-12) | 13 | +217.8% | +186.6% to +240.8% | 13 | 13 | +126.6% | 0 |
| latest print Q2 FY19 (2019-07-18 to 2019-10-11) | 13 | +226.6% | +168.9% to +263.6% | 13 | 13 | +123.1% | 0 |
| latest print Q3 FY19 (2019-10-17 to 2019-12-27) | 11 | +190.4% | +151.7% to +209.8% | 11 | 11 | +123.5% | 0 |

- RICH failed on all 49 dates, by at least 106 points against SPY. The step from FAIR to RICH on 2019-01-24 came with the release that raised EPS to €6.08 and guided sales down 8%; the dates after it returned about as much as the FAIR ones before it.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 50 | +66.5% | +23.7% to +168.5% | 46 | 50 | +93.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2020-03-13 to 2020-03-27) | 3 | +172.8% | +153.9% to +186.4% | 3 | 3 | +187.3% | 0 |
| FY19E €6.08 (2020-01-03 to 2020-01-17) | 3 | +144.4% | +133.9% to +164.1% | 3 | 3 | +122.6% | 0 |
| FY20E €6.15 (2020-01-23 to 2020-12-31) | 50 | +66.5% | +23.7% to +186.4% | 46 | 50 | +93.2% | 0 |
| latest print Q3 FY19 (2020-01-03 to 2020-01-17) | 3 | +144.4% | +133.9% to +164.1% | 3 | 3 | +122.6% | 0 |
| latest print Q4 FY19 (2020-01-23 to 2020-04-09) | 12 | +140.2% | +93.1% to +186.4% | 12 | 12 | +146.3% | 0 |
| latest print Q1 FY20 (2020-04-16 to 2020-07-10) | 13 | +74.4% | +30.3% to +115.9% | 11 | 13 | +114.5% | 0 |
| latest print Q2 FY20 (2020-07-16 to 2020-10-09) | 13 | +64.5% | +38.5% to +88.1% | 13 | 13 | +90.3% | 0 |
| latest print Q3 FY20 (2020-10-15 to 2020-12-31) | 12 | +54.5% | +23.7% to +60.9% | 10 | 12 | +51.8% | 0 |

- The three FAIR dates of March 2020 (€215-230) returned +154% to +186%. They rested on an outlook that ASML cut days later; the class went back to RICH on 2020-04-03 with the price little changed (€228).

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 49 | +8.3% | -23.2% to +41.1% | 3 | 26 | -4.9% | 23 |
| class RICH, legacy tier WATCHLIST (2021-01-29 to 2021-03-12) | 3 | +40.2% | +31.8% to +43.3% | 2 | 3 | +20.1% | 0 |
| FY20E €6.15 (2021-01-08 to 2021-01-15) | 2 | +41.0% | +34.9% to +41.0% | 2 | 2 | +27.1% | 0 |
| FY21E €8.48 (2021-01-21 to 2021-12-31) | 50 | +8.8% | -23.2% to +43.3% | 3 | 27 | -4.8% | 23 |
| latest print Q3 FY20 (2021-01-08 to 2021-01-15) | 2 | +41.0% | +34.9% to +41.0% | 2 | 2 | +27.1% | 0 |
| latest print Q4 FY20 (2021-01-21 to 2021-04-16) | 13 | +26.8% | +15.1% to +43.3% | 3 | 13 | +12.0% | 0 |
| latest print Q1 FY21 (2021-04-22 to 2021-07-16) | 13 | +16.5% | +8.3% to +25.5% | 0 | 13 | -2.5% | 0 |
| latest print Q2 FY21 (2021-07-22 to 2021-10-15) | 13 | -9.6% | -23.2% to +4.0% | 0 | 0 | -14.1% | 13 |
| latest print Q3 FY21 (2021-10-21 to 2021-12-31) | 11 | -6.0% | -18.2% to +6.8% | 0 | 1 | -13.4% | 10 |

- RICH was right for a long run at last: it held on 23 of the 24 dates from 2021-07-22 on, at 73 to 90 times earnings. The 28 dates before it all beat SPY, but only five of them cleared the hurdle.

## Hypotheses from 2018-2021 (never rules here)

- **The level of the P/E ranked entries well; the class did not.** Two-year medians: +200% on 28 dates below 30 times the last full year's EPS, +109% on 102 dates at 30 to 50 times, +40% on 45 at 50 to 65, -5% on 34 above 65 (Spearman of P/E against the return -0.83, of the class's own adjusted gap -0.11).
  The label RICH covers all four groups. A second threshold inside RICH is worth testing on other stocks that re-rated for years; the cut points above were read off these outcomes and prove nothing by themselves.
- **The percentile saturates.** 126 dates stand at the 99th or 100th percentile of their own ten years, and they returned anything from -23% to +253%. How far the P/E stands above its old maximum may say more than the rank.
- Below the 85th percentile the price was a good entry again: 24 dates, median +200%, the lowest +115% (2014-2017: +98%). CHEAP never appeared, so a buyer waiting for it bought nothing in four years.
- Weak outlooks marked good entries once more: 39 dates with a guided fall in sales returned a median of +196%, the 170 others +75%. Part of this is the calendar, as 25 of the 39 fall in the first half of 2019.
- EPS went from €4.91 to €8.48 in the range, +73%, and the price rose 4.7 times. Most of the rise was the multiple, which the method measures against a range that the multiple itself had left.
- One stock in one long rise with one turn at its end: 209 overlapping weeks are about two independent two-year observations. The turn of 2021 is a single event.

# 2022-2026 (hindsight)

259 weekly dates, 2022-01-07 to 2026-12-18; 155 have a two-year horizon, to 2024-12-20, and 207 a one-year one, to 2025-12-19. The outcomes were computed on 2026-12-24 on closes to 2026-12-23, only after the build (50f4a9e8c0) and the README part with the
firewall result (e2c46c68e2) were committed and pushed. The tables come from `python3 retro/generators/asml/findings_tables.py 2022,2023,2024,2025,2026`.

| Class | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Call held |
|---|---|---|---|---|---|---|
| CHEAP | 17 | +84.2% | +0.5% to +135.3% | 11 | 11 | 11 |
| FAIR | 36 | +49.3% | -5.0% to +126.3% | 23 | 15 | 10 |
| RICH | 102 | +47.4% | -2.4% to +120.1% | 72 | 60 | 28 |

- **Buying at almost any price made money again, but SPY was hard to beat:** 148 of 155 dates gained over two years and 106 cleared the hurdle, yet only 86 beat SPY.
- **CHEAP was right in one block and wrong in another.** The ten dates from October to December 2024 (€622-688) returned +79% to +135%, and the single one of October 2022 +102%. The six of February to May 2023 (€573-589) returned +1% to +25% and none beat SPY.
- **The way was rough:** 41 dates show a loss after one year, and the largest fall inside two years was 45%.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-08-19) | 21 | +49.2% | -1.2% to +73.7% | 18 | 18 | +10.7% | 3 |
| class RICH, legacy tier WATCHLIST (2022-04-29 to 2022-12-09) | 10 | +38.3% | +12.3% to +71.6% | 5 | 5 | +39.7% | 5 |
| class FAIR, legacy tier WATCHLIST (2022-05-06 to 2022-12-16) | 4 | +64.7% | +29.5% to +69.8% | 3 | 3 | +35.0% | 0 |
| class FAIR, legacy tier ACCUMULATE (2022-05-20 to 2022-12-30) | 9 | +65.2% | +34.6% to +98.1% | 9 | 6 | +58.7% | 4 |
| class FAIR, legacy tier BUY (2022-06-17 to 2022-11-04) | 7 | +115.1% | +35.7% to +126.3% | 7 | 5 | +69.9% | 2 |
| class CHEAP, legacy tier BUY (2022-10-14 to 2022-10-14) | 1 | +102.3% | +102.3% to +102.3% | 1 | 1 | +99.4% | 1 |
| FY21E €8.48 (2022-01-07 to 2022-01-14) | 2 | +3.0% | -1.2% to +3.0% | 0 | 0 | -4.3% | 2 |
| FY22E €14.34 (2022-01-20 to 2022-12-30) | 50 | +55.8% | +9.2% to +126.3% | 43 | 38 | +39.7% | 13 |
| latest print Q3 FY21 (2022-01-07 to 2022-01-14) | 2 | +3.0% | -1.2% to +3.0% | 0 | 0 | -4.3% | 2 |
| latest print Q4 FY21 (2022-01-20 to 2022-04-14) | 13 | +49.4% | +9.2% to +73.7% | 12 | 12 | +10.1% | 1 |
| latest print Q1 FY22 (2022-04-21 to 2022-07-15) | 13 | +75.1% | +43.0% to +126.3% | 13 | 13 | +40.0% | 0 |
| latest print Q2 FY22 (2022-07-21 to 2022-10-14) | 13 | +57.4% | +35.5% to +102.3% | 13 | 13 | +55.7% | 5 |
| latest print Q3 FY22 (2022-10-20 to 2022-12-30) | 11 | +29.5% | +12.3% to +49.6% | 5 | 0 | +47.9% | 7 |

- FAIR with BUY caught the low: seven dates at €431-465 returned a median of +115%. The five RICH dates from 11 November to 9 December (€551-577) returned +12% to +19% and none beat SPY.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST (2023-01-06 to 2023-11-17) | 10 | +28.8% | +5.6% to +57.2% | 4 | 0 | +13.7% | 6 |
| class FAIR, legacy tier BUY (2023-01-26 to 2023-04-14) | 9 | +13.0% | -5.0% to +21.3% | 0 | 0 | +29.4% | 0 |
| class CHEAP, legacy tier BUY (2023-02-24 to 2023-03-10) | 3 | +19.2% | +12.8% to +25.4% | 0 | 0 | +35.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2023-04-20 to 2023-04-28) | 2 | +4.1% | +0.5% to +4.1% | 0 | 0 | +31.4% | 0 |
| class CHEAP, legacy tier WATCHLIST (2023-05-05 to 2023-05-05) | 1 | +5.8% | +5.8% to +5.8% | 0 | 0 | +27.2% | 0 |
| class FAIR, legacy tier WATCHLIST (2023-05-12 to 2023-10-13) | 3 | +17.5% | +13.9% to +49.3% | 1 | 0 | +17.2% | 1 |
| class RICH, legacy tier AVOID (2023-05-19 to 2023-12-29) | 18 | +4.9% | -2.4% to +50.2% | 6 | 0 | +8.8% | 12 |
| class FAIR, legacy tier ACCUMULATE (2023-09-15 to 2023-10-06) | 4 | +49.9% | +32.1% to +62.1% | 3 | 1 | +19.5% | 3 |
| class RICH, legacy tier ACCUMULATE (2023-10-19 to 2023-10-27) | 2 | +64.4% | +57.9% to +64.4% | 2 | 0 | +21.4% | 0 |
| FY22E €14.34 (2023-01-06 to 2023-01-20) | 3 | +28.8% | +19.7% to +37.8% | 1 | 0 | +36.1% | 2 |
| FY23E €14.13 (2023-01-26 to 2023-12-29) | 49 | +13.0% | -5.0% to +64.4% | 15 | 1 | +14.6% | 20 |
| latest print Q3 FY22 (2023-01-06 to 2023-01-20) | 3 | +28.8% | +19.7% to +37.8% | 1 | 0 | +36.1% | 2 |
| latest print Q4 FY22 (2023-01-26 to 2023-04-14) | 12 | +14.7% | -5.0% to +25.4% | 0 | 0 | +30.2% | 0 |
| latest print Q1 FY23 (2023-04-20 to 2023-07-14) | 13 | +4.1% | -2.4% to +13.9% | 0 | 0 | +9.4% | 9 |
| latest print Q2 FY23 (2023-07-20 to 2023-10-13) | 13 | +11.0% | -1.6% to +62.1% | 4 | 1 | +12.9% | 11 |
| latest print Q3 FY23 (2023-10-19 to 2023-12-29) | 11 | +47.4% | +32.9% to +64.4% | 11 | 0 | +10.7% | 0 |

- **The worst year to buy against SPY: one of 52 dates beat it.** The CHEAP and BUY dates of early 2023 rested on an outlook of +73% to +84%, measured against a quarter that fast shipments had emptied. The twelve dates under that outlook returned -5% to +25%.
- Over three years the same entries look different: 51 of 51 cleared the hurdle and beat SPY (+75% to +195%).

## 2024 (52 dates, 51 with a two-year horizon)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2024-01-05 to 2024-07-12) | 18 | +53.9% | +25.6% to +73.5% | 14 | 14 | +0.3% | 2 |
| class RICH, legacy tier WATCHLIST (2024-01-25 to 2024-08-16) | 12 | +54.2% | +39.0% to +91.5% | 12 | 12 | +5.8% | 0 |
| class RICH, legacy tier ACCUMULATE (2024-07-26 to 2024-10-11) | 5 | +92.2% | +85.7% to +109.7% | 5 | 5 | +43.1% | 0 |
| class RICH, legacy tier BUY (2024-08-02 to 2024-10-04) | 6 | +103.7% | +96.5% to +120.1% | 6 | 6 | +64.7% | 0 |
| class CHEAP, legacy tier BUY (2024-10-16 to 2024-12-20) | 10 | +108.9% | +78.8% to +135.3% | 10 | 10 | +101.8% | 10 |
| FY23E €14.13 (2024-01-05 to 2024-01-19) | 3 | +65.5% | +65.1% to +69.3% | 3 | 3 | +12.9% | 0 |
| FY24E €19.89 (2024-01-25 to 2024-12-20) | 48 | +73.5% | +25.6% to +135.3% | 44 | 44 | +8.7% | 12 |
| latest print Q3 FY23 (2024-01-05 to 2024-01-19) | 3 | +65.5% | +65.1% to +69.3% | 3 | 3 | +12.9% | 0 |
| latest print Q4 FY23 (2024-01-25 to 2024-04-12) | 12 | +39.0% | +25.6% to +51.1% | 8 | 8 | -7.8% | 2 |
| latest print Q1 FY24 (2024-04-18 to 2024-07-12) | 13 | +57.9% | +47.1% to +73.5% | 13 | 13 | +4.8% | 0 |
| latest print Q2 FY24 (2024-07-18 to 2024-10-11) | 13 | +96.5% | +85.0% to +120.1% | 13 | 13 | +49.9% | 0 |
| latest print Q3 FY24 (2024-10-16 to 2024-12-20) | 10 | +108.9% | +78.8% to +135.3% | 10 | 10 | +101.8% | 10 |

- AVOID at €865-1,002 in the first half still returned +26% to +74%, after a fall of up to 45% on the way. The ten CHEAP dates after the results of October 2024 all beat SPY, by a median of more than 80 points.

## 2025-2026 (104 dates from 2024-12-27 without a two-year horizon)

- One year on, the 52 dates to 2025-12-19 all gained and all beat SPY: CHEAP (33) a median of +114%, FAIR (5) +69%, RICH (14) +55%. The 52 dates from 2025-12-24 have no horizon of a year yet.
- The last date, 2026-12-18, is FAIR and BUY at €1,322.60.

## Hypotheses from 2022-2026 (never rules here)

- **The level of the P/E ranked entries again, the class's own gap did not** (Spearman against the two-year return: P/E -0.57, percentile -0.59, adjusted gap -0.13). At 30 to 40 times the last full year's EPS 51 of 65 dates beat SPY, at 40 to 50 times 33 of 86.
- **An outlook measured against a distorted quarter misleads.** All 12 dates with an outlook above +30% failed the hurdle and SPY. They are one episode, the start of 2023, but the cause is mechanical: the year-ago quarter was low because sales had moved out of it. Comparing with the quarter two years before is worth testing for such cases.
- FAIR held on 10 of 36 dates: its band is narrower than this share's moves.
- 155 overlapping weeks are about one and a half independent two-year observations: one low in 2022, one in late 2024 and early 2025.

# ASML across 2008-2026 (HINDSIGHT)

Computed on 2026-12-24 by `python3 retro/tools/all_years_summary.py ASML` from the archived models and outcomes; nothing was rebuilt. Labels and hypotheses, **never inputs**. "The same call on every date" is the share of all scored dates on which that label would
have been right: a label adds information only above it. "EPS of the history" compares the EPS a model uses with the yearly figures it holds. The 886 scored dates overlap heavily: they span about nine separate two-year periods, so small differences mean nothing.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 186 | 178 (96%) | 91% | +72.6% | +52.7 | 92% |
| FAIR | 119 | 25 (21%) | 21% | +50.5% | +24.6 | 82% |
| RICH | 581 | 62 (11%) | 9% | +57.4% | +30.5 | 87% |
| All | 886 | 265 (30%) |  | +61.7% | +33.6 | 87% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 10.68-19.74 | 52/0/0 | +56.1% | +59.7 | 41 | 52 of 52 |
| 2009 | 11.50-24.00 | 2/0/51 | +69.9% | +28.6 | 49 | 2 of 53 |
| 2010 | 20.20-29.00 | 9/41/2 | +64.8% | +43.0 | 52 | 10 of 52 |
| 2011 | 23.18-32.71 | 50/2/0 | +106.8% | +68.3 | 52 | 50 of 52 |
| 2012 | 32.11-48.85 | 52/0/0 | +62.6% | +18.1 | 50 | 50 of 52 |
| 2013 | 48.97-73.85 | 2/12/39 | +50.9% | +19.1 | 32 | 21 of 53 |
| 2014 | 58.54-89.27 | 2/17/32 | +31.7% | +18.9 | 23 | 6 of 51 |
| 2015 | 76.99-101.85 | 0/0/53 | +34.0% | +16.9 | 28 | 2 of 53 |
| 2016 | 71.75-106.65 | 0/0/52 | +88.5% | +52.9 | 50 | 0 of 52 |
| 2017 | 105.40-157.60 | 0/0/52 | +53.9% | +28.5 | 49 | 0 of 52 |
| 2018 | 132.98-186.00 | 0/5/47 | +82.9% | +61.8 | 51 | 0 of 52 |
| 2019 | 133.70-266.90 | 0/3/49 | +204.1% | +156.6 | 52 | 0 of 52 |
| 2020 | 215.00-397.55 | 0/3/50 | +67.7% | +46.4 | 49 | 0 of 53 |
| 2021 | 416.05-759.90 | 0/0/52 | +9.2% | +6.8 | 5 | 23 of 52 |
| 2022 | 397.45-664.90 | 1/20/31 | +54.8% | +25.6 | 43 | 15 of 52 |
| 2023 | 551.50-694.70 | 6/16/30 | +14.3% | -31.9 | 16 | 22 of 52 |
| 2024 | 621.50-1002.20 | 10/0/41 | +69.3% | +29.1 | 47 | 12 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 260 | +70.0% | +46.1 | 91% |
| tier ACCUMULATE | 36 | +44.7% | +17.1 | 72% |
| tier WATCHLIST | 86 | +62.1% | +30.6 | 77% |
| tier AVOID | 504 | +55.2% | +30.4 | 88% |
| price below the EPP floor | 70 | +82.9% | +79.0 | 100% |
| price above the EPP floor | 816 | +58.0% | +31.7 | 86% |
| CHEAP on the highest EPS of the history | 169 | +72.5% | +51.8 | 95% |
| CHEAP on a lower EPS | 17 | +92.6% | +61.1 | 65% |
| label holds in every robustness variant | 682 | +62.3% | +35.8 | 91% |
| label changes in some variant | 204 | +55.8% | +28.1 | 76% |

- **CHEAP was right on 178 of 186 dates (96%), but calling every date CHEAP would have been right on 91%.** ASML beat SPY on 774 of 886 dates, so the label adds five points. FAIR (21% against 21%) adds nothing and RICH (11% against 9%) two points.
- **RICH and AVOID were the costly labels.** RICH stands on 581 dates and 505 of them beat SPY, with a median two-year return of +57%. From 2014 to 2020 the label was RICH or FAIR on 363 of 365 dates and held on 6 of them. RICH was right mostly in the second half of 2021 and in 2023 (41 of its 62).
- **The distance to the EPP floor ranked the returns best (Spearman -0.51),** ahead of the P/E percentile (-0.36), the entry price (-0.21) and Ratio B (-0.18). The adjusted gap (+0.04) carries nothing and the proxy composite (-0.12) has the wrong sign, inside ten of seventeen years.
  Read the year counts with care: the end prices of one year's dates overlap, so a lower entry price raises the return by arithmetic. The figure across all dates is the harder test.
- **Below the floor all 70 dates beat SPY and cleared the hurdle,** all of them between 2008 and 2012. The price has not been below its floor since.
- **BUY was the best tier** (+70% median, 91% beat SPY), but AVOID (+55%, 88%) was close behind it: the tiers rank, weakly.
- **What the method could not see:** it holds the last full year's EPS and a ten-year median. From 2013 on the share earned a higher multiple and kept it, while EPS rose from €2.34 (FY2013) to €24.71 (FY2025). Orders and the aims for later years, which announced this, are words in the models.
- **Not scored yet over two years:** the 52 dates from 2024-12-27 to 2025-12-19 returned a median of +89% in one year and all beat SPY.
- **Hypotheses, to test elsewhere and never to fold into ASML's method:** (1) for a sole supplier that re-rates, use the distance to the floor and the level of the P/E, not the class; (2) a RICH label means little while EPS grows faster than the multiple shrinks: test RICH only beside a guided fall in sales
  or a P/E above its old maximum; (3) an outlook against a distorted year-ago quarter needs a second base.
- One stock whose price rose 67 times from the first date (€19.74) to the last (€1,322.60): almost any entry worked, so this series can say when buying was better, hardly ever when it was wrong.
