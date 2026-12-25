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

# ALL 2014-2017: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 208 models were built, validated, firewalled, committed and pushed (retro/README.md, "ALL 2014-2017"). These are hypotheses, never inputs.
Tables: `python3 retro/generators/all/findings_tables.py 2014,2015,2016,2017`.

## What happened

- **CHEAP held on 45 of 45.** The median two-year return was +55.5% (+19.5% to +83.2%); 35 dates cleared the 15%/yr hurdle and all 45 beat SPY.
- **FAIR held on 67 of 72,** with a median of +18.5%.
- **RICH held on 52 of 91, and the two years differ.** In 2016 it held on 4 of 38 dates; in 2017 on 47 of 52. The median over all 91 was +20.7%.
- **No date lost money over two years.** The worst start was 2014-11-07 (+4.6%), the best 2016-01-22 (+83.2%, at $58.53).
- **2015 changed inside the year:** starts in January returned +7.3% to +12.0%, starts from August to December +52.0% to +74.4%. The stock had fallen 21.5% in between, as auto losses rose.
- The price landed in the BASE case on 105 dates and in BULL on 103, never in BEAR.

## Observations (hypotheses)

1. **The anchor worked while EPS was near a normal level.** FY14's $6.27 marked 2015's fall as CHEAP, and that held. FY15's $5.05, in a year of heavy catastrophes and rising auto claims, marked early 2016 as RICH, and that failed: the
   2010-2012 error in a milder form.
2. **RICH in 2017 held for a reason the model could not state.** $4.67 was again a low year, but the P/E of 16.6-22.4x was high enough that earnings growth did not cover the fall of the multiple. 44 of the 48 dates on $4.67 held.
3. **Within a year the scores ranked returns, across years they did not.** The rank correlation of the adjusted gap with the two-year return is +0.62, +0.79, +0.77 and +0.74 inside 2014, 2015, 2016 and 2017, and +0.27 over all 208
   dates. The proxy composite gives +0.29 to +0.50 inside the years and -0.36 over all. Changing the EPS year breaks the comparison between years.
