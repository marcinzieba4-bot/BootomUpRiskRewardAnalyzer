# USB retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 USB weekly dates from 2008-01-04 to 2009-12-31 (U.S. Bancorp, NYSE: USB); 2010-2013, 2014-2017, 2018-2021 and 2022-2026 follow below, then all years together. They are **labels and
hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (1e20c0e8c, a43817b4d, 979a80376), on
2026-12-25. Every date has its 6-month, 1-, 2- and 3-year horizons, dividends included. The 15%/yr hurdle is +32.2% over two years. "Call held"
is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The tables come from
`retro/generators/usb/findings_tables.py 2008,2009`.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2008-01-04 to 2008-12-31) | 14 | -12.2% | -24.0% to +14.6% | 0 | 3 | -21.4% | 3 |
| class FAIR, legacy tier WATCHLIST (2008-01-16 to 2008-10-17) | 22 | -19.0% | -28.4% to -12.1% | 0 | 0 | -33.1% | 19 |
| class RICH, legacy tier AVOID (2008-03-20 to 2008-10-03) | 5 | -35.9% | -36.9% to -18.8% | 0 | 0 | -33.7% | 5 |
| class CHEAP, legacy tier WATCHLIST (2008-05-09 to 2008-05-16) | 2 | -20.3% | -20.5% to -20.3% | 0 | 0 | -32.5% | 0 |
| class CHEAP, legacy tier BUY (2008-06-27 to 2008-11-21) | 4 | -2.6% | -16.8% to +13.8% | 0 | 1 | -8.2% | 1 |
| class FAIR, legacy tier ACCUMULATE (2008-07-25 to 2008-07-25) | 1 | -14.0% | -14.0% to -14.0% | 0 | 0 | -17.5% | 1 |
| class RICH, legacy tier ACCUMULATE (2008-10-22 to 2008-11-28) | 3 | -8.3% | -13.3% to -1.2% | 0 | 0 | -11.9% | 3 |
| class RICH, legacy tier WATCHLIST (2008-10-31 to 2008-12-05) | 2 | -11.7% | -16.2% to -11.7% | 0 | 0 | -16.9% | 2 |
| FY07E $2.61 (2008-01-04 to 2008-01-11) | 2 | -12.2% | -15.8% to -12.2% | 0 | 2 | -34.3% | 2 |
| FY08E $2.43 (2008-01-16 to 2008-12-31) | 51 | -17.4% | -36.9% to +14.6% | 0 | 2 | -26.8% | 32 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -12.2% | -15.8% to -12.2% | 0 | 2 | -34.3% | 2 |
| latest print Q4 2007 (2008-01-16 to 2008-04-11) | 13 | -17.2% | -23.0% to -12.1% | 0 | 0 | -37.4% | 13 |
| latest print Q1 2008 (2008-04-16 to 2008-07-11) | 13 | -18.2% | -24.0% to -2.6% | 0 | 1 | -29.8% | 3 |
| latest print Q2 2008 (2008-07-16 to 2008-10-17) | 14 | -26.0% | -36.9% to -9.5% | 0 | 1 | -23.9% | 11 |
| latest print Q3 2008 (2008-10-22 to 2008-12-31) | 11 | -1.2% | -16.2% to +14.6% | 0 | 0 | -8.8% | 5 |
3y (53 dates with one): 0 of 53 cleared, 1 beat SPY; range -33.2% to +18.3%

1-year total returns: -65.9% to 5.9%. 2-year return less SPY: -60.7 to 6.5 points.
Deepest fall inside the two years: -76.8% to -65.1%.

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-04-03) | 13 | +95.1% | +18.5% to +211.1% | 12 | 11 | +73.0% | 12 |
| class CHEAP, legacy tier ACCUMULATE (2009-04-09 to 2009-12-31) | 15 | +19.4% | +7.4% to +56.2% | 5 | 4 | +12.3% | 8 |
| class RICH, legacy tier ACCUMULATE (2009-04-17 to 2009-07-17) | 7 | +40.8% | +35.1% to +46.4% | 7 | 0 | +38.0% | 0 |
| class RICH, legacy tier WATCHLIST (2009-05-08 to 2009-06-12) | 3 | +33.5% | +25.0% to +34.9% | 2 | 0 | +29.1% | 1 |
| class FAIR, legacy tier ACCUMULATE (2009-07-23 to 2009-07-23) | 1 | +41.4% | +41.4% to +41.4% | 1 | 0 | +28.9% | 1 |
| class FAIR, legacy tier WATCHLIST (2009-07-31 to 2009-10-22) | 9 | +3.2% | -5.3% to +30.4% | 0 | 0 | +13.9% | 5 |
| class RICH, legacy tier AVOID (2009-08-07 to 2009-10-16) | 4 | +8.2% | +4.4% to +8.3% | 0 | 0 | +9.9% | 4 |
| FY08E $2.43 (2009-01-09 to 2009-01-16) | 2 | +51.6% | +18.5% to +51.6% | 1 | 0 | +33.2% | 1 |
| FY09E $1.61 (2009-01-22 to 2009-12-31) | 50 | +34.9% | -5.3% to +211.1% | 26 | 15 | +29.1% | 30 |
| latest print Q3 2008 (2009-01-09 to 2009-01-16) | 2 | +51.6% | +18.5% to +51.6% | 1 | 0 | +33.2% | 1 |
| latest print Q4 2008 (2009-01-22 to 2009-04-17) | 13 | +95.1% | +42.0% to +211.1% | 13 | 11 | +73.0% | 12 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +40.8% | +25.0% to +56.2% | 12 | 1 | +38.4% | 5 |
| latest print Q2 2009 (2009-07-23 to 2009-10-16) | 13 | +4.5% | -5.3% to +41.4% | 1 | 0 | +12.6% | 9 |
| latest print Q3 2009 (2009-10-22 to 2009-12-31) | 11 | +13.1% | +2.6% to +24.5% | 0 | 3 | +8.9% | 4 |
3y (52 dates with one): 38 of 52 cleared, 51 beat SPY; range +30.4% to +231.9%

1-year total returns: -6.2% to 188.0%. 2-year return less SPY: -29.2 to 112.5 points.
Deepest fall inside the two years: -60.5% to -26.7%.

## What the labels suggest (hypotheses only)

- **The price level decided the outcome, not the class.** The rank correlation of the price with the two-year return is -0.94; of the distance
  to the panic floor -0.54 (-0.72 inside 2008, -0.87 inside 2009); of the model-against-market gap -0.15. CHEAP held on 24 of
  48 dates, FAIR on 26 of 33, RICH on 15 of 24.
