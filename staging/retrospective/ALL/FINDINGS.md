# ALL 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "ALL").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/ALL.json`, `retro/build_all.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/all/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY).

## What happened

- **CHEAP on every date failed: the call held on 20 of 105.** The median two-year return was -5.2%, 61 dates lost money, and 5 beat SPY.
- **2008 was the worst part:** 2 of 53 held, the median was -30.0%, and no date beat SPY. The stock fell 57-73% inside the two years after each of those dates.
- **The calls that held were the lowest prices.** All 16 dates under $24 held (+39% to +129%). Of the 89 at $24 or more, 4 did.
- **The best start was 2009-03-06:** $14.55 returned +128.9%, 30 points more than SPY.
- **After Q2 2009 no call held:** 22 dates from 2009-08-07 at $27.79-31.92 returned -20.6% to +0.4%.
- The price landed in the BEAR case on 93 dates and in the BASE case on 12. The model's own probabilities had put BEAR above BASE on 79 of the 105.

## Observations (hypotheses)

1. **A peak-year anchor made the label useless.** $7.84 and $7.77 were the two highest years of the history. Against them any price looked cheap, so CHEAP carried no information.
   For an insurer after two years with few catastrophes, a multi-year average of EPS is worth testing.
2. **The loss-year rule kept the peak alive.** With FY2008 out, 2007's earnings stood for all of 2009, a year after they had gone. The company's own $3.22 for 2008 would have turned only 4-6 dates away
   from CHEAP, so the anchor of the last year alone does not explain the failure.
3. **The signals had seen it.** The proxy composite was 1.15-1.80 for all but nine dates, below BASE. The class does not use it, and no signal value could have moved a class (README, sensitivities).
4. **The scores ranked returns weakly or backwards.** Over the 105 dates the rank correlation with the two-year return is -0.48 for the proxy composite, +0.38 for the adjusted gap and -0.94 for the price.
   The composite was highest (2.15) from November 2009, when returns were about -3%: the combined ratio was compared with the hurricane quarter of 2008.
5. **BASE and BULL multiples of 10x and 18x came from years of low earnings** (2001, 2002, 2005). A multiple measured on a trough was applied to a peak. The same pairing can arise in any cyclical history.
6. **Few independent observations.** The 105 weeks hold about three episodes, all inside one market fall and rebound.


## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | -30.0% | -38.1% to +49.3% | 2 | 0 | -36.2% | 2 |
| FY07E $7.84 (last full year, FY06) (2008-01-04 to 2008-01-25) | 4 | -34.6% | -35.7% to -31.2% | 0 | 0 | -48.6% | 0 |
| FY08E $7.77 (last full year, FY07) (2008-01-31 to 2008-12-31) | 49 | -29.4% | -38.1% to +49.3% | 2 | 0 | -35.1% | 2 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | -34.6% | -35.7% to -31.2% | 0 | 0 | -48.6% | 0 |
| latest print Q4 2007 (2008-01-31 to 2008-04-18) | 12 | -28.9% | -34.2% to -26.3% | 0 | 0 | -42.5% | 0 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | -32.7% | -38.1% to -25.2% | 0 | 0 | -40.9% | 0 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | -31.0% | -35.5% to +27.0% | 0 | 0 | -33.7% | 0 |
| latest print Q3 2008 (2008-10-24 to 2008-12-31) | 11 | +19.8% | +2.0% to +49.3% | 2 | 0 | +13.0% | 2 |
3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -43.5% to +30.3%

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +23.7% | -20.6% to +128.9% | 18 | 5 | +16.9% | 18 |
| FY08E $7.77 (last full year, FY07) (2009-01-09 to 2009-01-23) | 3 | +12.3% | +9.4% to +23.7% | 0 | 0 | +6.7% | 0 |
| FY09E $7.77 (last full year, FY07) (2009-01-30 to 2009-12-31) | 49 | +25.8% | -20.6% to +128.9% | 18 | 5 | +17.0% | 18 |
| latest print Q3 2008 (2009-01-09 to 2009-01-23) | 3 | +12.3% | +9.4% to +23.7% | 0 | 0 | +6.7% | 0 |
| latest print Q4 2008 (2009-01-30 to 2009-05-01) | 14 | +55.5% | +41.0% to +128.9% | 14 | 5 | +45.2% | 14 |
| latest print Q1 2009 (2009-05-08 to 2009-07-31) | 13 | +28.5% | +9.0% to +39.9% | 4 | 0 | +23.9% | 4 |
| latest print Q2 2009 (2009-08-07 to 2009-10-30) | 13 | -9.4% | -20.6% to +0.4% | 0 | 0 | +3.8% | 0 |
| latest print Q3 2009 (2009-11-06 to 2009-12-31) | 9 | -3.2% | -7.6% to -0.2% | 0 | 0 | +1.5% | 0 |
3y (52 dates with one): 15 of 52 cleared, 17 beat SPY; range +1.7% to +131.3%

