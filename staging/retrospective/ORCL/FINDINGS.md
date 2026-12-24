# ORCL retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 105 ORCL weekly dates from 2008-01-04 to 2009-12-31 (Oracle Corporation, NASDAQ: ORCL). They are **labels and hypotheses**: never feed them back into the method or
the fact sheet, and never into another ticker's. The batch was scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed
(403dec9b97, 2362462ed6, 14b433828a, 3cf4b9123b), on 2026-12-24. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 3) was first seen there. Every date has its 6-month,
1-, 2- and 3-year horizons, with the dividends paid in each. The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY). The
tables come from `retro/generators/orcl/findings_tables.py 2008,2009`.


## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 42 | +29.4% | -0.4% to +83.0% | 20 | 42 | +11.8% | 42 |
| class CHEAP, legacy tier ACCUMULATE (2008-04-18 to 2008-06-20) | 7 | +12.7% | +2.0% to +23.8% | 0 | 7 | +4.4% | 7 |
| class FAIR, legacy tier WATCHLIST (2008-05-30 to 2008-05-30) | 1 | -0.1% | -0.1% to -0.1% | 0 | 1 | +0.5% | 0 |
| class CHEAP, legacy tier WATCHLIST (2008-06-06 to 2008-06-13) | 2 | +1.4% | -0.4% to +1.4% | 0 | 2 | +2.4% | 2 |
| FY08E $0.81 (2008-01-04 to 2008-06-20) | 25 | +20.2% | -0.4% to +33.7% | 5 | 25 | +5.0% | 24 |
| FY09E $1.06 (2008-06-27 to 2008-12-26) | 27 | +38.4% | -0.4% to +83.0% | 15 | 27 | +19.6% | 27 |
| latest print Q2 FY08 (2008-01-04 to 2008-03-20) | 12 | +23.7% | +13.2% to +32.4% | 3 | 12 | +8.5% | 12 |
| latest print Q3 FY08 (2008-03-28 to 2008-06-20) | 13 | +12.7% | -0.4% to +33.7% | 2 | 13 | +4.4% | 12 |
| latest print Q4 FY08 (2008-06-27 to 2008-09-12) | 12 | +11.3% | -0.4% to +29.3% | 0 | 12 | +9.6% | 12 |
| latest print Q1 FY09 (2008-09-19 to 2008-12-12) | 13 | +70.0% | +32.2% to +81.1% | 13 | 13 | +43.4% | 13 |
| latest print Q2 FY09 (2008-12-19 to 2008-12-26) | 2 | +83.0% | +78.9% to +83.0% | 2 | 2 | +45.3% | 2 |
3y (52 dates with one): 33 of 52 cleared, 51 beat SPY; range +12.7% to +106.5%
1-year total returns: -23.8% to 44.0%. 2-year return less SPY: 12.8 to 46.8 points.
Deepest fall inside the two years: -41.1% to -24.8%.

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +54.0% | +6.2% to +129.2% | 44 | 51 | +42.5% | 51 |
| FY09E $1.06 (2009-01-02 to 2009-06-19) | 25 | +83.8% | +51.5% to +129.2% | 25 | 25 | +48.9% | 25 |
| FY10E $1.09 (2009-06-25 to 2009-12-31) | 28 | +40.6% | +6.2% to +67.6% | 19 | 26 | +40.4% | 26 |
| latest print Q2 FY09 (2009-01-02 to 2009-03-13) | 11 | +92.5% | +71.9% to +129.2% | 11 | 11 | +53.9% | 11 |
| latest print Q3 FY09 (2009-03-20 to 2009-06-19) | 14 | +81.5% | +51.5% to +93.3% | 14 | 14 | +45.1% | 14 |
| latest print Q4 FY09 (2009-06-25 to 2009-09-11) | 12 | +40.1% | +14.0% to +67.6% | 7 | 12 | +38.7% | 12 |
| latest print Q1 FY10 (2009-09-18 to 2009-12-11) | 13 | +43.4% | +32.1% to +61.7% | 12 | 13 | +42.5% | 13 |
| latest print Q2 FY10 (2009-12-18 to 2009-12-31) | 3 | +6.3% | +6.2% to +21.8% | 0 | 1 | +27.9% | 1 |
3y (53 dates with one): 20 of 53 cleared, 28 beat SPY; range +30.7% to +111.3%
1-year total returns: 2.5% to 73.8%. 2-year return less SPY: -10.6 to 43.5 points.
Deepest fall inside the two years: -31.9% to -19.0%.

## What the labels suggest (hypotheses only)

- **CHEAP held on 102 of 104 dates, but mostly against the market.** 64 of the 105 dates cleared the hurdle (20 of 52 in 2008, 44 of 53 in 2009). Of the 40 dates to 2008-10-03 only 8 cleared it, yet every one
  beat SPY. The two CHEAP misses are the last two dates, 2009-12-24 and 12-31 (+6% over two years). The one FAIR date (2008-05-30, -0.1%) did not hold either: it beat SPY by 18.6 points.
- **The distance to the panic floor ordered the dates, the class did not.** Below the floor all 23 dates cleared the hurdle (median +82%); up to 15% above it 22 of 24 (+62%); 15-25% above it 19 of 36 (+32%); more than
  25% above it none of 22 (+12%). The rank correlation of the gap with the two-year return is -0.86, against -0.75 for the price alone. Against SPY it is only -0.29: most of the order is the market's own fall and recovery.
- **The signals pointed the wrong way in time.** The proxy composite was highest (3.05) before the fall and lowest (1.85-2.0) before good returns; its rank correlation with the two-year return is -0.44. With the return
  over SPY it is +0.45. The adjusted gap shows +0.02 and +0.54. Strong growth went with a better result than the market's, not with a better absolute one.
- **The earnings base was sound.** The $1.06 used through the recession was followed by $1.09, so the multiple, not the EPS, carried the outcome. Two-year prices landed at BASE on 74 dates, BULL on 19 and BEAR on 12.
- **The one large encoding call was the exclusion of fiscal 2000.** Keeping its $1.05 would have turned 37 dates between 2008-04-18 and 2009-12-31 to FAIR or RICH.

**What could be used from this, once tested elsewhere:** the gap to the floor may say more about size and timing than a class that hardly changes, and a high signal score may be better read as "should beat the market" than as "will clear
15% a year". Both are observations on one stock through one crash, with overlapping two-year windows (effectively two or three independent observations). They are not evidence for a rule.