4. **Part of that ranking is the price alone.** Inside a year with one EPS figure, a lower price raises the score. The price by itself ranks them at -0.55 to -0.89.
5. **DURABLE against CYCLICAL carried no information.** The 10-K's wording changed for two years and then changed back.
6. **Few independent observations.** The windows overlap and the market rose through most of them. CHEAP's 45 dates are about one episode, 2015 and January 2016.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier ACCUMULATE (2014-01-10 to 2014-05-02) | 15 | +23.1% | +11.9% to +25.1% | 0 | 15 | +15.5% | 13 |
| class CHEAP, legacy tier ACCUMULATE (2014-01-24 to 2014-01-31) | 2 | +22.9% | +20.2% to +22.9% | 0 | 2 | +28.9% | 2 |
| class FAIR, legacy tier WATCHLIST (2014-05-08 to 2014-12-26) | 34 | +16.4% | +4.6% to +24.3% | 0 | 24 | +6.1% | 34 |
| FY13E $4.68 (last full year, FY12) (2014-01-10 to 2014-01-31) | 4 | +20.2% | +11.9% to +22.9% | 0 | 4 | +27.0% | 4 |
| FY14E $4.81 (last full year, FY13) (2014-02-07 to 2014-12-26) | 47 | +18.4% | +4.6% to +25.1% | 0 | 37 | +8.1% | 45 |
| latest print Q3 2013 (2014-01-10 to 2014-01-31) | 4 | +20.2% | +11.9% to +22.9% | 0 | 4 | +27.0% | 4 |
| latest print Q4 2013 (2014-02-07 to 2014-05-02) | 13 | +23.5% | +18.5% to +25.1% | 0 | 13 | +15.4% | 11 |
| latest print Q1 2014 (2014-05-08 to 2014-07-25) | 12 | +19.8% | +16.7% to +24.3% | 0 | 12 | +9.1% | 12 |
| latest print Q2 2014 (2014-08-01 to 2014-10-24) | 13 | +16.3% | +12.2% to +21.8% | 0 | 11 | +5.8% | 13 |
| latest print Q3 2014 (2014-10-31 to 2014-12-26) | 9 | +9.4% | +4.6% to +11.7% | 0 | 1 | -1.7% | 9 |
3y (51 dates with one): 43 of 51 cleared, 51 beat SPY; range +43.1% to +64.3%

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2015-01-02 to 2015-01-30) | 4 | +9.3% | +7.4% to +12.0% | 0 | 0 | -4.0% | 4 |
| class RICH, legacy tier AVOID (2015-01-23 to 2015-01-23) | 1 | +7.3% | +7.3% to +7.3% | 0 | 0 | -4.6% | 1 |
| class FAIR, legacy tier BUY (2015-02-06 to 2015-04-24) | 9 | +17.7% | +13.6% to +18.9% | 0 | 6 | -1.1% | 9 |
| class CHEAP, legacy tier BUY (2015-03-06 to 2015-12-31) | 39 | +55.2% | +19.5% to +74.4% | 31 | 39 | +28.5% | 39 |
| FY14E $4.81 (last full year, FY13) (2015-01-02 to 2015-01-30) | 5 | +7.9% | +7.3% to +12.0% | 0 | 0 | -4.0% | 5 |
| FY15E $6.27 (last full year, FY14) (2015-02-06 to 2015-12-31) | 48 | +38.6% | +13.6% to +74.4% | 31 | 45 | +14.9% | 48 |
| latest print Q3 2014 (2015-01-02 to 2015-01-30) | 5 | +7.9% | +7.3% to +12.0% | 0 | 0 | -4.0% | 5 |
| latest print Q4 2014 (2015-02-06 to 2015-05-01) | 13 | +18.7% | +13.6% to +21.8% | 0 | 10 | -0.4% | 13 |
| latest print Q1 2015 (2015-05-07 to 2015-07-31) | 13 | +34.9% | +28.9% to +40.2% | 9 | 13 | +11.9% | 13 |
| latest print Q2 2015 (2015-08-05 to 2015-10-30) | 13 | +58.6% | +52.0% to +62.2% | 13 | 13 | +35.0% | 13 |
| latest print Q3 2015 (2015-11-04 to 2015-12-31) | 9 | +65.0% | +59.9% to +74.4% | 9 | 9 | +35.9% | 9 |
3y (53 dates with one): 14 of 53 cleared, 52 beat SPY; range +29.7% to +84.8%

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2016-01-08 to 2016-01-29) | 4 | +80.5% | +66.4% to +83.2% | 4 | 4 | +53.4% | 4 |
| class FAIR, legacy tier WATCHLIST (2016-02-05 to 2016-11-04) | 10 | +52.9% | +39.0% to +55.4% | 10 | 9 | +43.3% | 7 |
| class RICH, legacy tier WATCHLIST (2016-03-04 to 2016-11-11) | 17 | +47.3% | +39.0% to +53.3% | 17 | 17 | +40.2% | 0 |
| class RICH, legacy tier AVOID (2016-03-18 to 2016-12-30) | 21 | +39.4% | +11.5% to +49.4% | 14 | 17 | +37.1% | 4 |
| FY15E $6.27 (last full year, FY14) (2016-01-08 to 2016-01-29) | 4 | +80.5% | +66.4% to +83.2% | 4 | 4 | +53.4% | 4 |
| FY16E $5.05 (last full year, FY15) (2016-02-05 to 2016-12-30) | 48 | +45.7% | +11.5% to +55.4% | 41 | 43 | +40.2% | 11 |
| latest print Q3 2015 (2016-01-08 to 2016-01-29) | 4 | +80.5% | +66.4% to +83.2% | 4 | 4 | +53.4% | 4 |
| latest print Q4 2015 (2016-02-05 to 2016-04-29) | 13 | +49.4% | +43.2% to +55.4% | 13 | 12 | +40.3% | 4 |
| latest print Q1 2016 (2016-05-06 to 2016-07-29) | 13 | +43.7% | +35.6% to +47.4% | 13 | 13 | +40.1% | 0 |
| latest print Q2 2016 (2016-08-05 to 2016-10-28) | 13 | +49.0% | +39.0% to +53.3% | 13 | 13 | +40.6% | 2 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | +25.6% | +11.5% to +39.2% | 2 | 5 | +33.6% | 5 |
3y (52 dates with one): 38 of 52 cleared, 50 beat SPY; range +46.4% to +69.2%

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +18.7% | +9.2% to +25.6% | 0 | 5 | +6.2% | 47 |
| FY16E $5.05 (last full year, FY15) (2017-01-06 to 2017-01-27) | 4 | +18.4% | +16.0% to +19.4% | 0 | 1 | +27.4% | 3 |
| FY17E $4.67 (last full year, FY16) (2017-02-03 to 2017-12-29) | 48 | +18.9% | +9.2% to +25.6% | 0 | 4 | +5.9% | 44 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +18.4% | +16.0% to +19.4% | 0 | 1 | +27.4% | 3 |
| latest print Q4 2016 (2017-02-03 to 2017-04-28) | 13 | +20.5% | +17.9% to +25.6% | 0 | 1 | +15.1% | 12 |
| latest print Q1 2017 (2017-05-04 to 2017-07-28) | 13 | +18.7% | +14.3% to +21.2% | 0 | 0 | +6.4% | 13 |
| latest print Q2 2017 (2017-08-03 to 2017-10-27) | 13 | +20.2% | +14.6% to +23.3% | 0 | 3 | +3.5% | 10 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | +12.0% | +9.2% to +14.8% | 0 | 0 | -3.7% | 9 |
3y (52 dates with one): 8 of 52 cleared, 14 beat SPY; range +0.9% to +64.8%

