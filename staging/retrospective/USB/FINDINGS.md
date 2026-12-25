# USB retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 USB weekly dates from 2008-01-04 to 2009-12-31 (U.S. Bancorp, NYSE: USB). They are **labels and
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