- **Far under the floor was the useful zone.** At 10% or more under it (12 dates, 2008-11-21 to 2009-03-27) the median two-year return was +96%,
  10 cleared the hurdle and 9 beat SPY. From there up to 10% above it, 17 of 33 cleared the hurdle but only 7 beat SPY. More than 10% above it, none of
  60 cleared it.
- **The tier did better than the class.** BUY held on 13 of 17 dates (median +74%) and AVOID on all 9; ACCUMULATE on 16 of 41.
- **The spring 2008 CHEAP calls failed on revenue that included a one-off.** From 2008-04-16 to 2008-07-16 the 12 CHEAP dates had a median of -18% and 2
  held. BASE growth was +15% a year there on Q1 2008's revenue, which carried the $492 million Visa gain.
- **RICH near the floor was wrong in 2009.** From 2009-04-17 to 2009-07-17 ten dates were RICH within 16% of the floor on the lowest signal reading
  (1.30). Their median was +39%, 9 cleared the hurdle, and only 1 call held. None beat SPY, so it was the market's rebound as much as the bank's.
- **The signals read backwards.** The proxy composite's rank correlation with the two-year return is -0.63: credit costs were worst when the
  price was lowest. The late-2009 CHEAP calls came with a better reading (2.40) and held on 3 of 10 dates.
- **The dividend cut marked the low.** The first weekly date after it (2009-03-06, $8.82) had the best two-year return, +211%.

**What could be used from this, once tested elsewhere:** for a bank that stays profitable through a credit downturn, the distance under the floor
may say more than the class or the credit signals, and revenue growth that includes a large one-off gain should not carry a CHEAP call alone. These
are observations on one stock through one crash with overlapping windows (two or three independent observations at most). It also survived, which
the choice of stocks Yahoo still prices guarantees. They are not evidence for a rule.

# 2010-2013 (209 dates, 2010-01-08 to 2013-12-31)

Scored on 2026-12-25, only after the models (e4c9631b0c), the sensitivity script and the README section with every check result (58bde9d00f)
were committed and pushed. Every date has its 6-month, 1-, 2- and 3-year horizons. The same warnings hold: labels and hypotheses, never inputs.
Tables from `findings_tables.py 2010,2011,2012,2013`.

### 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier WATCHLIST (2010-01-08 to 2010-01-08) | 1 | +17.5% | +17.5% to +17.5% | 0 | 1 | +4.8% | 1 |
| class FAIR, legacy tier WATCHLIST (2010-01-15 to 2010-01-15) | 1 | +20.8% | +20.8% to +20.8% | 0 | 1 | +3.2% | 1 |
| class RICH, legacy tier AVOID (2010-01-21 to 2010-12-31) | 50 | +32.6% | +13.9% to +62.3% | 25 | 38 | +17.5% | 12 |
| FY09E $1.61 (2010-01-08 to 2010-01-15) | 2 | +20.8% | +17.5% to +20.8% | 0 | 2 | +4.8% | 2 |
| FY10E $0.97 (2010-01-21 to 2010-12-31) | 50 | +32.6% | +13.9% to +62.3% | 25 | 38 | +17.5% | 12 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | +20.8% | +17.5% to +20.8% | 0 | 2 | +4.8% | 2 |
| latest print Q4 2009 (2010-01-21 to 2010-04-16) | 13 | +19.6% | +13.9% to +27.7% | 0 | 2 | +1.2% | 11 |
| latest print Q1 2010 (2010-04-21 to 2010-07-16) | 13 | +31.8% | +15.0% to +52.8% | 6 | 12 | +15.2% | 1 |
| latest print Q2 2010 (2010-07-22 to 2010-10-15) | 13 | +54.2% | +45.4% to +62.3% | 13 | 13 | +29.1% | 0 |
| latest print Q3 2010 (2010-10-21 to 2010-12-31) | 11 | +33.6% | +22.2% to +51.4% | 6 | 11 | +24.7% | 0 |

3y (52 dates with one): 33 of 52 cleared, 36 beat SPY; range +22.2% to +78.2%

1-year total returns: -9.0% to 22.8%. 2-year return less SPY: -13.4 to 31.7 points.
Deepest fall inside the two years: -29.2% to -29.2%.

### 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-12-30) | 45 | +44.9% | +23.2% to +69.7% | 34 | 45 | +30.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2011-08-12 to 2011-09-09) | 4 | +73.9% | +71.2% to +76.2% | 4 | 4 | +55.9% | 0 |
| class CHEAP, legacy tier WATCHLIST (2011-08-19 to 2011-08-19) | 1 | +85.4% | +85.4% to +85.4% | 1 | 1 | +65.9% | 1 |
| class FAIR, legacy tier AVOID (2011-09-23 to 2011-10-07) | 2 | +67.2% | +61.6% to +67.2% | 2 | 2 | +48.3% | 2 |
| FY10E $0.97 (2011-01-07 to 2011-01-14) | 2 | +31.1% | +27.0% to +31.1% | 0 | 2 | +21.8% | 0 |
| FY11E $1.73 (2011-01-20 to 2011-12-30) | 50 | +51.8% | +23.2% to +85.4% | 41 | 50 | +33.3% | 3 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | +31.1% | +27.0% to +31.1% | 0 | 2 | +21.8% | 0 |
| latest print Q4 2010 (2011-01-20 to 2011-04-15) | 13 | +29.8% | +23.2% to +33.8% | 4 | 13 | +20.0% | 0 |
| latest print Q1 2011 (2011-04-20 to 2011-07-15) | 13 | +44.9% | +34.2% to +57.5% | 13 | 13 | +32.3% | 0 |
| latest print Q2 2011 (2011-07-21 to 2011-10-14) | 13 | +65.2% | +43.3% to +85.4% | 13 | 13 | +47.9% | 3 |
| latest print Q3 2011 (2011-10-20 to 2011-12-30) | 11 | +57.1% | +51.1% to +69.7% | 11 | 11 | +36.2% | 0 |

3y (52 dates with one): 49 of 52 cleared, 52 beat SPY; range +49.6% to +115.1%

1-year total returns: 4.0% to 64.2%. 2-year return less SPY: 3.4 to 33.7 points.
Deepest fall inside the two years: -29.2% to -11.3%.

