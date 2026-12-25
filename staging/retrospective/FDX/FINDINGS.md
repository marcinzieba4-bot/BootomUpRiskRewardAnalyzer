# FDX retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 FDX weekly dates from 2008-01-04 to 2009-12-31, all FedEx Corporation (NYSE: FDX). They are **labels and hypotheses**: never feed them back into the method or the fact
sheet, and never into another ticker's. The batch was scored on 2026-12-25, only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed (4ac9bd80e, 0190076b6,
0a4b9ddc5, 416f300f8). Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the
hurdle or beat the benchmark (SPY), FAIR should land within 15 points of SPY, RICH should miss the hurdle and lag SPY. The tables come from `retro/generators/fdx/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 48 | +0.5% | -12.7% to +58.0% | 9 | 43 | -3.5% | 45 |
| class FAIR, legacy tier ACCUMULATE (2008-08-08 to 2008-09-19) | 4 | -6.4% | -7.7% to -2.2% | 0 | 3 | -7.8% | 4 |
| FY08E $6.55 (2008-01-04 to 2008-06-13) | 24 | -3.3% | -12.7% to +5.6% | 0 | 24 | -22.0% | 24 |
| FY09E $5 (2008-06-19 to 2008-12-05) | 25 | +1.7% | -7.7% to +58.0% | 6 | 19 | +4.7% | 22 |
| FY09E $4.12 (2008-12-12 to 2008-12-26) | 3 | +54.0% | +47.8% to +54.7% | 3 | 3 | +38.1% | 3 |
| latest print Q2 FY08 (2008-01-04 to 2008-03-14) | 11 | -2.8% | -12.7% to +4.9% | 0 | 11 | -24.8% | 11 |
| latest print Q3 FY08 (2008-03-20 to 2008-06-13) | 13 | -3.9% | -9.7% to +5.6% | 0 | 13 | -19.2% | 13 |
| latest print Q4 FY08 (2008-06-19 to 2008-09-12) | 13 | -1.8% | -7.0% to +7.9% | 0 | 13 | +0.2% | 13 |
| latest print Q1 FY09 (2008-09-19 to 2008-12-12) | 13 | +35.6% | -7.7% to +58.0% | 7 | 7 | +28.4% | 10 |
| latest print Q2 FY09 (2008-12-19 to 2008-12-26) | 2 | +54.0% | +47.8% to +54.0% | 2 | 2 | +39.4% | 2 |

3y (52 dates with one): 0 of 52 cleared, 23 beat SPY; range -17.4% to +46.0%
1-year total returns: -58.4% to +44.1%. 2-year return less SPY: -14.6 to +19.5 points.
Deepest fall inside the two years: -65.3% to -46.8%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-03-27) | 13 | +85.9% | +45.7% to +150.6% | 13 | 13 | +68.7% | 13 |
| class RICH, legacy tier BUY (2009-04-03 to 2009-06-12) | 11 | +75.2% | +58.7% to +91.8% | 11 | 11 | +61.9% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-06-18 to 2009-07-10) | 3 | +79.4% | +69.2% to +79.5% | 3 | 3 | +63.7% | 0 |
| class RICH, legacy tier WATCHLIST (2009-06-26 to 2009-07-17) | 2 | +67.5% | +54.0% to +67.5% | 2 | 2 | +59.7% | 0 |
| class RICH, legacy tier AVOID (2009-07-24 to 2009-12-31) | 24 | +1.6% | -7.0% to +44.2% | 1 | 2 | +15.9% | 22 |
| FY09E $4.12 (2009-01-02 to 2009-06-12) | 24 | +78.4% | +45.7% to +150.6% | 24 | 24 | +64.9% | 13 |
| FY10E $3.76 (2009-06-18 to 2009-12-11) | 26 | +7.6% | -7.0% to +79.5% | 6 | 7 | +21.5% | 19 |
| FY10E $3.6 (2009-12-18 to 2009-12-31) | 3 | +1.2% | +1.1% to +4.0% | 0 | 0 | +3.4% | 3 |
| latest print Q2 FY09 (2009-01-02 to 2009-03-13) | 11 | +79.4% | +45.7% to +150.6% | 11 | 11 | +66.9% | 11 |
| latest print Q3 FY09 (2009-03-20 to 2009-06-12) | 13 | +75.6% | +58.7% to +115.3% | 13 | 13 | +63.5% | 2 |
| latest print Q4 FY09 (2009-06-18 to 2009-09-11) | 13 | +29.5% | -3.8% to +79.5% | 6 | 7 | +36.3% | 6 |
| latest print Q1 FY10 (2009-09-18 to 2009-12-11) | 13 | -4.2% | -7.0% to +17.2% | 0 | 0 | +13.7% | 13 |
| latest print Q2 FY10 (2009-12-18 to 2009-12-31) | 3 | +1.2% | +1.1% to +4.0% | 0 | 0 | +3.4% | 3 |

3y (53 dates with one): 25 of 53 cleared, 23 beat SPY; range +2.4% to +152.2%
1-year total returns: +6.6% to +144.4%. 2-year return less SPY: -22.2 to +63.0 points.
Deepest fall inside the two years: -46.8% to -26.7%.

## What the labels suggest (hypotheses only)

- **The call held on 84 of 105 dates: CHEAP 58 of 61, FAIR 4 of 4, RICH 22 of 40.** But 36 of the 58 held CHEAP dates only beat SPY and missed the hurdle: a buyer of January to mid-September 2008 earned
  -13% to +8% in two years, after a fall of up to 65%.
- **The turn to RICH came too early.** The 18 missed RICH dates run from 2009-04-03 to 2009-08-14 ($45-66). The first 17 of them, to 2009-07-24, all cleared the hurdle (+44% to +92%). BASE took revenue falling
  14 to 20% as the trend of the next two years, while much of that fall was price: the U.S. domestic yield fell 12 to 19% (fuel surcharges, weights and rates) and U.S. domestic packages less than 1%, though
  International Priority packages fell 12 to 13%.
- **The tier was right where the class was wrong.** From April to mid-June 2009 the tier stayed BUY beside a RICH class, and all 11 dates cleared the hurdle. The tier reads the price against BEAR and BULL and was
  not moved by the signals. BUY as a whole: 33 of 72 cleared, 67 of 72 beat SPY.
- **From late September 2009 RICH and AVOID agreed and held.** From 2009-09-18, at $73 to $88, the two-year returns were -7% to +17%, behind SPY on every date.
- **Distance to the panic floor ordered the dates.** More than 10% under it, 13 of 13 dates cleared the hurdle (median +92%); up to 10% under, 16 of 35 (+30%); up to 20% above, 9 of 29 (+2%); further above,
  1 of 28 (+1%). Its rank correlation with the two-year return is -0.51 and with the return over SPY -0.74.
- **The signals pointed the wrong way** (rank correlation of the proxy composite with the two-year return -0.50): highest in spring 2008, lowest from March to mid-December 2009.
- **Three years were kinder only to 2009:** 25 of its 53 dates cleared the three-year hurdle, none of 2008's 52.

**What could be used from this, once tested elsewhere:** when class and tier disagree in a slump, look at the distance to the panic floor before trusting a RICH that rests on falling reported revenue; and check
whether a revenue fall is volume or price (here fuel surcharges). Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations).
They are not evidence for a rule.
