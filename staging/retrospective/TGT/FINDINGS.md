# TGT retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 TGT weekly dates, 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed them back into the method or the
fact sheet, and never into another ticker's. The batch was scored on 2026-12-23, after its build, validation outputs, README section and firewall result were
committed and pushed (7f2b20dbc, 92564abe9, 4426b35c6). The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there.
The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY. The year tables come from
`retro/generators/tgt/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +8.3% | -8.2% to +91.6% | 12 | 52 | -3.7% | 52 |
| FY07E $3.60 (guide figure) (2008-01-04 to 2008-02-22) | 8 | +0.8% | -8.2% to +3.6% | 0 | 8 | -17.2% | 8 |
| FY08E $3.33 (FY07's) (2008-02-27 to 2008-12-26) | 44 | +9.7% | -4.9% to +91.6% | 12 | 44 | +0.0% | 44 |
| latest print Q3 FY07 (2008-01-04 to 2008-02-22) | 8 | +0.8% | -8.2% to +3.6% | 0 | 8 | -17.2% | 8 |
| latest print Q4 FY07 (2008-02-27 to 2008-05-16) | 12 | +6.4% | -3.7% to +12.0% | 0 | 12 | -12.7% | 12 |
| latest print Q1 FY08 (2008-05-21 to 2008-08-15) | 13 | +8.4% | +1.4% to +19.4% | 0 | 13 | +3.3% | 13 |
| latest print Q2 FY08 (2008-08-20 to 2008-11-14) | 13 | +25.7% | -4.9% to +68.3% | 6 | 13 | +18.2% | 13 |
| latest print Q3 FY08 (2008-11-18 to 2008-12-26) | 6 | +74.4% | +68.7% to +91.6% | 6 | 6 | +55.3% | 6 |

Three years: 8 of 52 dates cleared the hurdle and 31 beat SPY (-8.9% to +85.0%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +21.8% | +7.0% to +107.6% | 17 | 14 | +30.9% | 21 |
| FY08E $3.33 (FY07's) (2009-01-02 to 2009-02-20) | 8 | +78.0% | +59.7% to +85.8% | 8 | 8 | +63.6% | 8 |
| FY09E $2.86 (FY08's) (2009-02-25 to 2009-12-31) | 45 | +19.8% | +7.0% to +107.6% | 9 | 6 | +22.4% | 13 |
| latest print Q3 FY08 (2009-01-02 to 2009-02-20) | 8 | +78.0% | +59.7% to +85.8% | 8 | 8 | +63.6% | 8 |
| latest print Q4 FY08 (2009-02-25 to 2009-05-15) | 12 | +41.6% | +19.0% to +107.6% | 6 | 2 | +47.2% | 6 |
| latest print Q1 FY09 (2009-05-21 to 2009-08-14) | 13 | +21.9% | +17.2% to +39.7% | 3 | 0 | +31.0% | 3 |
| latest print Q2 FY09 (2009-08-19 to 2009-11-13) | 13 | +10.5% | +7.0% to +17.8% | 0 | 0 | +7.5% | 0 |
| latest print Q3 FY09 (2009-11-18 to 2009-12-31) | 7 | +12.2% | +9.9% to +20.1% | 0 | 4 | +8.6% | 4 |

Three years: 20 of 53 dates cleared the hurdle and 27 beat SPY (+27.8% to +130.9%).

## What the labels suggest (hypotheses only)

- **One class, very different results.** Every date read CHEAP and BUY. The call held on 73 of 105 (52 of 2008's 52, 21 of 2009's 53). It beat SPY on 66 dates and cleared
  the hurdle on 29. The median two-year return was +14.8%.
- **The 2008 calls held by losing less than the market.** To early October 2008 the two-year returns ran from -8.2% to +25.7% while SPY did worse. The drawdown on the way was
  up to -56%. CHEAP said nothing about timing.
- **The depth of the discount separated the good dates, and the class did not show it.** By price over the EPS in force (groups cut after seeing the outcomes):

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 11x | 21 | +73.4% | 21 | 19 |
  | 11-14x | 19 | +28.2% | 8 | 10 |
  | 14-16x | 37 | +9.7% | 0 | 24 |
  | 16x and above | 28 | +9.5% | 0 | 13 |

  Rank correlation with the two-year return: P/E -0.73, adjusted gap +0.43, proxy composite +0.12. Neighbouring weeks overlap, so this is close to one
  episode (the low of March 2009), not 105 tests.
- **The operating signals did not rank returns.** The composite was 1.30-1.70 throughout, and its weakest readings include the best entry dates.
- **Robustness flagged the thin calls.** 14 dates had a variant reading RICH or FAIR: 3 of them held. Of the 91 without one, 70 held.
- **From April 2009 the rebound in SPY beat the stock.** No date from 2009-03-13 to 2009-11-13 beat SPY, though all returned +7% or more.
- **Landing.** The two-year price fell nearest the BEAR scenario on 60 dates and BASE on 45, never BULL. The decade's median multiple (20-22x) did not come back within two years.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 3 in the 2026 profile. Label only.