### 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2012-01-06 to 2012-12-28) | 38 | +36.5% | +19.8% to +52.3% | 23 | 6 | +21.5% | 15 |
| class CHEAP, legacy tier WATCHLIST (2012-01-19 to 2012-02-10) | 3 | +43.9% | +38.5% to +51.0% | 3 | 3 | +26.3% | 3 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-27 to 2012-01-27) | 1 | +49.7% | +49.7% to +49.7% | 1 | 1 | +30.6% | 1 |
| class FAIR, legacy tier WATCHLIST (2012-02-17 to 2012-06-08) | 7 | +47.5% | +40.7% to +48.3% | 7 | 4 | +27.8% | 7 |
| class FAIR, legacy tier AVOID (2012-04-13 to 2012-05-25) | 3 | +36.6% | +34.0% to +39.5% | 3 | 0 | +22.9% | 3 |
| FY11E $1.73 (2012-01-06 to 2012-01-13) | 2 | +52.3% | +46.2% to +52.3% | 2 | 2 | +29.5% | 0 |
| FY12E $2.46 (2012-01-19 to 2012-12-28) | 50 | +39.5% | +19.8% to +51.0% | 35 | 12 | +23.2% | 29 |
| latest print Q3 2011 (2012-01-06 to 2012-01-13) | 2 | +52.3% | +46.2% to +52.3% | 2 | 2 | +29.5% | 0 |
| latest print Q4 2011 (2012-01-19 to 2012-04-13) | 13 | +43.9% | +36.5% to +51.0% | 13 | 12 | +25.1% | 9 |
| latest print Q1 2012 (2012-04-18 to 2012-07-13) | 13 | +40.3% | +29.3% to +48.3% | 11 | 0 | +23.8% | 7 |
| latest print Q2 2012 (2012-07-19 to 2012-10-12) | 13 | +29.5% | +24.2% to +32.9% | 2 | 0 | +19.6% | 11 |
| latest print Q3 2012 (2012-10-18 to 2012-12-28) | 11 | +42.6% | +19.8% to +49.4% | 9 | 0 | +29.0% | 2 |

3y (52 dates with one): 13 of 52 cleared, 7 beat SPY; range +25.0% to +65.0%

1-year total returns: 4.6% to 30.2%. 2-year return less SPY: -18.6 to 9.8 points.
Deepest fall inside the two years: -11.3% to -9.3%.

### 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2013-01-04 to 2013-12-31) | 51 | +27.9% | +10.6% to +40.5% | 17 | 4 | +19.4% | 33 |
| class FAIR, legacy tier WATCHLIST (2013-01-17 to 2013-04-17) | 2 | +36.9% | +32.4% to +36.9% | 2 | 0 | +32.1% | 2 |
| FY12E $2.46 (2013-01-04 to 2013-01-11) | 2 | +40.5% | +33.8% to +40.5% | 2 | 0 | +26.6% | 0 |
| FY13E $2.84 (2013-01-17 to 2013-12-31) | 51 | +27.9% | +10.6% to +39.1% | 17 | 4 | +19.4% | 35 |
| latest print Q3 2012 (2013-01-04 to 2013-01-11) | 2 | +40.5% | +33.8% to +40.5% | 2 | 0 | +26.6% | 0 |
| latest print Q4 2012 (2013-01-17 to 2013-04-12) | 13 | +36.2% | +31.0% to +39.1% | 11 | 0 | +25.7% | 3 |
| latest print Q1 2013 (2013-04-17 to 2013-07-12) | 13 | +30.8% | +20.5% to +36.9% | 6 | 4 | +22.9% | 8 |
| latest print Q2 2013 (2013-07-18 to 2013-10-11) | 13 | +19.8% | +13.9% to +28.9% | 0 | 0 | +17.2% | 12 |
| latest print Q3 2013 (2013-10-17 to 2013-12-31) | 12 | +16.7% | +10.6% to +19.9% | 0 | 0 | +11.7% | 12 |

3y (53 dates with one): 0 of 53 cleared, 11 beat SPY; range +14.3% to +40.0%

1-year total returns: 7.1% to 30.8%. 2-year return less SPY: -10.0 to 2.6 points.
Deepest fall inside the two years: -13.6% to -11.1%.

## What the labels of 2010-2013 suggest (hypotheses only)

- **RICH was mostly wrong.** All 209 two-year returns were positive (+10.6% to +85.4%, median +34%). The 184 RICH calls held on 60 dates: 99
  cleared the hurdle and 93 beat SPY. In 2011 none of 45 held. They held most in 2013 (33 of 51), when the price was highest.
- **The few cheaper calls did better.** CHEAP held on all 6 dates (median +47%, all beat SPY) and FAIR on 15 of 19 (median +48%). Four of the six CHEAP
  dates are one stretch of January and February 2012, so this is two or three observations.
- **Trough earnings misled.** While FY2009's $0.97 stood as the current EPS (52 dates, 2010-01-21 to 2011-01-14), every date was RICH at more than twice
  the floor. 25 cleared the hurdle, 40 beat SPY and 12 calls held.
- **The BEAR price carried the class.** It repeats the decade's worst EPS year on every date, and no two-year window here came near it: 202 landed nearest
  BULL and 7 nearest BASE.
- **Lower price, better return, again.** The rank correlation of the price with the two-year return is -0.57 over the range and -0.81 to -0.89
  inside each year; of the stock's own P/E percentile -0.61 to -0.78 inside each year. Against SPY the P/E percentile kept that sign in 2010-2012 (-0.70
  to -0.74) and faded in 2013 (-0.15).
- **The model-against-market gap was unsteady:** +0.29 over the range, from -0.35 (2010) to +0.87 (2013).
- **The distance to the floor worked at the near end only.** Within 10% above it 25 of 27 dates cleared the hurdle (11 beat SPY); from 10% to 25%, 37
  of 72; from 25% to 50%, 34 of 56; above 50%, 26 of 54. This reverses 2008-2009, when none of 60 dates more than 10% above the floor cleared it.
- **The stock led SPY early and trailed it later:** 40 of 52 dates beat it in 2010, all 52 in 2011, 14 of 52 in 2012, 4 of 53 in 2013.

**What could be used from this, once tested elsewhere:** after a credit downturn, a RICH class that rests on trough EPS and on a repeat of the worst year
may say little for a bank that stayed profitable; the stock's P/E percentile inside its own year ranked returns better than the class did. These are
observations on one surviving stock in one rising market, with overlapping windows (about two to four independent observations). They are not
evidence for a rule.

# 2014-2017 (208 dates, 2014-01-10 to 2017-12-29)

Scored on 2026-12-25, only after the models (0f06802e72) and the README section with every check result (8423a05dac) were committed and pushed. Every
date has its 6-month, 1-, 2- and 3-year horizons. The same warnings hold: labels and hypotheses, never inputs. Tables from
`findings_tables.py 2014,2015,2016,2017`.

