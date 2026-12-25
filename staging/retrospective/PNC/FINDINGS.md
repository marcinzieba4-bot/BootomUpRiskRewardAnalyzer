# PNC retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 PNC weekly dates from 2008-01-04 to 2009-12-31 (The PNC Financial Services Group, Inc., NYSE: PNC). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (efb2dc5ba, f339e17f5, 31bbd815e), on 2026-12-25. Every date has its
6-month, 1-, 2- and 3-year horizons, dividends included. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the
hurdle or beat the benchmark (SPY). The tables come from `retro/generators/pnc/findings_tables.py 2008` and `2009`.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier ACCUMULATE (2008-01-04 to 2008-10-24) | 9 | -4.8% | -9.1% to +0.9% | 0 | 7 | -25.8% | 2 |
| class CHEAP, legacy tier BUY (2008-01-18 to 2008-12-31) | 13 | +12.6% | -7.4% to +40.6% | 2 | 8 | -5.9% | 10 |
| class RICH, legacy tier WATCHLIST (2008-02-01 to 2008-11-14) | 13 | -10.7% | -27.2% to +4.7% | 0 | 9 | -29.0% | 4 |
| class RICH, legacy tier AVOID (2008-03-20 to 2008-11-07) | 5 | -11.2% | -30.7% to -6.6% | 0 | 2 | -30.2% | 3 |
| class FAIR, legacy tier ACCUMULATE (2008-04-18 to 2008-08-29) | 7 | -15.2% | -25.1% to -0.2% | 0 | 2 | -22.9% | 6 |
| class CHEAP, legacy tier ACCUMULATE (2008-05-30 to 2008-10-10) | 3 | -7.2% | -20.1% to +1.5% | 0 | 2 | -20.1% | 2 |
| class FAIR, legacy tier WATCHLIST (2008-09-12 to 2008-09-12) | 1 | -22.3% | -22.3% to -22.3% | 0 | 0 | -22.9% | 1 |
| class RICH, legacy tier BUY (2008-11-28 to 2008-11-28) | 1 | +5.1% | +5.1% to +5.1% | 0 | 0 | +8.5% | 1 |
| class FAIR, legacy tier BUY (2008-12-05 to 2008-12-05) | 1 | +11.7% | +11.7% to +11.7% | 0 | 0 | +9.2% | 0 |
| FY07E $5.06 (2008-01-04 to 2008-01-11) | 2 | -3.7% | -8.7% to -3.7% | 0 | 2 | -33.7% | 0 |
| FY08E $5.05 (2008-01-18 to 2008-12-31) | 51 | -4.9% | -30.7% to +40.6% | 2 | 28 | -22.9% | 29 |
| latest print Q3 2007 (2008-01-04 to 2008-01-11) | 2 | -3.7% | -8.7% to -3.7% | 0 | 2 | -33.7% | 0 |
| latest print Q4 2007 (2008-01-18 to 2008-04-11) | 13 | -6.6% | -15.0% to +4.7% | 0 | 13 | -30.2% | 1 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +1.5% | -1.5% to +12.8% | 0 | 13 | -20.7% | 8 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -22.3% | -30.7% to -7.2% | 0 | 2 | -22.9% | 12 |
| latest print Q3 2008 (2008-10-17 to 2008-12-31) | 12 | +11.7% | -17.1% to +40.6% | 2 | 0 | +9.2% | 8 |
3y (53 dates with one): 0 of 53 cleared, 16 beat SPY; range -36.4% to +39.7%

1-year total returns: -64.3% to +27.7%. 2-year return less SPY: -56.9 to +24.4 points. Deepest fall inside the two years: -77.2% to -62.2%.

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 51 | +43.7% | -8.6% to +233.6% | 28 | 24 | +40.3% | 29 |
| class RICH, legacy tier ACCUMULATE (2009-04-17 to 2009-04-17) | 1 | +51.3% | +51.3% to +51.3% | 1 | 0 | +42.7% | 0 |
| FY08E $5.05 (2009-01-09 to 2009-01-30) | 4 | +87.3% | +33.7% to +103.6% | 4 | 3 | +79.0% | 4 |
| FY09E $3.68 (2009-02-04 to 2009-12-31) | 48 | +43.7% | -8.6% to +233.6% | 25 | 21 | +40.3% | 25 |
| latest print Q3 2008 (2009-01-09 to 2009-01-30) | 4 | +87.3% | +33.7% to +103.6% | 4 | 3 | +79.0% | 4 |
| latest print Q4 2008 (2009-02-04 to 2009-04-17) | 11 | +126.3% | +51.3% to +233.6% | 11 | 10 | +107.9% | 10 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +46.4% | +19.8% to +70.1% | 12 | 8 | +43.3% | 12 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +14.5% | +3.6% to +69.4% | 2 | 3 | +35.4% | 3 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +4.6% | -8.6% to +15.7% | 0 | 0 | +6.8% | 0 |
3y (52 dates with one): 27 of 52 cleared, 30 beat SPY; range +5.0% to +220.6%

1-year total returns: -1.6% to +202.4%. 2-year return less SPY: -29.3 to +134.9 points. Deepest fall inside the two years: -60.9% to -27.7%.

## What the labels suggest (hypotheses only)

- **The price level decided the outcome.** The rank correlation of the price with the two-year return is -0.94, and of the distance to the panic floor -0.79
  (-0.81 inside 2008, -0.92 inside 2009). The model-against-market gap ranks it at +0.58 over both years, but at -0.45 inside 2009.
- **Far under the floor was the useful zone.** At 10% or more under it (20 dates, 2008-11-21 to 2009-07-24) the median two-year return was +84%, 17 cleared the
  hurdle and 14 beat SPY. Within 10% of it, 13 of 34 cleared the hurdle. More than 10% above it, 1 of 51 did.
- **CHEAP held on 41 of 67 dates, FAIR on 7 of 9, RICH on 10 of 29.** CHEAP's record is two periods: before National City's revenue entered BASE it held on 26 of
  30, and on the 37 dates after that on 15.
- **The acquisition-driven CHEAP calls had no content of their own.** From 2009-04-24 every date is CHEAP because BASE growth is +94 to +143% a year. What separated
  them was the price: within 10% of the floor or under it 13 of 20 held (median +46%), more than 10% above it 2 of 17 (median +9%). From August 2009
  one call held in eleven weeks, and none on the Q3 2009 print.
- **RICH near the floor failed against the index in spring 2008.** The 12 RICH dates from 2008-01-25 to 2008-04-11 lost a median of 7% but beat SPY on all 12, so no
  call held. The stock fell less than the market over those two years. RICH held on all seven dates of September and October 2008, at $58-81.