---

# ALL 2010-2013: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "ALL 2010-2013"). These are hypotheses, never inputs.
Tables: `python3 retro/generators/all/findings_tables.py 2010,2011,2012,2013`.

## What happened

- **RICH failed: the call held on 25 of 156 dates,** all of them by 2010-07-30. The median two-year return on RICH dates was +64.5%, 126 cleared the 15%/yr hurdle and 130 beat SPY.
- **From August 2010 to February 2013 no RICH call held.** All 131 dates gained, by +29.1% to +137.2%.
- **CHEAP held on 27 of 35.** The five in January and February 2010 failed (-5.0% to +11.8%). The 30 in 2013 held 27 times, with a median of +45.4%.
- **FAIR held on 18 of 18,** with +17.8% to +40.6%.
- **CHEAP did worse than RICH:** a median of +43.2% against +64.5%.
- **The best start was labelled RICH:** 2011-09-23, at $22.77, returned +137.2%, in the year of $3.8 billion of catastrophe losses.
- On the RICH dates the price landed in the BULL or XBULL case on 145 of 156, and never in BEAR.

## Observations (hypotheses)

1. **The anchor failed the other way round.** In 2008-2009 a peak year ($7.77) made every price look cheap. In 2010-2012 catastrophe years ($1.50 to $1.71) made every price look rich, and the return to $4.68
   did the rest. Both failures point to the same test: a multi-year average of EPS, or a normal catastrophe load, for a property insurer.
2. **The class changed with the year in force, not with the price.** Both large changes (2010-02-12 and 2013-02-08) came with a price move of about 2% or less.
3. **The operating figures were less extreme for 2009 and 2010 but not for 2011.** $3.48 and $2.84 against $1.58 and $1.71, then $1.32 against $1.51. Operating EPS alone does not remove the catastrophe problem.
4. **The scores did not rank returns.** The rank correlation with the two-year return over the 209 dates is -0.11 for the proxy composite, -0.18 for the adjusted gap and -0.32 for the price. Within 2010, 2011 and 2012 the
   composite ranked them backwards (-0.88, -0.65, -0.63).