### 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 51 | +5.8% | -6.7% to +22.2% | 0 | 7 | +0.1% | 43 |
| FY13E $2.84 (2014-01-10 to 2014-01-17) | 2 | +1.6% | -1.0% to +1.6% | 0 | 0 | +5.6% | 2 |
| FY14E $3 (2014-01-23 to 2014-12-26) | 49 | +6.5% | -6.7% to +22.2% | 0 | 7 | -0.1% | 41 |
| latest print Q3 2013 (2014-01-10 to 2014-01-17) | 2 | +1.6% | -1.0% to +1.6% | 0 | 0 | +5.6% | 2 |
| latest print Q4 2013 (2014-01-23 to 2014-04-11) | 12 | +1.5% | +0.3% to +5.8% | 0 | 0 | +4.5% | 12 |
| latest print Q1 2014 (2014-04-17 to 2014-07-11) | 13 | +5.3% | -6.7% to +12.0% | 0 | 0 | -0.1% | 13 |
| latest print Q2 2014 (2014-07-17 to 2014-10-17) | 14 | +8.4% | +2.9% to +14.4% | 0 | 0 | +0.1% | 14 |
| latest print Q3 2014 (2014-10-23 to 2014-12-26) | 10 | +16.1% | +7.2% to +22.2% | 0 | 7 | -4.3% | 2 |

3y (51 dates with one): 0 of 51 cleared, 26 beat SPY; range +25.0% to +44.8%

1-year total returns: -4.1% to 13.4%. 2-year return less SPY: -14.8 to 6.1 points.
Deepest fall inside the two years: -18.6% to -13.7%.

### 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 53 | +25.5% | +18.2% to +38.4% | 9 | 33 | +9.5% | 14 |
| FY14E $3 (2015-01-02 to 2015-01-16) | 3 | +23.7% | +19.2% to +29.5% | 0 | 3 | +0.4% | 0 |
| FY15E $3.08 (2015-01-22 to 2015-12-31) | 50 | +25.6% | +18.2% to +38.4% | 9 | 30 | +9.6% | 14 |
| latest print Q3 2014 (2015-01-02 to 2015-01-16) | 3 | +23.7% | +19.2% to +29.5% | 0 | 3 | +0.4% | 0 |
| latest print Q4 2014 (2015-01-22 to 2015-04-10) | 12 | +26.1% | +20.9% to +31.1% | 0 | 12 | +2.1% | 0 |
| latest print Q1 2015 (2015-04-16 to 2015-07-10) | 13 | +22.9% | +18.8% to +25.6% | 0 | 12 | +8.9% | 1 |
| latest print Q2 2015 (2015-07-16 to 2015-10-09) | 13 | +27.0% | +18.2% to +36.5% | 5 | 2 | +18.2% | 8 |
| latest print Q3 2015 (2015-10-16 to 2015-12-31) | 12 | +30.8% | +22.8% to +38.4% | 4 | 4 | +23.3% | 5 |

3y (53 dates with one): 0 of 53 cleared, 1 beat SPY; range +8.7% to +45.5%

1-year total returns: -11.0% to 25.7%. 2-year return less SPY: -5.8 to 12.6 points.
Deepest fall inside the two years: -18.6% to -12.2%.

### 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 52 | +29.5% | -9.9% to +51.6% | 15 | 2 | +25.1% | 37 |
| FY15E $3.08 (2016-01-08 to 2016-01-08) | 1 | +45.2% | +45.2% to +45.2% | 1 | 0 | +33.0% | 0 |
| FY16E $3.16 (2016-01-15 to 2016-12-30) | 51 | +28.7% | -9.9% to +51.6% | 14 | 2 | +25.0% | 37 |
| latest print Q3 2015 (2016-01-08 to 2016-01-08) | 1 | +45.2% | +45.2% to +45.2% | 1 | 0 | +33.0% | 0 |
| latest print Q4 2015 (2016-01-15 to 2016-04-15) | 14 | +42.1% | +26.2% to +51.6% | 11 | 2 | +32.6% | 3 |
| latest print Q1 2016 (2016-04-21 to 2016-07-08) | 12 | +29.5% | +23.0% to +33.1% | 1 | 0 | +26.9% | 11 |
| latest print Q2 2016 (2016-07-15 to 2016-10-14) | 14 | +28.7% | +24.2% to +33.8% | 2 | 0 | +23.6% | 12 |
| latest print Q3 2016 (2016-10-20 to 2016-12-30) | 11 | +13.7% | -9.9% to +24.9% | 0 | 0 | +7.1% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +21.7% to +44.3%

1-year total returns: 6.5% to 43.0%. 2-year return less SPY: -22.4 to 1.9 points.
Deepest fall inside the two years: -24.7% to -11.9%.

### 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +6.5% | -3.8% to +21.3% | 0 | 0 | -0.9% | 52 |
| FY16E $3.16 (2017-01-06 to 2017-01-13) | 2 | -3.4% | -3.8% to -3.4% | 0 | 0 | +2.0% | 2 |
| FY17E $3.24 (2017-01-19 to 2017-12-29) | 50 | +6.6% | -3.4% to +21.3% | 0 | 0 | -1.5% | 50 |
| latest print Q3 2016 (2017-01-06 to 2017-01-13) | 2 | -3.4% | -3.8% to -3.4% | 0 | 0 | +2.0% | 2 |
| latest print Q4 2016 (2017-01-19 to 2017-04-13) | 13 | -1.0% | -3.4% to +5.7% | 0 | 0 | -3.5% | 13 |
| latest print Q1 2017 (2017-04-20 to 2017-07-14) | 13 | +6.2% | +2.9% to +8.3% | 0 | 0 | -0.0% | 13 |
| latest print Q2 2017 (2017-07-20 to 2017-10-13) | 13 | +8.3% | +3.0% to +14.2% | 0 | 0 | -1.5% | 13 |
| latest print Q3 2017 (2017-10-19 to 2017-12-29) | 11 | +14.9% | +8.0% to +21.3% | 0 | 0 | -3.0% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -32.9% to +20.4%

1-year total returns: -15.8% to 13.6%. 2-year return less SPY: -27.1 to -2.2 points.
Deepest fall inside the two years: -24.7% to -24.7%.

## What the labels of 2014-2017 suggest (hypotheses only)

- **RICH held on 146 of 208 dates.** The median two-year return was +17% (range -10% to +52%), 7 points behind SPY; 24 dates cleared the hurdle and 42 beat
  SPY. By year it held on 43 of 51, 14 of 53, 37 of 52 and 52 of 52. In 2010-2013 the same class held on 60 of 184.
- **One class on every date carries no information inside the range.** An AVOID that never changes can only be right or wrong with the period. The
  ranking inside it is what can be compared.
- **The stock's own multiple ranked the returns.** The rank correlation of its P/E percentile with the two-year return is -0.70 (-0.48 against SPY). It
  worked in 2015 (-0.75) and 2016 (-0.83), barely in 2017 (-0.32) and not in 2014 (-0.06). At the 75th percentile or above (90 dates) the median was +8%,
  none cleared the hurdle and 16 beat SPY.
- **Near the floor was better in return, not against the market.** Within 15% above it (24 dates, 2015-11-13 to 2016-10-14) the median was +33% and 14
  cleared the hurdle, but only 2 beat SPY. At 30% or more above it (90 dates) the median was +8% and none cleared.