- **The tier followed the class.** BUY held on 40 of 66 dates (median +23%), ACCUMULATE on 10 of 20, WATCHLIST on 5 of 14, AVOID on 3 of 5.
- **The signals read backwards.** The proxy composite's rank correlation with the two-year return is -0.31 (-0.70 inside 2009): the best reading (2.55, on the
  Q3 2009 print) came with the weakest returns of 2009.
- **The dividend cut marked the low.** The first weekly date after it (2009-03-06, $18.51) had the best two-year return, +234%.

**What could be used from this, once tested elsewhere:** for a bank that stays profitable through a credit downturn, the distance under the floor may say more
than the class, and a CHEAP call whose growth input is an acquisition in the year-ago comparison should carry no weight beyond the distance to the
floor. These are observations on one stock through one crash with overlapping windows (two or three independent observations at most). It also
survived, which the choice of stocks Yahoo still prices guarantees. They are not evidence for a rule.

# PNC 2010-2013 (hindsight)

The 209 weekly dates from 2010-01-08 to 2013-12-31, scored on 2026-12-25 only after the build, checks, README part and firewall result were committed and pushed
(0631f6f50, 6ccf4cf5d). Every date has all its horizons. Labels and hypotheses only, as above. Tables: `findings_tables.py 2010,2011,2012,2013`.

## 2010 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2010-01-08 to 2010-04-16) | 15 | +10.0% | -0.7% to +23.6% | 0 | 0 | +0.1% | 0 |
| class RICH, legacy tier AVOID (2010-04-23 to 2010-12-31) | 37 | +4.8% | -4.2% to +28.1% | 0 | 1 | +1.9% | 36 |
| FY09E $3.68 (2010-01-08 to 2010-01-15) | 2 | +12.1% | +7.6% to +12.1% | 0 | 0 | +0.1% | 0 |
| FY10E $3.45 (2010-01-22 to 2010-12-31) | 50 | +7.6% | -4.2% to +28.1% | 0 | 1 | +1.9% | 36 |
| latest print Q3 2009 (2010-01-08 to 2010-01-15) | 2 | +12.1% | +7.6% to +12.1% | 0 | 0 | +0.1% | 0 |
| latest print Q4 2009 (2010-01-22 to 2010-04-16) | 13 | +10.0% | -0.7% to +23.6% | 0 | 0 | +1.6% | 0 |
| latest print Q1 2010 (2010-04-23 to 2010-07-16) | 13 | +1.1% | -4.2% to +14.2% | 0 | 0 | -9.6% | 13 |
| latest print Q2 2010 (2010-07-23 to 2010-10-15) | 13 | +21.5% | -1.7% to +28.1% | 0 | 1 | +8.2% | 12 |
| latest print Q3 2010 (2010-10-22 to 2010-12-31) | 11 | +3.5% | -3.4% to +12.9% | 0 | 0 | +5.9% | 11 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range +1.9% to +49.9%

1-year total returns: -16.5% to +26.0%. 2-year return less SPY: -29.4 to +1.0 points. Deepest fall inside the two years: -38.3% to -33.8%.

## 2011 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2011-01-07 to 2011-01-14) | 2 | +2.9% | -2.8% to +2.9% | 0 | 0 | -1.9% | 2 |
| class CHEAP, legacy tier BUY (2011-01-21 to 2011-12-30) | 41 | +42.3% | +5.6% to +78.8% | 26 | 21 | +22.3% | 28 |
| class CHEAP, legacy tier ACCUMULATE (2011-02-11 to 2011-05-27) | 9 | +9.2% | +3.1% to +18.6% | 0 | 0 | -2.7% | 0 |
| FY10E $3.45 (2011-01-07 to 2011-01-14) | 2 | +2.9% | -2.8% to +2.9% | 0 | 0 | -1.9% | 2 |
| FY11E $6.07 (2011-01-21 to 2011-12-30) | 50 | +37.1% | +3.1% to +78.8% | 26 | 21 | +12.1% | 28 |
| latest print Q3 2010 (2011-01-07 to 2011-01-14) | 2 | +2.9% | -2.8% to +2.9% | 0 | 0 | -1.9% | 2 |
| latest print Q4 2010 (2011-01-21 to 2011-04-15) | 13 | +8.0% | +3.1% to +11.9% | 0 | 0 | -1.8% | 0 |
| latest print Q1 2011 (2011-04-21 to 2011-07-15) | 13 | +25.8% | +10.9% to +37.7% | 2 | 4 | +3.8% | 4 |
| latest print Q2 2011 (2011-07-21 to 2011-10-14) | 13 | +57.2% | +41.6% to +78.8% | 13 | 13 | +38.7% | 13 |
| latest print Q3 2011 (2011-10-20 to 2011-12-30) | 11 | +45.1% | +37.1% to +62.2% | 11 | 4 | +26.2% | 11 |
3y (52 dates with one): 31 of 52 cleared, 21 beat SPY; range +28.9% to +104.1%

1-year total returns: -5.3% to +47.4%. 2-year return less SPY: -20.8 to +27.2 points. Deepest fall inside the two years: -33.8% to -20.3%.

## 2012 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2012-01-06 to 2012-12-28) | 11 | +63.5% | +33.8% to +68.1% | 11 | 10 | +47.3% | 11 |
| class CHEAP, legacy tier ACCUMULATE (2012-01-13 to 2012-10-17) | 14 | +44.1% | +30.8% to +57.0% | 13 | 10 | +31.5% | 13 |
| class RICH, legacy tier WATCHLIST (2012-02-03 to 2012-04-05) | 5 | +38.1% | +31.5% to +42.4% | 4 | 4 | +17.1% | 1 |
| class CHEAP, legacy tier WATCHLIST (2012-02-17 to 2012-08-24) | 10 | +41.6% | +37.9% to +53.9% | 10 | 3 | +29.5% | 10 |
| class FAIR, legacy tier WATCHLIST (2012-04-19 to 2012-10-12) | 10 | +38.8% | +33.8% to +42.0% | 10 | 0 | +26.4% | 10 |
| class RICH, legacy tier AVOID (2012-04-27 to 2012-09-14) | 2 | +34.4% | +30.8% to +34.4% | 1 | 0 | +21.5% | 1 |
| FY11E $6.07 (2012-01-06 to 2012-01-13) | 2 | +33.8% | +30.8% to +33.8% | 1 | 0 | +18.2% | 1 |
| FY12E $5.64 (2012-01-19 to 2012-12-28) | 50 | +42.4% | +30.8% to +68.1% | 48 | 27 | +29.4% | 45 |
| latest print Q3 2011 (2012-01-06 to 2012-01-13) | 2 | +33.8% | +30.8% to +33.8% | 1 | 0 | +18.2% | 1 |
| latest print Q4 2011 (2012-01-19 to 2012-04-13) | 13 | +41.1% | +31.5% to +47.0% | 12 | 10 | +20.4% | 9 |
| latest print Q1 2012 (2012-04-19 to 2012-07-13) | 13 | +47.9% | +30.8% to +57.0% | 12 | 5 | +29.4% | 13 |
| latest print Q2 2012 (2012-07-19 to 2012-10-12) | 13 | +40.4% | +34.4% to +48.3% | 13 | 1 | +29.7% | 12 |
| latest print Q3 2012 (2012-10-17 to 2012-12-28) | 11 | +63.5% | +39.5% to +68.1% | 11 | 11 | +47.3% | 11 |
3y (52 dates with one): 37 of 52 cleared, 36 beat SPY; range +43.3% to +83.0%

