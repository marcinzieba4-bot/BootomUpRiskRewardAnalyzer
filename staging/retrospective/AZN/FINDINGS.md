# AZN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the AZN weekly dates: 105 from 2008-01-04 to 2009-12-31, all AstraZeneca PLC (NYSE: AZN). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet, and never into another ticker's. The batch was scored
only after its point-in-time build, validation, README section and firewall result were committed and pushed (1c08842216, f12c1c4e90,
f16832fc73), on 2026-12-22. Every date has its 6-month, 1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is
+32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The tables come from
`retro/generators/azn/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +23.2% | +6.1% to +56.6% | 10 | 45 | +6.9% | 48 |
| FY07E $3.85 (2008-01-04 to 2008-01-25) | 4 | +23.4% | +13.7% to +24.6% | 0 | 4 | -1.9% | 4 |
| FY08E $3.73 (2008-02-01 to 2008-12-26) | 48 | +23.2% | +6.1% to +56.6% | 10 | 41 | +8.0% | 44 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +23.4% | +13.7% to +24.6% | 0 | 4 | -1.9% | 4 |
| latest print Q4 2007 (2008-02-01 to 2008-04-18) | 12 | +25.7% | +17.1% to +34.7% | 3 | 12 | +12.1% | 12 |
| latest print Q1 2008 (2008-04-25 to 2008-07-25) | 14 | +16.1% | +6.1% to +21.4% | 0 | 14 | +6.4% | 14 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | +22.9% | +12.4% to +55.5% | 3 | 13 | +0.3% | 13 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +29.4% | +25.8% to +56.6% | 4 | 2 | +20.5% | 5 |

Over three years 1 of the 52 dates cleared the hurdle and 42 beat SPY (range -1.2% to +52.8%). The deepest fall within two years was -27.3%
to -39.3%, to the low of March 2009.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +21.4% | +5.2% to +75.1% | 20 | 3 | +10.9% | 22 |
| FY08E $3.73 (2009-01-02 to 2009-01-23) | 4 | +29.9% | +24.0% to +32.5% | 1 | 0 | +18.4% | 1 |
| FY09E $4.2 (2009-01-30 to 2009-12-31) | 49 | +21.1% | +5.2% to +75.1% | 19 | 3 | +10.5% | 21 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +29.9% | +24.0% to +32.5% | 1 | 0 | +18.4% | 1 |
| latest print Q4 2008 (2009-01-30 to 2009-04-24) | 13 | +54.6% | +36.9% to +75.1% | 13 | 0 | +38.0% | 13 |
| latest print Q1 2009 (2009-05-01 to 2009-07-24) | 13 | +28.4% | +14.7% to +55.5% | 6 | 1 | +15.2% | 6 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +10.5% | +6.0% to +18.8% | 0 | 2 | +7.1% | 2 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +11.9% | +5.2% to +21.1% | 0 | 0 | +4.5% | 0 |

Over three years 7 of the 53 dates cleared the hurdle and none beat SPY (range +12.4% to +69.1%). The deepest fall within two years was
-18.8% to -27.3%.

## What the labels say

- **CHEAP made money on every date but seldom earned the hurdle.** The two-year total return was positive on all 105 dates (+5.2% to
  +75.1%), and 30 of 105 cleared +32.2%.
- **The call held on 70 of 105 dates for two different reasons.** In 2008 it held on 48 of 52 mostly by beating a falling SPY (45 dates;
  10 cleared the hurdle). In 2009 it held on 22 of 53 mostly by clearing the hurdle (20); SPY's rebound beat AZN on 50.
- **The price paid mattered more than the class.** The class never changed, so it separates nothing. All 13 dates between the Q4 2008 and
  Q1 2009 prints (7.3-9.2x the standing EPS) cleared the hurdle; none of the 23 from the Q2 2009 print on did.
- **The multiple did not return to its history.** Every date landed in the BEAR scenario band after two years. The window's median of
  17-22x comes from 1999-2004, and the CHEAP class rests on it. A hypothesis for the live model, to be tested on other tickers: a ten-year
  P/E window that opens on a peak in the sector's multiple overstates the upside of its scenarios.
- **Limits.** One ticker, two years, overlapping horizons and one class: these are far fewer than 105 independent observations.