- **The model-against-market gap worked here:** +0.65 over the range and positive in every year (+0.23 to +0.56). It was +0.29 in 2010-2013.
- **Prices above the BULL scenario were a good warning.** On those 15 dates (2016-12-09 to 2017-03-24) the median was -2%, 22 points behind SPY, and none beat it.
- **The credit signals said little:** the proxy composite's rank correlation is +0.12.
- **BEAR was never near.** The two-year return landed nearest BULL on 156 dates and BASE on 52.

**What could be used from this, once tested elsewhere:** for a steady bank, its own P/E percentile and a price above the BULL scenario may say more
than the class, which the slump of 2008-2009 holds at RICH. The practical reading would be to avoid buying in the top quarter of the stock's own range, and not to
expect a purchase near the floor to beat the market. These are observations on one surviving stock with overlapping windows (about two to four
independent observations). They are not evidence for a rule.

# 2018-2021 (209 dates, 2018-01-05 to 2021-12-31)

Scored on 2026-12-25, only after the models (14b77c52d5) and the README section with every check result (165f35e370) were committed and pushed. Every
date has its 6-month, 1-, 2- and 3-year horizons. The same warnings hold: labels and hypotheses, never inputs. Tables from
`findings_tables.py 2018,2019,2020,2021`.

### 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | -21.0% | -35.3% to +11.0% | 0 | 0 | -5.1% | 52 |
| FY17E $3.24 (2018-01-05 to 2018-01-12) | 2 | +11.0% | +4.6% to +11.0% | 0 | 0 | -3.2% | 2 |
| FY18E $3.42 (2018-01-18 to 2018-12-28) | 50 | -21.4% | -35.3% to +9.5% | 0 | 0 | -5.1% | 50 |
| latest print Q3 2017 (2018-01-05 to 2018-01-12) | 2 | +11.0% | +4.6% to +11.0% | 0 | 0 | -3.2% | 2 |
| latest print Q4 2017 (2018-01-18 to 2018-04-13) | 13 | -4.4% | -35.3% to +7.1% | 0 | 0 | +0.6% | 13 |
| latest print Q1 2018 (2018-04-19 to 2018-07-13) | 13 | -21.7% | -29.3% to -10.6% | 0 | 0 | -1.3% | 13 |
| latest print Q2 2018 (2018-07-19 to 2018-10-12) | 13 | -24.5% | -28.7% to -15.4% | 0 | 0 | -14.1% | 13 |
| latest print Q3 2018 (2018-10-18 to 2018-12-28) | 11 | -13.5% | -18.8% to +9.5% | 0 | 0 | -17.3% | 11 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -14.3% to +36.2%

1-year total returns: -14.4% to 37.4%. 2-year return less SPY: -53.5 to -10.8 points.
Deepest fall inside the two years: -52.3% to -21.6%.

### 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-01-11) | 2 | +10.9% | +5.4% to +10.9% | 0 | 0 | -13.5% | 2 |
| class FAIR, legacy tier WATCHLIST (2019-01-17 to 2019-02-15) | 4 | +0.2% | -10.3% to +3.8% | 0 | 0 | -21.5% | 0 |
| class FAIR, legacy tier AVOID (2019-01-25 to 2019-01-25) | 1 | -4.6% | -4.6% to -4.6% | 0 | 0 | -22.0% | 0 |
| class CHEAP, legacy tier BUY (2019-02-22 to 2019-11-01) | 37 | +16.2% | +3.8% to +27.7% | 0 | 0 | -12.5% | 0 |
| class RICH, legacy tier BUY (2019-11-08 to 2019-11-15) | 2 | +8.8% | +8.1% to +8.8% | 0 | 0 | -7.4% | 2 |
| class RICH, legacy tier ACCUMULATE (2019-11-22 to 2019-12-27) | 6 | +0.7% | -2.5% to +3.9% | 0 | 0 | -7.6% | 6 |
| FY18E $3.42 (2019-01-04 to 2019-01-11) | 2 | +10.9% | +5.4% to +10.9% | 0 | 0 | -13.5% | 2 |
| FY19E $4.14 (2019-01-17 to 2019-12-27) | 50 | +13.5% | -10.3% to +27.7% | 0 | 0 | -11.6% | 8 |
| latest print Q3 2018 (2019-01-04 to 2019-01-11) | 2 | +10.9% | +5.4% to +10.9% | 0 | 0 | -13.5% | 2 |
| latest print Q4 2018 (2019-01-17 to 2019-04-12) | 13 | +5.7% | -10.3% to +21.4% | 0 | 0 | -22.0% | 0 |
| latest print Q1 2019 (2019-04-18 to 2019-07-12) | 13 | +17.1% | +13.5% to +27.7% | 0 | 0 | -12.9% | 0 |
| latest print Q2 2019 (2019-07-18 to 2019-10-11) | 13 | +14.4% | +3.8% to +22.0% | 0 | 0 | -6.8% | 0 |
| latest print Q3 2019 (2019-10-17 to 2019-12-27) | 11 | +3.9% | -2.5% to +16.3% | 0 | 0 | -7.4% | 8 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -21.0% to +41.5%

1-year total returns: -37.3% to 28.3%. 2-year return less SPY: -53.8 to -22.3 points.
Deepest fall inside the two years: -52.3% to -51.6%.

### 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2020-01-03 to 2020-02-21) | 4 | +11.3% | +3.8% to +20.8% | 0 | 0 | +4.7% | 4 |
| class CHEAP, legacy tier BUY (2020-01-10 to 2020-12-31) | 48 | +34.4% | +0.6% to +84.1% | 25 | 26 | +46.3% | 33 |
| class FAIR, legacy tier BUY (2020-02-07 to 2020-02-07) | 1 | +15.4% | +15.4% to +15.4% | 0 | 0 | +5.2% | 0 |
| FY19E $4.14 (2020-01-03 to 2020-01-10) | 2 | +14.3% | +3.8% to +14.3% | 0 | 0 | -0.3% | 1 |
| FY20E $4.16 (2020-01-16 to 2020-12-31) | 51 | +31.3% | +0.6% to +84.1% | 25 | 26 | +44.7% | 36 |
| latest print Q3 2019 (2020-01-03 to 2020-01-10) | 2 | +14.3% | +3.8% to +14.3% | 0 | 0 | -0.3% | 1 |
| latest print Q4 2019 (2020-01-16 to 2020-04-09) | 13 | +29.2% | +11.0% to +84.1% | 6 | 0 | +24.7% | 9 |
| latest print Q1 2020 (2020-04-16 to 2020-07-10) | 13 | +48.9% | +25.8% to +76.8% | 11 | 11 | +59.6% | 12 |
| latest print Q2 2020 (2020-07-16 to 2020-10-09) | 13 | +34.4% | +11.8% to +48.1% | 8 | 13 | +46.7% | 13 |
| latest print Q3 2020 (2020-10-15 to 2020-12-31) | 12 | +8.5% | +0.6% to +19.2% | 0 | 2 | +17.4% | 2 |