1-year total returns: -0.1% to +41.4%. 2-year return less SPY: -15.2 to +17.2 points. Deepest fall inside the two years: -20.3% to -13.3%.

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2013-01-04 to 2013-01-11) | 2 | +56.1% | +49.8% to +56.1% | 2 | 2 | +41.5% | 2 |
| class CHEAP, legacy tier WATCHLIST (2013-01-18 to 2013-03-01) | 6 | +48.6% | +39.6% to +52.5% | 6 | 6 | +37.0% | 6 |
| class FAIR, legacy tier WATCHLIST (2013-02-15 to 2013-04-12) | 7 | +48.8% | +43.9% to +50.5% | 7 | 7 | +32.3% | 7 |
| class RICH, legacy tier AVOID (2013-04-18 to 2013-12-31) | 38 | +31.7% | +22.5% to +45.1% | 17 | 38 | +22.9% | 0 |
| FY12E $5.64 (2013-01-04 to 2013-01-11) | 2 | +56.1% | +49.8% to +56.1% | 2 | 2 | +41.5% | 2 |
| FY13E $5.3 (2013-01-18 to 2013-12-31) | 51 | +35.2% | +22.5% to +52.5% | 30 | 51 | +24.5% | 13 |
| latest print Q3 2012 (2013-01-04 to 2013-01-11) | 2 | +56.1% | +49.8% to +56.1% | 2 | 2 | +41.5% | 2 |
| latest print Q4 2012 (2013-01-18 to 2013-04-12) | 13 | +48.6% | +39.6% to +52.5% | 13 | 13 | +34.0% | 13 |
| latest print Q1 2013 (2013-04-18 to 2013-07-12) | 13 | +39.2% | +32.0% to +45.1% | 12 | 13 | +23.9% | 0 |
| latest print Q2 2013 (2013-07-18 to 2013-10-11) | 13 | +28.6% | +23.2% to +35.4% | 4 | 13 | +23.4% | 0 |
| latest print Q3 2013 (2013-10-17 to 2013-12-31) | 12 | +28.3% | +22.5% to +32.7% | 1 | 12 | +21.9% | 0 |
3y (53 dates with one): 8 of 53 cleared, 24 beat SPY; range +11.5% to +63.3%

1-year total returns: +8.3% to +35.9%. 2-year return less SPY: +0.2 to +13.3 points. Deepest fall inside the two years: -14.0% to -13.3%.

## What the 2010-2013 labels suggest (hypotheses only)

- **The call held on 127 of 209 dates:** CHEAP 70 of 108, FAIR 17 of 17, RICH 40 of 84. By year 36 of 52, 30 of 52, 46 of 52 and 15 of 53.
- **The 15 CHEAP dates that rest on National City's growth all failed** (2010-01-08 to 2010-04-16): a median of +10% in two years, 14 points behind SPY. With the 2009 dates, a CHEAP
  call fed by an acquisition has now held on 15 of 52 dates.
- **The other CHEAP dates held on 70 of 93** (median +43%). Of the 23 misses 22 are from January to June 2011, at $58-65, when the anchor had just stepped to $6.07 and
  before the stock fell that summer.
- **RICH worked in 2010 and failed in 2013.** In 2010 it held on 36 of 37 dates (median +5% against a rising index). In 2013 it held on none of 38: the stock returned a median of +32%
  and beat SPY on every one. GAAP $5.30 for 2012 held $1.65 a share of listed items, so the multiple looked dearer than it was. The sensitivity that takes them out moves
  all 38 dates to a cheaper class.
- **Under the floor was useful again.** At 10% or more under it (37 dates) the median two-year return was +49%, 32 cleared the hurdle and 25 beat SPY. Between 10% under and 10% above, 52
  of 74 cleared it. More than 10% above, 23 of 98 did.
- **The price against its own floor or history ranked the return** (rank correlation -0.66 for the distance to the floor, -0.65 for the P/E percentile, -0.71 to -0.95 inside each year).
  The model-against-market gap ranked it at +0.50 (+0.50 to +0.80 inside each year), better than in 2008-2009. The proxy composite had almost no rank (+0.11).
- **The tiers did not order the outcome:** median BUY +38%, ACCUMULATE +42%, WATCHLIST +42%, AVOID +26%.

**What could be used from this, once tested elsewhere:** distrust a CHEAP call whose growth input is an acquisition; weigh the distance to the floor more than the class; and before a RICH call on a
GAAP year, check whether the company lists one-off charges it no longer strips out. One stock, four years, overlapping windows: about two independent observations. Not evidence for a rule.

# PNC 2014-2017 (hindsight)

The 208 weekly dates from 2014-01-10 to 2017-12-29, scored on 2026-12-25 only after the build, checks, README part and firewall result were committed and pushed
(ee11ef415, ed8923bc7). Every date has all its horizons. Labels and hypotheses only, as above. Tables: `findings_tables.py 2014,2015,2016,2017`.

## 2014 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2014-01-10 to 2014-12-26) | 5 | +28.2% | -5.6% to +32.0% | 0 | 4 | -1.6% | 1 |
| class FAIR, legacy tier WATCHLIST (2014-01-17 to 2014-12-12) | 38 | +8.5% | -8.3% to +34.7% | 2 | 8 | +5.9% | 33 |
| class FAIR, legacy tier ACCUMULATE (2014-01-24 to 2014-10-16) | 8 | +9.6% | +4.0% to +16.9% | 0 | 2 | +14.9% | 8 |
| FY13E $5.3 (2014-01-10 to 2014-01-10) | 1 | +16.6% | +16.6% to +16.6% | 0 | 1 | +18.1% | 0 |
| FY14E $7.39 (2014-01-17 to 2014-12-26) | 50 | +8.5% | -8.3% to +34.7% | 2 | 13 | +6.3% | 42 |
| latest print Q3 2013 (2014-01-10 to 2014-01-10) | 1 | +16.6% | +16.6% to +16.6% | 0 | 1 | +18.1% | 0 |
| latest print Q4 2013 (2014-01-17 to 2014-04-11) | 13 | +8.2% | +3.5% to +13.4% | 0 | 3 | +13.1% | 13 |
| latest print Q1 2014 (2014-04-17 to 2014-07-11) | 13 | +5.7% | -8.3% to +10.5% | 0 | 0 | +6.3% | 12 |
| latest print Q2 2014 (2014-07-17 to 2014-10-10) | 13 | +8.5% | +2.4% to +16.6% | 0 | 0 | +3.7% | 13 |
| latest print Q3 2014 (2014-10-16 to 2014-12-26) | 11 | +28.4% | +13.7% to +34.7% | 2 | 10 | +1.1% | 4 |
3y (51 dates with one): 37 of 51 cleared, 51 beat SPY; range +42.4% to +79.7%