# ALL 2018-2021: findings (HINDSIGHT)

**Everything below is hindsight too.** It was written after the 209 models were built, validated, firewalled, committed and pushed (retro/README.md, "ALL 2018-2021"). These are hypotheses, never inputs.
Tables: `python3 retro/generators/all/findings_tables.py 2018,2019,2020,2021`.

## What happened

- **CHEAP held on 77 of 152, a coin toss.** The median two-year return was +19.5%, 49 dates cleared the 15%/yr hurdle, 60 beat SPY and 41 lost money.
- **It depended on the EPS year:** 46 of 52 held on FY19's $14.03 (median +37.5%), 12 of 52 on FY17's $8.36 (+8.3%) and 19 of 48 on FY20's $17.31 (-3.3%).
- **RICH held on 42 of 57,** because the stock lagged SPY on all but 3 of those dates. No RICH date lost money, and the median return (+25.0%) was above CHEAP's.
- **The best start was CHEAP:** 2020-03-20, at $73.87, returned +88.5%, though SPY returned more. **So was the worst:** 2021-08-27, at $137.51, returned -18.6%.
- **From 2021-05-07 to 2021-10-29 CHEAP held on 3 of 26.** Auto claims costs rose faster than premiums, and 2020's earnings did not come back in the two years.
- The price landed in the BASE case on 96 dates, in BEAR on 63 and in BULL on 50. Every BEAR landing was a CHEAP date.

## Observations (hypotheses)

1. **Two peak years, one error again.** $17.31 (few accidents, large gains on shares) made the stock look cheap at 6.0-8.0x in 2021, as $7.77 did in 2008-2009 and as catastrophe years made it look rich in 2010-2012. A multi-year average of EPS, or a
   normal combined ratio, remains the test to run on other insurers.
2. **No FAIR date in four years.** EPS moved between $4.67, $8.36, $5.70, $14.03 and $17.31, so each new year threw the P/E to one side of its own range. A label that never reads the middle is following the denominator.
3. **Marks on shares in net income made this worse from 2018.** FY2018's $5.96 held a loss on shares and FY2019's $14.03 a gain. The company's own figures ($8.07 and $10.43) moved much less. They would have changed 74 classes, and whether that would have
   helped is not tested here: 52 of the 74 turn CHEAP into RICH.