3y (53 dates with one): 0 of 53 cleared, 0 beat SPY; range -14.6% to +31.5%

1-year total returns: -17.5% to 107.3%. 2-year return less SPY: -47.9 to 25.5 points.
Deepest fall inside the two years: -50.6% to -23.2%.

### 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY (2021-01-08 to 2021-01-08) | 1 | +1.3% | +1.3% to +1.3% | 0 | 0 | -1.0% | 1 |
| class FAIR, legacy tier BUY (2021-01-15 to 2021-01-15) | 1 | +5.3% | +5.3% to +5.3% | 0 | 0 | +0.2% | 1 |
| class RICH, legacy tier AVOID (2021-01-21 to 2021-12-31) | 50 | -31.4% | -47.0% to +22.5% | 0 | 4 | -28.1% | 46 |
| FY20E $4.16 (2021-01-08 to 2021-01-15) | 2 | +5.3% | +1.3% to +5.3% | 0 | 0 | +0.2% | 2 |
| FY21E $3.06 (2021-01-21 to 2021-12-31) | 50 | -31.4% | -47.0% to +22.5% | 0 | 4 | -28.1% | 46 |
| latest print Q3 2020 (2021-01-08 to 2021-01-15) | 2 | +5.3% | +1.3% to +5.3% | 0 | 0 | +0.2% | 2 |
| latest print Q4 2020 (2021-01-21 to 2021-04-09) | 12 | +2.6% | -33.7% to +22.5% | 0 | 4 | -5.2% | 8 |
| latest print Q1 2021 (2021-04-16 to 2021-07-09) | 13 | -38.2% | -47.0% to -32.1% | 0 | 0 | -27.9% | 13 |
| latest print Q2 2021 (2021-07-16 to 2021-10-08) | 13 | -28.1% | -42.8% to -22.0% | 0 | 0 | -29.2% | 13 |
| latest print Q3 2021 (2021-10-15 to 2021-12-31) | 12 | -28.1% | -44.7% to -12.5% | 0 | 0 | -34.5% | 12 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -26.6% to +13.2%

1-year total returns: -32.5% to 39.6%. 2-year return less SPY: -48.7 to 9.6 points.
Deepest fall inside the two years: -54.7% to -38.7%.

## What the labels of 2018-2021 suggest (hypotheses only)

- **RICH held on 113 of 117 dates, CHEAP on 33 of 85.** The median two-year return was -24% after RICH, +19% after CHEAP and 0% on the 7 FAIR dates. Over
  the whole range the stock lost to SPY by a median of 31 points; 30 of 209 dates beat it.
- **CHEAP worked only under the EPP floor.** All 33 dates that held come from the 41 below the floor (2020-03-06 to 2020-12-18): median +38%, 25 cleared the
  hurdle, 26 beat SPY. The 44 CHEAP dates above the floor all failed (median +15%).
- **The CHEAP of 2019 came from the calendar.** The class turned when the FY2018 10-K dropped 2008 from the history, at the same price. None of the 37 dates cleared the
  hurdle or beat SPY: the two-year windows ran through the pandemic, and SPY led by 22 to 48 points.
- **The tier BUY on every 2020 date hid two groups.** The 8 dates to 2020-02-21 had a median of +13% and none cleared the hurdle; the rest came at
  $31 to $47.
- **The RICH of 2021 was right for a reason the model does not hold.** FY2020's $3.06 made the multiple look high. Earnings then rose, and the loss came in 2022 and
  in the banking stress of March 2023, which no input here speaks of. The four misses are the first four dates (January and February 2021).
- **Price and P/E percentile ranked the returns:** the rank correlation of the P/E percentile with the two-year return is -0.84 over the range (-0.91 in 2020, -0.76 in
  2021, -0.40 in 2019, +0.14 in 2018); against SPY it is -0.50. At the 75th percentile or above (90 dates) the median was -24%, none cleared and 4 beat SPY.
- **The model-against-market gap** ranks at +0.80 over the range, but -0.41 in 2018 and 0.02 in 2021: it sorted the periods, not the weeks inside them.
- **Prices above the BULL scenario were again a warning:** 49 dates, median -32%, none cleared and none beat SPY.
- **A negative ratio B (price under the BEAR price)** marked the 36 best dates: median +39%, 26 beat SPY.
- **The two-year return landed** nearest BASE on 155 dates, BEAR on 40 and BULL on 14. The BEAR landings of 2020 were gains: BEAR stood above the price.

**What could be used from this, once tested elsewhere:** treat a CHEAP class that sits above the EPP floor as weak, and one that appears only because an old bad year left the
ten-year window as no signal at all; take the price under the floor and the top quarter of the stock's own P/E range as the two informative ends. These are observations on one
surviving stock through one crash and one recovery, with overlapping windows (about two to four independent observations). They are not evidence for a rule.

# 2022-2026 (259 dates, 2022-01-07 to 2026-12-18)

Scored on 2026-12-25 on completed closes to 2026-12-24, only after the models (5a8bf198ea) and the README section with every check result (538ccff7fa) were committed and
pushed. 155 dates (to 2024-12-20) have a two-year horizon, 52 more (to 2025-12-19) a one-year horizon; the 52 of 2024-12-27 to 2025-12-19 and all of 2026 have no two-year
label yet. The same warnings hold: labels and hypotheses, never inputs. Tables from `findings_tables.py 2022,2023,2024`.