1-year total returns: +1.7% to +22.1%. 2-year return less SPY: -16.0 to +21.6 points. Deepest fall inside the two years: -22.0% to -14.0%.

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2015-01-02 to 2015-12-31) | 45 | +38.6% | +27.3% to +60.9% | 37 | 45 | +11.5% | 0 |
| class FAIR, legacy tier WATCHLIST (2015-01-09 to 2015-10-15) | 8 | +49.6% | +40.4% to +58.3% | 8 | 8 | +32.2% | 0 |
| FY14E $7.39 (2015-01-02 to 2015-01-09) | 2 | +41.0% | +33.3% to +41.0% | 2 | 2 | +4.6% | 0 |
| FY15E $7.3 (2015-01-16 to 2015-12-31) | 51 | +40.4% | +27.3% to +60.9% | 43 | 51 | +12.1% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-09) | 2 | +41.0% | +33.3% to +41.0% | 2 | 2 | +4.6% | 0 |
| latest print Q4 2014 (2015-01-16 to 2015-04-10) | 13 | +40.0% | +31.1% to +47.4% | 12 | 13 | +4.1% | 0 |
| latest print Q1 2015 (2015-04-16 to 2015-07-10) | 13 | +31.8% | +27.3% to +37.5% | 6 | 13 | +9.8% | 0 |
| latest print Q2 2015 (2015-07-16 to 2015-10-09) | 13 | +42.0% | +32.7% to +58.3% | 13 | 13 | +26.2% | 0 |
| latest print Q3 2015 (2015-10-15 to 2015-12-31) | 12 | +56.3% | +43.8% to +60.9% | 12 | 12 | +33.7% | 0 |
3y (53 dates with one): 39 of 53 cleared, 52 beat SPY; range +22.4% to +95.1%

1-year total returns: -15.2% to +26.8%. 2-year return less SPY: +6.7 to +29.3 points. Deepest fall inside the two years: -22.0% to -18.3%.

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2016-01-08 to 2016-12-30) | 33 | +65.2% | -0.4% to +93.8% | 25 | 26 | +56.2% | 6 |
| class FAIR, legacy tier WATCHLIST (2016-01-15 to 2016-07-29) | 19 | +81.5% | +73.4% to +98.6% | 19 | 19 | +62.4% | 0 |
| FY15E $7.3 (2016-01-08 to 2016-01-08) | 1 | +70.3% | +70.3% to +70.3% | 1 | 1 | +45.4% | 0 |
| FY16E $7.39 (2016-01-15 to 2016-12-30) | 51 | +74.3% | -0.4% to +98.6% | 43 | 44 | +59.0% | 6 |
| latest print Q3 2015 (2016-01-08 to 2016-01-08) | 1 | +70.3% | +70.3% to +70.3% | 1 | 1 | +45.4% | 0 |
| latest print Q4 2015 (2016-01-15 to 2016-04-08) | 13 | +87.4% | +79.5% to +98.6% | 13 | 13 | +56.3% | 0 |
| latest print Q1 2016 (2016-04-15 to 2016-07-08) | 13 | +75.1% | +69.5% to +84.3% | 13 | 13 | +61.8% | 0 |
| latest print Q2 2016 (2016-07-15 to 2016-10-07) | 13 | +71.3% | +57.4% to +81.5% | 13 | 13 | +65.5% | 0 |
| latest print Q3 2016 (2016-10-14 to 2016-12-30) | 12 | +28.0% | -0.4% to +46.9% | 4 | 5 | +30.1% | 6 |
3y (52 dates with one): 42 of 52 cleared, 45 beat SPY; range +42.5% to +85.7%

1-year total returns: +20.6% to +59.7%. 2-year return less SPY: -11.5 to +55.3 points. Deepest fall inside the two years: -32.5% to -13.3%.

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2017-01-06 to 2017-12-29) | 52 | +12.7% | +1.9% to +21.0% | 0 | 0 | +6.9% | 52 |
| FY16E $7.39 (2017-01-06 to 2017-01-06) | 1 | +6.9% | +6.9% to +6.9% | 0 | 0 | +19.6% | 1 |
| FY17E $7.3 (2017-01-13 to 2017-12-29) | 51 | +12.7% | +1.9% to +21.0% | 0 | 0 | +5.3% | 51 |
| latest print Q3 2016 (2017-01-06 to 2017-01-06) | 1 | +6.9% | +6.9% to +6.9% | 0 | 0 | +19.6% | 1 |
| latest print Q4 2016 (2017-01-13 to 2017-04-07) | 13 | +5.6% | +2.9% to +12.7% | 0 | 0 | +12.9% | 13 |
| latest print Q1 2017 (2017-04-13 to 2017-07-07) | 13 | +15.9% | +12.5% to +19.6% | 0 | 0 | +10.0% | 13 |
| latest print Q2 2017 (2017-07-14 to 2017-10-06) | 13 | +9.8% | +1.9% to +17.5% | 0 | 0 | +2.5% | 13 |
| latest print Q3 2017 (2017-10-13 to 2017-12-29) | 12 | +14.6% | +10.3% to +21.0% | 0 | 0 | -5.3% | 12 |
3y (52 dates with one): 0 of 52 cleared, 0 beat SPY; range -15.4% to +42.3%

1-year total returns: -21.4% to +34.7%. 2-year return less SPY: -19.3 to -2.4 points. Deepest fall inside the two years: -32.5% to -32.5%.

## What the 2014-2017 labels suggest (hypotheses only)

- **The call held on 100 of 208 dates:** FAIR 41 of 73, RICH 59 of 135; no date was CHEAP. By year 42 of 51, 0 of 53, 6 of 52 and 52 of 52: the calendar decided it, not the class.
- **RICH was wrong for two years, then right.** RICH dates of 2015 returned a median of +39% in two years and beat SPY on all 45. The multiple moved from about 12x to 18x across the end of 2016, on EPS that had stood
  at $7.30-7.39 since 2013. In 2017, at 15-20x, every RICH call held (median +13%, behind SPY on all 52 dates).