4. **The scores did not rank returns.** Over the 209 dates the rank correlation with the two-year return is -0.46 for the proxy composite, -0.17 for the adjusted gap and -0.54 for the price. In 2021 the composite ranked them backwards (-0.81): it was high
   while the quarter was compared with the pandemic, and fell just before the good starts of November and December.
5. **The purchase of National General and the sale of the life business changed no class.** Even a rise of 26% in revenue does not matter to a label set by last year's EPS.
6. **CHEAP in 2020 held for the usual reason, a low price.** All 31 dates of 2020 under $100 held (+28.2% to +88.5%).
7. **Few independent observations.** The windows overlap and hold about four episodes: the slow market of 2018-2019, the fall and rebound of 2020, the claims inflation after 2021, and SPY's strong years through 2021.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-02-02) | 5 | +17.1% | +14.5% to +25.0% | 0 | 2 | -0.6% | 3 |
| class CHEAP, legacy tier BUY (2018-02-09 to 2018-12-28) | 47 | +5.8% | -16.4% to +41.1% | 6 | 6 | +10.3% | 9 |
| FY17E $4.67 (last full year, FY16) (2018-01-05 to 2018-02-02) | 5 | +17.1% | +14.5% to +25.0% | 0 | 2 | -0.6% | 3 |
| FY18E $8.36 (last full year, FY17) (2018-02-09 to 2018-12-28) | 47 | +5.8% | -16.4% to +41.1% | 6 | 6 | +10.3% | 9 |
| latest print Q3 2017 (2018-01-05 to 2018-02-02) | 5 | +17.1% | +14.5% to +25.0% | 0 | 2 | -0.6% | 3 |
| latest print Q4 2017 (2018-02-09 to 2018-04-27) | 12 | +8.5% | -16.4% to +41.1% | 3 | 6 | +10.0% | 6 |
| latest print Q1 2018 (2018-05-03 to 2018-07-27) | 13 | +8.5% | -0.4% to +18.4% | 0 | 0 | +12.2% | 0 |
| latest print Q2 2018 (2018-08-03 to 2018-10-26) | 13 | -1.0% | -5.6% to +5.6% | 0 | 0 | +3.8% | 0 |
| latest print Q3 2018 (2018-11-02 to 2018-12-28) | 9 | +20.1% | +4.5% to +38.2% | 3 | 0 | +14.1% | 3 |
3y (52 dates with one): 1 of 52 cleared, 0 beat SPY; range +11.2% to +53.3%

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2019-01-04 to 2019-02-01) | 5 | +33.6% | +27.1% to +35.8% | 3 | 0 | +15.8% | 3 |
| class RICH, legacy tier WATCHLIST (2019-02-07 to 2019-02-07) | 1 | +20.3% | +20.3% to +20.3% | 0 | 0 | +6.9% | 1 |
| class RICH, legacy tier AVOID (2019-02-15 to 2019-12-27) | 46 | +28.6% | +3.6% to +50.0% | 13 | 1 | +8.1% | 33 |
| FY18E $8.36 (last full year, FY17) (2019-01-04 to 2019-02-01) | 5 | +33.6% | +27.1% to +35.8% | 3 | 0 | +15.8% | 3 |
| FY19E $5.96 (last full year, FY18) (2019-02-07 to 2019-05-10) | 14 | +27.6% | +15.1% to +44.2% | 3 | 0 | +4.2% | 11 |
| FY19E $5.7 (last full year, FY18) (2019-05-17 to 2019-12-27) | 33 | +30.4% | +3.6% to +50.0% | 10 | 1 | +9.1% | 23 |
| latest print Q3 2018 (2019-01-04 to 2019-02-01) | 5 | +33.6% | +27.1% to +35.8% | 3 | 0 | +15.8% | 3 |
| latest print Q4 2018 (2019-02-07 to 2019-04-26) | 12 | +26.6% | +15.1% to +33.2% | 1 | 0 | +4.2% | 11 |
| latest print Q1 2019 (2019-05-03 to 2019-07-26) | 13 | +34.1% | +30.4% to +50.0% | 9 | 1 | +5.6% | 4 |
| latest print Q2 2019 (2019-08-01 to 2019-10-25) | 13 | +28.6% | +21.0% to +39.4% | 3 | 0 | +9.1% | 10 |
| latest print Q3 2019 (2019-10-31 to 2019-12-27) | 9 | +7.8% | +3.6% to +21.0% | 0 | 0 | +9.9% | 9 |
3y (52 dates with one): 7 of 52 cleared, 4 beat SPY; range +18.5% to +57.2%

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-01-31) | 5 | +9.6% | +6.5% to +13.7% | 0 | 0 | +4.7% | 5 |
| class CHEAP, legacy tier BUY (2020-02-06 to 2020-12-31) | 48 | +38.8% | +2.9% to +88.5% | 34 | 31 | +32.8% | 42 |
| FY19E $5.7 (last full year, FY18) (2020-01-03 to 2020-01-31) | 5 | +9.6% | +6.5% to +13.7% | 0 | 0 | +4.7% | 5 |
| FY20E $14.03 (last full year, FY19) (2020-02-06 to 2020-12-31) | 48 | +38.8% | +2.9% to +88.5% | 34 | 31 | +32.8% | 42 |
| latest print Q3 2019 (2020-01-03 to 2020-01-31) | 5 | +9.6% | +6.5% to +13.7% | 0 | 0 | +4.7% | 5 |
| latest print Q4 2019 (2020-02-06 to 2020-05-01) | 13 | +35.8% | +2.9% to +88.5% | 8 | 0 | +25.7% | 8 |
| latest print Q1 2020 (2020-05-07 to 2020-07-31) | 13 | +36.5% | +28.2% to +57.4% | 9 | 9 | +33.6% | 12 |
| latest print Q2 2020 (2020-08-06 to 2020-10-30) | 13 | +41.5% | +30.2% to +49.9% | 12 | 13 | +34.1% | 13 |
| latest print Q3 2020 (2020-11-06 to 2020-12-31) | 9 | +33.4% | +28.3% to +48.6% | 5 | 9 | +21.1% | 9 |
3y (53 dates with one): 3 of 53 cleared, 15 beat SPY; range +12.8% to +60.2%

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2021-01-08 to 2021-12-31) | 52 | -2.0% | -18.6% to +37.0% | 6 | 23 | +0.2% | 23 |
| FY20E $14.03 (last full year, FY19) (2021-01-08 to 2021-01-29) | 4 | +34.3% | +19.8% to +34.6% | 2 | 4 | +18.5% | 4 |
| FY21E $17.31 (last full year, FY20) (2021-02-05 to 2021-12-31) | 48 | -3.2% | -18.6% to +37.0% | 4 | 19 | -3.7% | 19 |
| latest print Q3 2020 (2021-01-08 to 2021-01-29) | 4 | +34.3% | +19.8% to +34.6% | 2 | 4 | +18.5% | 4 |
| latest print Q4 2020 (2021-02-05 to 2021-04-30) | 13 | +4.1% | -3.4% to +37.0% | 2 | 7 | +12.0% | 7 |
| latest print Q1 2021 (2021-05-07 to 2021-07-30) | 13 | -10.3% | -17.2% to -4.9% | 0 | 0 | -5.7% | 0 |
| latest print Q2 2021 (2021-08-06 to 2021-10-29) | 13 | -10.8% | -18.6% to +5.3% | 0 | 3 | -7.9% | 3 |
| latest print Q3 2021 (2021-11-05 to 2021-12-31) | 9 | +26.0% | +18.3% to +35.4% | 2 | 9 | +4.9% | 9 |
3y (52 dates with one): 25 of 52 cleared, 44 beat SPY; range +26.7% to +97.6%