### 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-14) | 2 | -21.9% | -27.3% to -21.9% | 0 | 0 | -38.7% | 2 |
| class FAIR, legacy tier ACCUMULATE (2022-01-20 to 2022-03-18) | 4 | -18.1% | -20.7% to -15.8% | 0 | 0 | -34.6% | 0 |
| class FAIR, legacy tier WATCHLIST (2022-01-28 to 2022-03-25) | 5 | -21.2% | -25.2% to -17.1% | 0 | 0 | -36.3% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-03-11 to 2022-06-03) | 6 | -10.1% | -16.1% to -9.0% | 0 | 0 | -29.1% | 0 |
| class CHEAP, legacy tier BUY (2022-04-22 to 2022-12-30) | 35 | +5.9% | -12.6% to +31.1% | 0 | 0 | -14.3% | 0 |
| FY21E $3.06 (2022-01-07 to 2022-01-14) | 2 | -21.9% | -27.3% to -21.9% | 0 | 0 | -38.7% | 2 |
| FY22E $5.1 (2022-01-20 to 2022-12-30) | 50 | -5.7% | -25.2% to +31.1% | 0 | 0 | -16.6% | 0 |
| latest print Q3 2021 (2022-01-07 to 2022-01-14) | 2 | -21.9% | -27.3% to -21.9% | 0 | 0 | -38.7% | 2 |
| latest print Q4 2021 (2022-01-20 to 2022-04-08) | 12 | -18.1% | -25.2% to -9.0% | 0 | 0 | -35.3% | 0 |
| latest print Q1 2022 (2022-04-14 to 2022-07-08) | 13 | -7.5% | -16.1% to -5.5% | 0 | 0 | -22.5% | 0 |
| latest print Q2 2022 (2022-07-15 to 2022-10-07) | 13 | +4.3% | -7.0% to +23.1% | 0 | 0 | -15.5% | 0 |
| latest print Q3 2022 (2022-10-14 to 2022-12-30) | 12 | +24.1% | +18.5% to +31.1% | 0 | 0 | -1.1% | 0 |

3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -19.2% to +40.9%

1-year total returns: -38.4% to 11.3%. 2-year return less SPY: -58.2 to -21.9 points.
Deepest fall inside the two years: -54.7% to -42.4%.

### 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2023-01-06 to 2023-12-08) | 49 | +39.1% | +3.0% to +69.0% | 29 | 14 | +29.0% | 29 |
| class CHEAP, legacy tier ACCUMULATE (2023-12-15 to 2023-12-29) | 3 | +34.0% | +28.2% to +35.3% | 2 | 0 | +5.9% | 2 |
| FY22E $5.1 (2023-01-06 to 2023-01-20) | 3 | +12.5% | +10.5% to +13.7% | 0 | 0 | -4.8% | 0 |
| FY23E $4.45 (2023-01-26 to 2023-12-29) | 49 | +39.1% | +3.0% to +69.0% | 31 | 14 | +29.0% | 31 |
| latest print Q3 2022 (2023-01-06 to 2023-01-20) | 3 | +12.5% | +10.5% to +13.7% | 0 | 0 | -4.8% | 0 |
| latest print Q4 2022 (2023-01-26 to 2023-04-14) | 12 | +13.9% | +3.0% to +39.9% | 2 | 0 | +10.9% | 2 |
| latest print Q1 2023 (2023-04-20 to 2023-07-14) | 13 | +48.9% | +21.2% to +64.6% | 11 | 11 | +37.2% | 11 |
| latest print Q2 2023 (2023-07-20 to 2023-10-13) | 13 | +45.7% | +21.3% to +62.3% | 9 | 3 | +27.2% | 9 |
| latest print Q3 2023 (2023-10-19 to 2023-12-29) | 11 | +37.0% | +28.2% to +69.0% | 9 | 0 | +22.5% | 9 |

3y (51 dates with one): 39 of 51 cleared, 32 beat SPY; range +25.7% to +114.8%

1-year total returns: -13.5% to 62.2%. 2-year return less SPY: -50.2 to 19.6 points.
Deepest fall inside the two years: -42.4% to -23.8%.

### 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2024-01-05 to 2024-08-09) | 15 | +42.4% | +26.8% to +61.7% | 13 | 7 | +20.3% | 13 |
| class CHEAP, legacy tier BUY (2024-01-18 to 2024-07-05) | 14 | +53.1% | +30.8% to +68.6% | 13 | 12 | +17.5% | 13 |
| class FAIR, legacy tier ACCUMULATE (2024-03-28 to 2024-08-16) | 2 | +60.9% | +21.7% to +60.9% | 1 | 1 | +25.1% | 1 |
| class FAIR, legacy tier WATCHLIST (2024-07-18 to 2024-10-11) | 10 | +45.7% | +32.3% to +51.6% | 10 | 9 | +21.0% | 10 |
| class RICH, legacy tier AVOID (2024-10-17 to 2024-12-13) | 7 | +19.0% | +10.9% to +30.5% | 0 | 1 | +12.4% | 6 |
| class RICH, legacy tier WATCHLIST (2024-10-25 to 2024-12-20) | 3 | +32.9% | +17.9% to +33.4% | 2 | 0 | +18.5% | 1 |
| FY23E $4.45 (2024-01-05 to 2024-01-12) | 2 | +38.6% | +35.8% to +38.6% | 2 | 0 | +10.1% | 2 |
| FY24E $4.31 (2024-01-18 to 2024-12-20) | 49 | +43.6% | +10.9% to +68.6% | 37 | 30 | +18.5% | 42 |
| latest print Q3 2023 (2024-01-05 to 2024-01-12) | 2 | +38.6% | +35.8% to +38.6% | 2 | 0 | +10.1% | 2 |
| latest print Q4 2023 (2024-01-18 to 2024-04-12) | 13 | +41.7% | +21.7% to +60.2% | 9 | 7 | +14.0% | 10 |
| latest print Q1 2024 (2024-04-18 to 2024-07-12) | 13 | +53.1% | +38.0% to +68.6% | 13 | 10 | +24.7% | 13 |
| latest print Q2 2024 (2024-07-18 to 2024-10-11) | 13 | +49.7% | +32.3% to +61.7% | 13 | 12 | +22.2% | 12 |
| latest print Q3 2024 (2024-10-17 to 2024-12-20) | 10 | +25.8% | +10.9% to +33.4% | 2 | 1 | +13.4% | 7 |

3y: none yet

1-year total returns: -9.8% to 27.9%. 2-year return less SPY: -14.2 to 31.6 points.
Deepest fall inside the two years: -32.2% to -28.5%.

### 2025 and 2026 (no two-year label yet)

Over one year, the dates from 2024-12-27 to 2025-12-19: CHEAP 3 (2025-04-04 to 2025-04-17), median +52.5%, all 3 beat SPY; FAIR 15, median +32.5%, 14 beat it; RICH 34, median
+29.0%, 29 beat it. The label ranked the three groups in the right order, and yet a RICH reading was a poor reason to stay out.

## What the labels of 2022-2026 suggest (hypotheses only)

- **CHEAP held on 57 of 122 dates, RICH on 9 of 12, FAIR on 11 of 21.** The median two-year return was +30% after CHEAP, +32% after FAIR and +18% after RICH. Over the
  range the stock lost to SPY by a median of 12 points; 44 of 155 dates beat it.
- **The CHEAP of 2022 failed on all 41 dates,** at $40 to $53: median +2.5%, none cleared the hurdle, none beat SPY. Two-year windows from there ran through March 2023.
  The class came from FY2021's $5.10, which held the release of the reserves built in 2020; no later year of the range reached it.