- **The class pointed the wrong way over the range:** median two-year return +31% for RICH and +13% for FAIR. FAIR was mostly 2014, RICH mostly later; inside 2016 the 19 FAIR dates did better (+82% against +65%).
- **Distance to the floor mattered only when large.** At 40% or more above it (60 dates, from November 2016) 1 cleared the hurdle and 1 beat SPY. Under 20% above, 39 of 80 cleared it; between 20 and 40%, 51 of 68.
- **Rankings were weak:** rank correlation with the two-year return -0.25 for the distance to the floor, -0.21 for the P/E percentile, +0.22 for the model-against-market gap (+0.87 inside 2016, +0.18 to +0.38
  in the other years). The proxy composite ranked it at -0.38.
- **The tiers did not order the outcome:** median ACCUMULATE +9%, WATCHLIST +17%, AVOID +31%.
- **The anchor lagged.** The method had no EPS guide to use, so it held last year's EPS while buybacks and, from 2017, revenue were lifting earnings.

**What could be used from this, once tested elsewhere:** a RICH call on a bank at 12-13x earnings carried no information here, while one at 40% or more above the floor did. One stock, four years, overlapping
windows: about two independent observations, and one re-rating of all banks drives most of them. Not evidence for a rule.

# PNC 2018-2021 (hindsight)

The 209 weekly dates from 2018-01-05 to 2021-12-31, scored on 2026-12-25 only after the build, checks, README part and firewall result were committed and pushed
(68aeb8416, d0915655d, 889dedacd). Every date has all its horizons. Labels and hypotheses only, as above. Tables: `findings_tables.py 2018,2019,2020,2021`.

## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2018-01-05 to 2018-12-28) | 52 | -14.9% | -39.8% to +37.6% | 2 | 0 | -9.6% | 50 |
| FY17E $7.3 (2018-01-05 to 2018-01-05) | 1 | +15.0% | +15.0% to +15.0% | 0 | 0 | -6.1% | 1 |
| FY18E $8.5 (2018-01-12 to 2018-12-28) | 51 | -15.2% | -39.8% to +37.6% | 2 | 0 | -9.9% | 49 |
| latest print Q3 2017 (2018-01-05 to 2018-01-05) | 1 | +15.0% | +15.0% to +15.0% | 0 | 0 | -6.1% | 1 |
| latest print Q4 2017 (2018-01-12 to 2018-04-06) | 13 | -0.9% | -39.8% to +9.4% | 0 | 0 | -11.5% | 13 |
| latest print Q1 2018 (2018-04-13 to 2018-07-06) | 13 | -22.7% | -26.8% to -6.3% | 0 | 0 | -7.9% | 13 |
| latest print Q2 2018 (2018-07-13 to 2018-10-05) | 13 | -17.6% | -21.7% to -10.9% | 0 | 0 | -11.1% | 13 |
| latest print Q3 2018 (2018-10-12 to 2018-12-28) | 12 | +7.4% | -5.1% to +37.6% | 2 | 0 | -1.8% | 10 |

Three years: 14 of 52 cleared the hurdle, 3 beat SPY, +1.3% to +92.3%. One year: -20.2% to +47.1%. Against SPY over two years: -41.7 to -6.9 points. Largest drawdown within two years: -50.0% to -32.5%.

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2019-01-04 to 2019-12-27) | 12 | +39.7% | +26.4% to +54.1% | 8 | 0 | +17.9% | 4 |
| class CHEAP, legacy tier ACCUMULATE (2019-01-17 to 2019-08-16) | 8 | +46.8% | +26.2% to +60.2% | 7 | 4 | -2.3% | 7 |
| class FAIR, legacy tier ACCUMULATE (2019-01-25 to 2019-09-06) | 14 | +50.6% | +27.7% to +59.9% | 13 | 5 | +5.1% | 13 |
| class CHEAP, legacy tier BUY (2019-03-22 to 2019-08-23) | 3 | +51.2% | +49.6% to +59.7% | 3 | 2 | +3.9% | 3 |
| class FAIR, legacy tier WATCHLIST (2019-04-26 to 2019-06-14) | 3 | +43.9% | +39.2% to +45.2% | 3 | 0 | -2.9% | 3 |
| class RICH, legacy tier WATCHLIST (2019-06-28 to 2019-10-17) | 12 | +46.2% | +35.7% to +49.8% | 12 | 0 | +16.8% | 0 |
| FY18E $8.5 (2019-01-04 to 2019-01-11) | 2 | +40.1% | +30.3% to +40.1% | 1 | 0 | -1.4% | 1 |
| FY19E $10.7 (2019-01-17 to 2019-12-27) | 50 | +44.6% | +26.2% to +60.2% | 45 | 11 | +8.3% | 29 |
| latest print Q3 2018 (2019-01-04 to 2019-01-11) | 2 | +40.1% | +30.3% to +40.1% | 1 | 0 | -1.4% | 1 |
| latest print Q4 2018 (2019-01-17 to 2019-04-05) | 12 | +44.4% | +26.2% to +51.2% | 10 | 6 | -3.5% | 10 |
| latest print Q1 2019 (2019-04-12 to 2019-07-12) | 14 | +45.2% | +39.2% to +60.2% | 14 | 5 | +5.1% | 11 |
| latest print Q2 2019 (2019-07-18 to 2019-10-11) | 13 | +49.2% | +35.7% to +59.7% | 13 | 0 | +18.4% | 5 |
| latest print Q3 2019 (2019-10-17 to 2019-12-27) | 11 | +39.7% | +26.4% to +54.1% | 8 | 0 | +18.0% | 3 |