5. **A combined ratio measured against the year before rewards the quarter after a bad one.** The signal swings with the comparison quarter's storms. A multi-year average is worth testing here as well.
6. **Few independent observations.** The windows overlap, and they cover one recovery in one rising market. The failure of RICH is roughly one event seen 131 times.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-02-05) | 5 | +2.7% | -5.0% to +11.8% | 0 | 0 | -4.4% | 0 |
| class RICH, legacy tier WATCHLIST (2010-02-12 to 2010-03-26) | 6 | +7.9% | +5.6% to +10.4% | 0 | 0 | -8.6% | 6 |
| class RICH, legacy tier AVOID (2010-03-05 to 2010-12-31) | 41 | +30.5% | -3.0% to +43.4% | 17 | 21 | +1.0% | 19 |
| FY09E $7.77 (last full year, FY07) (2010-01-08 to 2010-02-05) | 5 | +2.7% | -5.0% to +11.8% | 0 | 0 | -4.4% | 0 |
| FY10E $1.58 (last full year, FY09) (2010-02-12 to 2010-12-31) | 47 | +29.0% | -3.0% to +43.4% | 17 | 21 | +0.2% | 25 |
| latest print Q3 2009 (2010-01-08 to 2010-02-05) | 5 | +2.7% | -5.0% to +11.8% | 0 | 0 | -4.4% | 0 |
| latest print Q4 2009 (2010-02-12 to 2010-04-23) | 11 | +5.8% | -3.0% to +10.4% | 0 | 0 | -11.1% | 11 |
| latest print Q1 2010 (2010-04-30 to 2010-07-30) | 14 | +18.7% | +7.1% to +30.5% | 0 | 0 | -3.5% | 14 |
| latest print Q2 2010 (2010-08-06 to 2010-10-22) | 12 | +33.7% | +31.9% to +43.4% | 10 | 11 | +2.6% | 0 |
| latest print Q3 2010 (2010-10-29 to 2010-12-31) | 10 | +36.4% | +29.1% to +43.0% | 7 | 10 | +11.6% | 0 |
3y (52 dates with one): 49 of 52 cleared, 52 beat SPY; range +42.1% to +95.1%

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-12-30) | 42 | +63.4% | +38.9% to +128.3% | 42 | 42 | +36.4% | 0 |
| class RICH, legacy tier WATCHLIST (2011-08-12 to 2011-10-14) | 10 | +109.9% | +99.4% to +137.2% | 10 | 10 | +84.7% | 0 |
| FY10E $1.58 (last full year, FY09) (2011-01-07 to 2011-02-04) | 5 | +45.3% | +38.9% to +45.6% | 5 | 5 | +16.9% | 0 |
| FY11E $1.71 (last full year, FY10) (2011-02-11 to 2011-12-30) | 47 | +89.0% | +48.1% to +137.2% | 47 | 47 | +52.6% | 0 |
| latest print Q3 2010 (2011-01-07 to 2011-02-04) | 5 | +45.3% | +38.9% to +45.6% | 5 | 5 | +16.9% | 0 |
| latest print Q4 2010 (2011-02-11 to 2011-04-21) | 11 | +59.3% | +48.1% to +65.2% | 11 | 11 | +23.2% | 0 |
| latest print Q1 2011 (2011-04-29 to 2011-07-29) | 14 | +64.5% | +50.7% to +91.7% | 14 | 14 | +41.1% | 0 |
| latest print Q2 2011 (2011-08-02 to 2011-10-28) | 13 | +107.2% | +95.2% to +137.2% | 13 | 13 | +83.6% | 0 |
| latest print Q3 2011 (2011-11-02 to 2011-12-30) | 9 | +109.1% | +101.2% to +128.3% | 9 | 9 | +81.7% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +67.8% to +186.6%

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 52 | +74.6% | +49.3% to +96.3% | 52 | 52 | +54.8% | 0 |
| FY11E $1.71 (last full year, FY10) (2012-01-06 to 2012-01-27) | 4 | +91.0% | +80.7% to +96.3% | 4 | 4 | +72.5% | 0 |
| FY12E $1.51 (last full year, FY11) (2012-02-03 to 2012-04-27) | 13 | +76.8% | +68.9% to +82.1% | 13 | 13 | +60.0% | 0 |
| FY12E $1.5 (last full year, FY11) (2012-05-04 to 2012-12-28) | 35 | +72.9% | +49.3% to +83.3% | 35 | 35 | +47.9% | 0 |
| latest print Q3 2011 (2012-01-06 to 2012-01-27) | 4 | +91.0% | +80.7% to +96.3% | 4 | 4 | +72.5% | 0 |
| latest print Q4 2011 (2012-02-03 to 2012-04-27) | 13 | +76.8% | +68.9% to +82.1% | 13 | 13 | +60.0% | 0 |
| latest print Q1 2012 (2012-05-04 to 2012-07-27) | 13 | +77.7% | +72.5% to +82.2% | 13 | 13 | +56.3% | 0 |
| latest print Q2 2012 (2012-08-02 to 2012-10-26) | 13 | +61.0% | +49.3% to +70.5% | 13 | 13 | +41.7% | 0 |
| latest print Q3 2012 (2012-11-02 to 2012-12-28) | 9 | +73.6% | +70.5% to +83.3% | 9 | 9 | +46.1% | 0 |
3y (52 dates with one): 52 of 52 cleared, 52 beat SPY; range +52.9% to +155.9%

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-02-01) | 5 | +68.8% | +60.4% to +71.2% | 5 | 5 | +39.1% | 0 |
| class CHEAP, legacy tier BUY (2013-02-08 to 2013-09-13) | 12 | +50.4% | +20.7% to +61.8% | 8 | 11 | +34.3% | 11 |
| class CHEAP, legacy tier ACCUMULATE (2013-03-28 to 2013-10-04) | 18 | +44.8% | +15.1% to +49.3% | 14 | 16 | +32.5% | 16 |
| class FAIR, legacy tier ACCUMULATE (2013-05-10 to 2013-12-31) | 18 | +20.8% | +17.8% to +40.6% | 5 | 11 | +25.2% | 18 |
| FY12E $1.5 (last full year, FY11) (2013-01-04 to 2013-02-01) | 5 | +68.8% | +60.4% to +71.2% | 5 | 5 | +39.1% | 0 |
| FY13E $4.68 (last full year, FY12) (2013-02-08 to 2013-12-31) | 48 | +36.5% | +15.1% to +61.8% | 27 | 38 | +30.8% | 45 |
| latest print Q3 2012 (2013-01-04 to 2013-02-01) | 5 | +68.8% | +60.4% to +71.2% | 5 | 5 | +39.1% | 0 |
| latest print Q4 2012 (2013-02-08 to 2013-04-26) | 12 | +50.4% | +47.2% to +61.8% | 12 | 12 | +31.5% | 12 |
| latest print Q1 2013 (2013-05-03 to 2013-07-26) | 13 | +41.4% | +33.8% to +48.5% | 13 | 13 | +34.2% | 13 |
| latest print Q2 2013 (2013-08-02 to 2013-10-25) | 13 | +20.7% | +15.1% to +36.5% | 2 | 7 | +31.0% | 10 |
| latest print Q3 2013 (2013-11-01 to 2013-12-31) | 10 | +20.4% | +18.2% to +23.0% | 0 | 6 | +23.0% | 10 |
3y (53 dates with one): 0 of 53 cleared, 53 beat SPY; range +31.4% to +51.8%