- **The stress of 2023 was the time to buy, and only after the fall.** The ten dates of January to 2023-03-10 had a median of +8% and none cleared. The 34 of 2023-03-17 to 2023-11-03 had
  +46%, 25 cleared and 14 beat SPY.
- **Depth under the EPP floor separated the good dates.** More than 30% under it (17 dates, 2023-05-05 to 2023-11-10): all 17 cleared, 13 beat SPY, median +53%. The 14 CHEAP dates above the floor all
  failed. But 35 dates were under the floor in 2022, and none of them cleared.
- **Price and P/E percentile parted.** The entry price ranks the two-year return at -0.78 over the range, the P/E percentile at +0.05: the multiple sat in its lowest tenth on 101 of
  155 dates and could not tell a price of $53 from one of $30. Inside each year both rank the right way.
- **The guides hardly mattered.** BASE rose to +31%/yr on the acquisition in early 2023, and those dates (January to mid-April) did worst of the year. By the sensitivities, dropping every guide moves 5 classes.
- **The two-year return landed** nearest BEAR on 87 dates, BASE on 44 and BULL on 24.

**What could be used from this, once tested elsewhere:** treat a CHEAP class that rests on a year with a reserve release as weak, and ask for a real distance under the floor, not merely a price below it. These
are observations on one surviving bank through one regional-bank scare, with overlapping windows (about two independent observations). They are not evidence for a rule.

# Across 2008-2026 (990 dates, 886 with a two-year return)

Hindsight only, written on 2026-12-25 once every range was scored. The tables are `python3 retro/tools/all_years_summary.py USB --tables`, and `--check` compares them with the archive. A label is held
against the same call made on every scored date, since a label can look right merely because one outcome was common.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 261 | 120 (46%) | 40% | +23.3% | -8.7 | 32% |
| FAIR | 80 | 53 (66%) | 60% | +2.9% | -5.5 | 26% |
| RICH | 545 | 343 (63%) | 60% | +19.6% | -6.9 | 26% |
| All | 886 | 516 (58%) |  | +20.5% | -6.8 | 28% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 22.53-37.99 | 20/23/10 | -17.2% | -6.6 | 0 | 34 of 53 |
| 2009 | 8.82-25.35 | 28/10/14 | +34.2% | -5.2 | 27 | 31 of 52 |
| 2010 | 21.66-27.94 | 1/1/50 | +31.7% | +7.4 | 25 | 14 of 52 |
| 2011 | 20.56-28.56 | 1/6/45 | +50.2% | +11.8 | 41 | 3 of 52 |
| 2012 | 27.75-34.93 | 4/10/38 | +39.9% | -8.7 | 37 | 29 of 52 |
| 2013 | 32.38-40.40 | 0/2/51 | +28.4% | -3.9 | 19 | 35 of 53 |
| 2014 | 39.40-45.74 | 0/0/51 | +5.8% | -6.9 | 0 | 43 of 51 |
| 2015 | 40.55-45.86 | 0/0/53 | +25.5% | +4.1 | 9 | 14 of 53 |
| 2016 | 39.05-52.20 | 0/0/52 | +29.1% | -7.2 | 15 | 37 of 52 |
| 2017 | 49.98-55.55 | 0/0/52 | +6.4% | -17.2 | 0 | 52 of 52 |
| 2018 | 44.61-58.11 | 0/0/52 | -21.2% | -41.0 | 0 | 52 of 52 |
| 2019 | 46.83-60.27 | 37/5/10 | +13.1% | -38.5 | 0 | 10 of 52 |
| 2020 | 30.68-58.51 | 48/1/4 | +30.8% | -0.8 | 25 | 37 of 53 |
| 2021 | 42.85-62.74 | 0/1/51 | -31.2% | -33.4 | 0 | 48 of 52 |
| 2022 | 40.20-63.25 | 41/9/2 | -6.7% | -36.0 | 0 | 2 of 52 |
| 2023 | 29.13-49.30 | 52/0/0 | +36.8% | -11.4 | 31 | 31 of 52 |
| 2024 | 38.83-53.29 | 29/12/10 | +42.4% | +1.8 | 39 | 44 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 209 | +22.3% | -14.7 | 31% |
| tier ACCUMULATE | 78 | +14.7% | -6.2 | 21% |
| tier WATCHLIST | 79 | +3.3% | -5.2 | 29% |
| tier AVOID | 520 | +20.2% | -6.5 | 27% |
| price below the EPP floor | 174 | +37.5% | -3.6 | 41% |
| price above the EPP floor | 712 | +16.6% | -7.2 | 24% |
| CHEAP on the highest EPS of the history | 131 | +16.7% | -29.1 | 21% |
| CHEAP on a lower EPS | 130 | +40.5% | -1.8 | 43% |
| label holds in every robustness variant | 399 | +16.1% | -15.7 | 28% |
| label changes in some variant | 487 | +24.7% | -4.6 | 28% |

## What nineteen years of labels suggest (hypotheses only)

- **The label alone adds little.** CHEAP was right on 46% of its dates against 40% for the same call on every date, FAIR 66% against 60%, RICH 63% against 60%. The stock lost to SPY by a
  median of 7 points over two years and beat it on 28% of the dates, so most of RICH's score is the stock's weakness against the index.
- **CHEAP on record earnings was the trap.** With the EPS in use at the highest of its history, CHEAP was right on 27% of 131 dates (2019 and 2022 above all). With the EPS in use below an earlier
  peak it was right on 65% of 130, with a median of +41%. RICH shows the mirror: 76% right on record EPS, 44% below it.
- **The price under the EPP floor** came with a median of +38% and beat SPY on 41% of 174 dates, against +17% and 24% above it. It failed in 2008 (1 of 7) and 2022 (0 of 35): both times earnings or the
  multiple had further to fall. The 2009, 2020, 2023 and 2024 floors carry the result.
- **Inside a year the stock's own P/E percentile and ratio B ranked the returns in 16 of 17 years** (2018 is the exception), though over all years together only weakly (-0.38, -0.28). They tell which week of a
  year was better, not which year.
- **The adjusted gap** ranks best over all dates among the model's own outputs (+0.43, 14 of 17 years). **The proxy composite** is no guide: right in 8 years, wrong in 9.
- **A label that holds in every robustness variant** was right on 62% of its dates, one that flips on 55%.
- **The EPS history set the class more often than the business did:** RICH from 2010 to 2018 rests on 2001 and 2009 in the BEAR case, CHEAP in 2019 on 2008 leaving the window, CHEAP in 2022 on FY2021's reserve
  release.

**What could be used from this, once tested on other tickers:** ask of a CHEAP bank whether its earnings are at a record, and wait for a price under the floor after a fall. Three crises (2009, 2020, 2023) supply nearly
all the good dates, so this is about three observations, on a bank that survived each. It is not evidence for a rule, and nothing here may enter the archive.