Three years: 14 of 52 cleared the hurdle, 9 beat SPY, +4.4% to +97.8%. One year: -30.0% to +35.6%. Against SPY over two years: -21.2 to +10.6 points. Largest drawdown within two years: -50.0% to -49.9%.

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2020-01-03 to 2020-12-31) | 13 | +33.2% | +11.1% to +51.8% | 7 | 11 | +23.2% | 0 |
| class RICH, legacy tier WATCHLIST (2020-01-24 to 2020-11-13) | 4 | +43.6% | +39.9% to +46.6% | 4 | 4 | +44.8% | 0 |
| class CHEAP, legacy tier BUY (2020-02-28 to 2020-09-25) | 23 | +68.5% | +51.5% to +126.2% | 23 | 23 | +85.6% | 23 |
| class RICH, legacy tier ACCUMULATE (2020-06-05 to 2020-10-02) | 8 | +55.7% | +42.3% to +65.4% | 8 | 8 | +66.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2020-08-21 to 2020-10-15) | 2 | +70.0% | +46.3% to +70.0% | 2 | 2 | +76.1% | 2 |
| class FAIR, legacy tier ACCUMULATE (2020-10-23 to 2020-11-06) | 3 | +45.7% | +45.4% to +55.0% | 3 | 3 | +57.4% | 0 |
| FY19E $10.7 (2020-01-03 to 2020-01-10) | 2 | +46.2% | +37.0% to +46.2% | 2 | 0 | +18.5% | 0 |
| FY20E $11.4 (2020-01-16 to 2020-07-31) | 29 | +65.2% | +37.0% to +126.2% | 29 | 29 | +80.4% | 22 |
| FY20E $9.57 (2020-08-07 to 2020-12-31) | 22 | +45.7% | +11.1% to +70.0% | 16 | 22 | +60.6% | 3 |
| latest print Q3 2019 (2020-01-03 to 2020-01-10) | 2 | +46.2% | +37.0% to +46.2% | 2 | 0 | +18.5% | 0 |
| latest print Q4 2019 (2020-01-16 to 2020-04-09) | 13 | +65.2% | +37.0% to +126.2% | 13 | 13 | +53.7% | 7 |
| latest print Q1 2020 (2020-04-16 to 2020-07-10) | 13 | +68.0% | +43.1% to +104.2% | 13 | 13 | +86.5% | 12 |
| latest print Q2 2020 (2020-07-16 to 2020-10-09) | 13 | +55.8% | +39.9% to +70.0% | 13 | 13 | +68.0% | 5 |
| latest print Q3 2020 (2020-10-15 to 2020-12-31) | 12 | +33.2% | +11.1% to +55.0% | 6 | 12 | +37.2% | 1 |

Three years: 2 of 53 cleared the hurdle, 1 beat SPY, +4.1% to +64.9%. One year: -3.3% to +113.7%. Against SPY over two years: -14.7 to +43.2 points. Largest drawdown within two years: -49.9% to -24.6%.

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2021-01-08 to 2021-12-31) | 52 | -25.9% | -42.8% to +21.3% | 0 | 5 | -22.4% | 47 |
| FY20E $9.57 (2021-01-08 to 2021-01-08) | 1 | +10.5% | +10.5% to +10.5% | 0 | 1 | +8.2% | 0 |
| FY21E $6.36 (2021-01-15 to 2021-12-31) | 51 | -26.3% | -42.8% to +21.3% | 0 | 4 | -22.4% | 47 |
| latest print Q3 2020 (2021-01-08 to 2021-01-08) | 1 | +10.5% | +10.5% to +10.5% | 0 | 1 | +8.2% | 0 |
| latest print Q4 2020 (2021-01-15 to 2021-04-09) | 13 | -0.5% | -26.3% to +21.3% | 0 | 4 | -2.9% | 9 |
| latest print Q1 2021 (2021-04-16 to 2021-07-09) | 13 | -28.8% | -38.4% to -21.7% | 0 | 0 | -22.1% | 13 |
| latest print Q2 2021 (2021-07-15 to 2021-10-08) | 13 | -27.5% | -35.0% to -19.4% | 0 | 0 | -25.7% | 13 |
| latest print Q3 2021 (2021-10-15 to 2021-12-31) | 12 | -28.7% | -42.8% to -16.8% | 0 | 0 | -33.5% | 12 |

Three years: 0 of 52 cleared the hurdle, 0 beat SPY, -12.8% to +18.8%. One year: -25.0% to +48.5%. Against SPY over two years: -40.1 to +8.4 points. Largest drawdown within two years: -51.6% to -35.5%.

## What the 2018-2021 labels suggest (hypotheses only)

- **The call held on 152 of 209 dates:** CHEAP 35 of 36, FAIR 16 of 20, RICH 101 of 153. By year 50 of 52, 30 of 52, 25 of 53 and 47 of 52.
- **The class pointed the right way:** median two-year return +62% for CHEAP, +45% for FAIR, -5% for RICH. The tiers ordered it too: BUY +68%, ACCUMULATE +48%, WATCHLIST +44%, AVOID -17%.
- **The price under the floor was the best signal.** All 19 dates (2020-03-13 to 2020-07-31) cleared the hurdle and beat SPY, median +71%. The floor held last year's EPS while the quarter showed a loss, and that lag was right: part of the reserves
  was released from Q4 2020 on.
- **RICH at 100% or more above the floor was right in 47 of 49 dates** (median -26%), all of 2021 from 2021-01-15 but two weeks of January. It rested on two things at once: a high price and an anchor of $6.36 that held the pandemic's provision. The multiple on 2019's
  $9.57 (16-23x) would have given the same class on every date.
- **RICH was wrong in the second half of 2019 and in 2020:** none of the 25 RICH dates of 2020 and none of the 12 RICH/WATCHLIST dates of 2019 held (medians +42% and +46%), at 11-16x earnings and 12-53% above the floor.
- **2018's calls held because the two-year window ended in the crash.** The 40 dates to 2018-10-05 have a median of -18% over two years and +37% over three: the horizon decided the label.
- **Rankings were strong for once:** rank correlation with the two-year return -0.92 for the distance to the floor, -0.89 for the P/E percentile, +0.82 for the model-against-market gap. Inside 2018 and 2019 they are weak (0.3 to 0.4 in size), so most of
  it is 2020 against 2021. The proxy composite pointed the wrong way (-0.45): signals were worst when the price was lowest.

**What could be used from this, once tested elsewhere:** for a bank, a price under a floor built on the last full year's EPS during a reserve build, and a price at twice that floor or more, were the two readings that paid; between 0 and 50% above
the floor the class said little. One stock, four years, overlapping windows: two or three independent observations around one crash and one rebound. Not evidence for a rule.

# PNC 2022-2026 (hindsight)

The 259 weekly dates from 2022-01-07 to 2026-12-18, scored on 2026-12-25 (closes to 2026-12-24) only after the build, checks, README part and firewall result were committed and pushed
(2b2da4e4f, f72fd66b6). 155 dates, to 2024-12-20, have a two-year label; 52 more have one year only, and the 52 from 2025-12-26 neither. Labels and hypotheses only, as above.
Tables: `findings_tables.py 2022,2023,2024,2025,2026`.

## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2022-01-07 to 2022-01-14) | 2 | -24.9% | -27.5% to -24.9% | 0 | 0 | -40.7% | 2 |
| class FAIR, legacy tier WATCHLIST (2022-01-19 to 2022-03-25) | 8 | -21.4% | -23.8% to -14.9% | 0 | 0 | -35.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2022-03-04 to 2022-12-30) | 34 | +9.4% | -10.3% to +36.2% | 5 | 0 | -12.4% | 5 |
| class CHEAP, legacy tier BUY (2022-06-17 to 2022-12-16) | 7 | +31.9% | +7.1% to +41.6% | 3 | 0 | +2.2% | 3 |
| class CHEAP, legacy tier WATCHLIST (2022-08-12 to 2022-08-12) | 1 | +2.7% | +2.7% to +2.7% | 0 | 0 | -17.0% | 0 |
| FY21E $6.36 (2022-01-07 to 2022-01-14) | 2 | -24.9% | -27.5% to -24.9% | 0 | 0 | -40.7% | 2 |
| FY22E $14.2 (2022-01-19 to 2022-12-30) | 50 | +8.1% | -23.8% to +41.6% | 8 | 0 | -12.8% | 8 |
| latest print Q3 2021 (2022-01-07 to 2022-01-14) | 2 | -24.9% | -27.5% to -24.9% | 0 | 0 | -40.7% | 2 |
| latest print Q4 2021 (2022-01-19 to 2022-04-08) | 12 | -16.2% | -23.8% to -5.0% | 0 | 0 | -33.1% | 0 |
| latest print Q1 2022 (2022-04-14 to 2022-07-08) | 13 | +2.6% | -7.0% to +8.6% | 0 | 0 | -14.2% | 0 |
| latest print Q2 2022 (2022-07-15 to 2022-10-07) | 13 | +17.9% | +2.7% to +31.9% | 0 | 0 | -9.2% | 0 |
| latest print Q3 2022 (2022-10-14 to 2022-12-30) | 12 | +34.0% | +24.2% to +41.6% | 8 | 0 | +2.0% | 8 |

Three years: 1 of 52 cleared the hurdle, 0 beat SPY, -8.9% to +52.3%. One year: -33.8% to +5.3%. Against SPY over two years: -45.6 to -15.4 points. Largest drawdown within two years: -51.6% to -35.0%.

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2023-01-06 to 2023-12-29) | 5 | +45.2% | +24.0% to +48.1% | 3 | 1 | +20.9% | 3 |
| class CHEAP, legacy tier BUY (2023-01-19 to 2023-12-08) | 47 | +53.5% | +25.9% to +85.2% | 40 | 34 | +45.3% | 41 |
| FY22E $14.2 (2023-01-06 to 2023-01-13) | 2 | +26.7% | +24.0% to +26.7% | 0 | 0 | +4.2% | 0 |
| FY23E $14 (2023-01-19 to 2023-12-29) | 50 | +53.5% | +25.9% to +85.2% | 43 | 35 | +45.2% | 44 |
| latest print Q3 2022 (2023-01-06 to 2023-01-13) | 2 | +26.7% | +24.0% to +26.7% | 0 | 0 | +4.2% | 0 |
| latest print Q4 2022 (2023-01-19 to 2023-04-06) | 12 | +35.9% | +25.9% to +52.3% | 6 | 4 | +16.0% | 6 |
| latest print Q1 2023 (2023-04-14 to 2023-07-14) | 14 | +55.3% | +31.9% to +68.1% | 13 | 13 | +46.1% | 14 |
| latest print Q2 2023 (2023-07-19 to 2023-10-06) | 12 | +73.2% | +52.6% to +85.2% | 12 | 12 | +52.6% | 12 |
| latest print Q3 2023 (2023-10-13 to 2023-12-29) | 12 | +56.5% | +45.2% to +77.8% | 12 | 6 | +45.3% | 12 |

Three years (51 dates have one): 44 cleared the hurdle, 39 beat SPY, +38.3% to +124.7%. One year: -6.7% to +75.0%. Against SPY over two years: -30.3 to +36.4 points. Largest drawdown within two years: -35.0% to -20.0%.

## 2024 (51 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2024-01-05 to 2024-07-05) | 27 | +52.5% | +33.3% to +71.9% | 27 | 25 | +28.0% | 27 |
| class CHEAP, legacy tier WATCHLIST (2024-07-12 to 2024-07-12) | 1 | +57.3% | +57.3% to +57.3% | 1 | 1 | +24.3% | 1 |
| class FAIR, legacy tier WATCHLIST (2024-07-17 to 2024-10-04) | 10 | +46.7% | +28.7% to +56.6% | 8 | 8 | +23.3% | 10 |
| class RICH, legacy tier AVOID (2024-08-30 to 2024-12-20) | 13 | +18.6% | +4.9% to +38.2% | 2 | 0 | +16.5% | 11 |
| FY23E $14 (2024-01-05 to 2024-01-12) | 2 | +52.5% | +46.4% to +52.5% | 2 | 1 | +26.2% | 2 |
| FY24E $14.1 (2024-01-17 to 2024-12-20) | 49 | +46.0% | +4.9% to +71.9% | 36 | 33 | +24.5% | 47 |
| latest print Q3 2023 (2024-01-05 to 2024-01-12) | 2 | +52.5% | +46.4% to +52.5% | 2 | 1 | +26.2% | 2 |
| latest print Q4 2023 (2024-01-17 to 2024-04-12) | 13 | +54.2% | +33.3% to +71.9% | 13 | 13 | +28.0% | 13 |
| latest print Q1 2024 (2024-04-17 to 2024-07-12) | 13 | +55.0% | +41.0% to +67.8% | 13 | 12 | +31.1% | 13 |
| latest print Q2 2024 (2024-07-17 to 2024-10-11) | 13 | +45.5% | +24.0% to +56.6% | 10 | 8 | +20.8% | 11 |
| latest print Q3 2024 (2024-10-16 to 2024-12-20) | 10 | +17.4% | +4.9% to +29.2% | 0 | 0 | +12.5% | 10 |

Three years: none yet. One year: -8.2% to +40.1%. Against SPY over two years: -15.1 to +30.9 points. Largest drawdown within two years: -30.3% to -26.2%.

## 2025 and 2026 (no two-year label yet)

One-year view of the 52 dates from 2024-12-27 to 2025-12-19: CHEAP 4 dates, median +50%, all four beat SPY; FAIR 20, median +29%, 19 beat SPY; RICH 28, median +20%, 16 beat SPY.

## What the 2022-2026 labels suggest (hypotheses only)

