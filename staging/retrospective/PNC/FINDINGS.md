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
