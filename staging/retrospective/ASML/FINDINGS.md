# ASML retrospective findings (hindsight)

The dates of 2010-2013 have their own part at the end. This part: patterns seen in `outcome.json` for the 105 ASML weekly dates from 2008-01-04 to 2009-12-31 (ASML Holding N.V., Euronext Amsterdam, euros). They are **labels and hypotheses**: never feed them back into the method or the fact sheet.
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