- **The call held on 103 of 155 dates:** CHEAP 80 of 122, FAIR 10 of 18, RICH 13 of 15. By year 10 of 52, 44 of 52 and 49 of 51.
- **CHEAP was early by about a year.** The 42 CHEAP dates of 2022 returned a median of +17% in two years, 8 cleared the hurdle and none beat SPY: they bought before the regional-bank stress of 2023. From 2023-04-14 to 2024-07-12 all 66 CHEAP dates held (median +55%, 57 beat SPY).
- **The depth under the floor ordered the result.** At 20% or more under it (36 dates) 35 cleared the hurdle and 33 beat SPY, median +58%. Between 0 and 20% under (76 dates) 44 cleared it and 28 beat SPY. At 10% or more above it (21 dates) 1 cleared it and none beat SPY.
- **Rankings:** rank correlation with the two-year return -0.75 for the distance to the floor and for the P/E percentile, with the right sign in each of the three years; +0.14 for the model-against-market gap and -0.29, the wrong sign, for the proxy composite.
- **The tiers ordered the outcome:** median BUY +52%, ACCUMULATE +34%, WATCHLIST +31%, AVOID +17%.
- **RICH and FAIR from July to December 2024 were right on 21 of 23 dates,** at 12-15x earnings and 4% or more above the floor. In 2025 the same two classes have so far made +20% and +29% in a year.
- **The anchor again held last year's EPS.** $14 stood from January 2022 to January 2026 while the price halved and came back, so the class was the price against a fixed floor.

**What could be used from this, once tested elsewhere:** size a bank position by the discount to a floor built on normal EPS, not by the class alone, and expect to be early. One stock, three scored years, overlapping windows: about two independent
observations, around one bank stress and its recovery. Not evidence for a rule.

## Across 2008-2026

990 weekly dates, 2008-01-04 to 2026-12-18; 886 have a two-year label (to 2024-12-20). Printed by `retro/tools/all_years_summary.py PNC` and checked with `--check`.

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| CHEAP | 333 | 226 (68%) | 57% | +42.9% | +1.1 | 53% |
| FAIR | 137 | 91 (66%) | 54% | +35.1% | -1.8 | 45% |
| RICH | 416 | 223 (54%) | 43% | +15.2% | -8.9 | 39% |
| All | 886 | 540 (61%) |  | +29.4% | -2.7 | 46% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2008 | 43.69-81.21 | 16/9/28 | -4.9% | +2.3 | 2 | 29 of 53 |
| 2009 | 18.51-55.38 | 51/0/1 | +44.4% | -2.6 | 29 | 29 of 52 |
| 2010 | 51.32-69.64 | 15/0/37 | +7.6% | -16.4 | 0 | 36 of 52 |
| 2011 | 43.12-64.49 | 50/0/2 | +31.4% | -4.9 | 26 | 30 of 52 |
| 2012 | 54.34-66.78 | 35/10/7 | +42.0% | +0.4 | 49 | 46 of 52 |
| 2013 | 60.05-78.20 | 8/7/38 | +35.4% | +6.5 | 32 | 15 of 53 |
| 2014 | 78.77-92.51 | 0/46/5 | +8.5% | -3.5 | 2 | 42 of 51 |
| 2015 | 84.44-99.22 | 0/8/45 | +40.4% | +17.5 | 45 | 0 of 53 |
| 2016 | 80.62-117.96 | 0/19/33 | +74.2% | +37.9 | 44 | 6 of 52 |
| 2017 | 115.80-146.12 | 0/0/52 | +12.6% | -10.1 | 0 | 52 of 52 |
| 2018 | 111.49-162.45 | 0/0/52 | -15.1% | -32.8 | 2 | 50 of 52 |
| 2019 | 119.18-160.81 | 11/17/24 | +44.1% | -5.8 | 46 | 30 of 52 |
| 2020 | 85.19-158.83 | 25/3/25 | +54.5% | +27.0 | 47 | 25 of 53 |
| 2021 | 143.52-216.08 | 0/0/52 | -26.1% | -28.6 | 0 | 47 of 52 |
| 2022 | 149.42-223.73 | 42/8/2 | +6.8% | -28.6 | 8 | 10 of 52 |
| 2023 | 111.24-165.39 | 52/0/0 | +52.5% | +6.5 | 43 | 44 of 52 |
| 2024 | 146.12-214.72 | 28/10/13 | +46.4% | +7.1 | 38 | 49 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 213 | +46.3% | +4.3 | 57% |
| tier ACCUMULATE | 154 | +37.1% | -0.7 | 47% |
| tier WATCHLIST | 156 | +38.9% | -0.6 | 49% |
| tier AVOID | 363 | +14.6% | -10.1 | 36% |
| price below the EPP floor | 245 | +48.1% | +3.7 | 60% |
| price above the EPP floor | 641 | +16.6% | -5.6 | 40% |
| CHEAP on the highest EPS of the history | 132 | +33.9% | -9.9 | 39% |
| CHEAP on a lower EPS | 201 | +46.4% | +4.3 | 63% |
| label holds in every robustness variant | 533 | +17.1% | -9.5 | 35% |
| label changes in some variant | 353 | +39.2% | +4.9 | 61% |

- **The call held on 540 of 886 dates (61%).** Every class did about eleven to twelve points better than the same call on every date: CHEAP 68% against 57%, FAIR 66% against 54%, RICH 54% against 43%. That is a real but small edge over one stock, and it comes in blocks: whole years held
  (2017, 2018, 2024) or failed (2015, 2016, 2022).
- **The class ordered the median return,** +43% for CHEAP, +35% for FAIR, +15% for RICH, but only CHEAP matched SPY (+1 point; 53% of its dates beat it).
- **The distance to the floor was the best signal of the archive for this stock:** rank correlation -0.60 with the two-year return, right in 16 of 17 years (2014 is the exception). The P/E percentile says nearly the same (-0.58, 16 of 17). The 245 dates under the floor returned
  a median of +48% and 60% beat SPY; the 641 above it +17% and 40%. Even so, none of the 7 dates of 2008 and none of the 32 of 2022 beat SPY.
- **The entry price ranked the return the right way in all 17 years,** so within a year the level of the price mattered more than anything the model added.
- **The proxy composite did not help:** -0.17 overall, right in 9 years and wrong in 8. A bank's yearly signals are worst when the price is lowest.
- **CHEAP on EPS below its record did better than CHEAP on record EPS** (+46% against +34%; 63% against 39% beat SPY).
- **A label that held in every robustness variant was right more often** (73% against 42%), mostly RICH ones, and with a lower return.
- **What the encodings did:** National City's growth made 2009 CHEAP; the company's figures kept through two reclassifications set the anchors of 2010-2013 and of 2018; 2020's pandemic EPS made all of 2021 RICH and gives BEAR its -33% a year since. Each is disclosed with its class count in the README.

**What could be used from this, once tested on other tickers and periods:** for a large bank, buy in steps as the price falls below the floor (last full year's normal EPS at the median of the yearly low multiples), add with the depth of the discount, and be slow to add at 40% or more above it. Nineteen years of one stock hold
perhaps nine independent two-year windows. These are hypotheses, never inputs.
