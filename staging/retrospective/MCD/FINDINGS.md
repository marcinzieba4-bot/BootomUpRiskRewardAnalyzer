# MCD retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 MCD weekly dates, 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed them back into the method or the
fact sheet, and never into another ticker's. The batch was scored on 2026-12-23, after its build, validation outputs, README section and firewall result were
committed and pushed (116931086, d1e959461, fc981bb2b). The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`) was first seen there.
The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should miss the hurdle and trail SPY, FAIR should land within
15 points of SPY. The year tables come from `retro/generators/mcd/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-25) | 4 | +23.4% | +16.5% to +25.9% | 0 | 4 | +6.5% | 0 |
| class CHEAP, legacy tier BUY (2008-01-29 to 2008-11-21) | 25 | +28.2% | +19.7% to +52.0% | 6 | 24 | +8.5% | 25 |
| class FAIR, legacy tier ACCUMULATE (2008-05-02 to 2008-12-26) | 10 | +31.4% | +21.3% to +35.1% | 3 | 7 | +8.3% | 2 |
| class CHEAP, legacy tier ACCUMULATE (2008-05-09 to 2008-11-28) | 6 | +26.6% | +20.1% to +41.5% | 2 | 6 | +8.6% | 6 |
| class FAIR, legacy tier WATCHLIST (2008-08-08 to 2008-12-05) | 7 | +22.7% | +15.4% to +34.0% | 1 | 6 | +2.5% | 1 |
| FY07E $2.30 (FY06's) (2008-01-04 to 2008-01-25) | 4 | +23.4% | +16.5% to +25.9% | 0 | 4 | +6.5% | 0 |
| FY08E $3.23 (FY07's) (2008-01-29 to 2008-12-26) | 48 | +26.7% | +15.4% to +52.0% | 12 | 43 | +7.8% | 34 |
| latest print Q3 FY07 (2008-01-04 to 2008-01-25) | 4 | +23.4% | +16.5% to +25.9% | 0 | 4 | +6.5% | 0 |
| latest print Q4 FY07 (2008-01-29 to 2008-04-18) | 12 | +28.2% | +19.7% to +30.9% | 0 | 12 | +7.3% | 12 |
| latest print Q1 FY08 (2008-04-23 to 2008-07-18) | 13 | +22.7% | +20.1% to +28.8% | 0 | 13 | +4.4% | 10 |
| latest print Q2 FY08 (2008-07-24 to 2008-10-17) | 13 | +25.2% | +15.4% to +51.8% | 2 | 13 | +5.1% | 3 |
| latest print Q3 FY08 (2008-10-23 to 2008-12-26) | 10 | +41.5% | +33.1% to +52.0% | 10 | 5 | +18.3% | 9 |

Three years: 26 of 52 dates cleared the hurdle and all 52 beat SPY (+34.8% to +82.5%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier WATCHLIST (2009-01-02 to 2009-01-02) | 1 | +27.2% | +27.2% to +27.2% | 0 | 0 | +11.2% | 1 |
| class FAIR, legacy tier ACCUMULATE (2009-01-09 to 2009-01-16) | 2 | +31.3% | +31.0% to +31.3% | 0 | 0 | +19.6% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2009-01-23 to 2009-01-23) | 1 | +36.7% | +36.7% to +36.7% | 1 | 0 | +23.4% | 1 |
| class CHEAP, legacy tier BUY (2009-01-27 to 2009-12-31) | 49 | +57.0% | +34.0% to +68.4% | 49 | 31 | +34.2% | 49 |
| FY08E $3.23 (FY07's) (2009-01-02 to 2009-01-23) | 4 | +31.3% | +27.2% to +36.7% | 1 | 0 | +19.6% | 2 |
| FY09E $3.76 (FY08's) (2009-01-27 to 2009-12-31) | 49 | +57.0% | +34.0% to +68.4% | 49 | 31 | +34.2% | 49 |
| latest print Q3 FY08 (2009-01-02 to 2009-01-23) | 4 | +31.3% | +27.2% to +36.7% | 1 | 0 | +19.6% | 2 |
| latest print Q4 FY08 (2009-01-27 to 2009-04-17) | 12 | +45.5% | +34.0% to +54.9% | 12 | 0 | +32.7% | 12 |
| latest print Q1 FY09 (2009-04-23 to 2009-07-17) | 13 | +51.5% | +42.1% to +59.3% | 13 | 7 | +33.0% | 13 |
| latest print Q2 FY09 (2009-07-24 to 2009-10-16) | 13 | +63.1% | +60.9% to +67.6% | 13 | 13 | +40.8% | 13 |
| latest print Q3 FY09 (2009-10-23 to 2009-12-31) | 11 | +63.2% | +51.2% to +68.4% | 11 | 11 | +33.8% | 11 |

Three years: 50 of 53 dates cleared the hurdle and 52 beat SPY (+44.8% to +105.2%).

## What the labels suggest (hypotheses only)

- **Every CHEAP date held, and so would most calls on this stock.** All 81 CHEAP dates cleared the hurdle or beat SPY. But no date of the 105 lost money over two years (+15.4% to +68.4%, median +41.6%), 62 cleared
  the hurdle and 78 beat SPY. The class did not have to be right to hold.
- **The four RICH calls were wrong on the test.** They returned +16.5% to +25.9%, under the +32.2% hurdle, but each beat SPY by a wide margin. They rested on 2006's $2.30, a year old, in the last weeks before the 2007 results.
- **FAIR was right about the level and missed the comparison.** The 20 FAIR dates have the lowest returns after RICH (median +25.4%); 4 cleared the hurdle, 13 beat SPY, and only 4 landed within 15 points of it.
- **The multiple ranked the two-year returns.** By price over the EPS in force (groups cut after seeing the outcomes):

  | P/E | Dates | Median 2-yr return | Cleared the hurdle | Beat SPY |
  |---|---|---|---|---|
  | below 15x | 19 | +57.9% | 19 | 10 |
  | 15-16x | 22 | +51.8% | 21 | 13 |
  | 16-18x | 33 | +36.7% | 17 | 31 |
  | 18x and above | 31 | +25.0% | 5 | 24 |

  Rank correlation with the two-year return: P/E -0.75, adjusted gap +0.33, proxy composite -0.21. Much of it is the step in the anchor: within the 49 dates of 2009 on $3.76 the P/E correlation is +0.10. Neighbouring weeks
  overlap, so this is close to one episode, not 105 tests.
- **Return and excess return point opposite ways.** The dates of 2008-11-21 to 2009-04-23 earned +27% to +55% and nearly all trailed SPY, by up to 44 points: a stock that falls little also rebounds less. SPY's low of March 2009 decided this, not anything in the models.
- **The operating signals did not rank returns.** The composite was 2.40-3.05, and its weakest print (Q1 FY09) was followed by a median +51.5%.
- **Robustness flagged the thin calls.** Where all eight variants agreed (33 dates) every call held; with two states 44 of 49; with all three 8 of 23.
- **The largest encoding call moves the labels in the direction a hindsight-driven choice would.** At the reported $1.93 for 2007 the 52 dates from 2008-01-29 to 2009-01-23 would read RICH, and 49 of them cleared the hurdle or beat SPY.
  The rule and its source date from before the outcome (retro/README.md, "MCD"), but a user of this archive should know that the good record of 2008 hangs on it.
- **Drawdowns** on the way were -9.5% to -22.9%. **Landing:** the two-year price fell nearest BULL on 57 dates and BASE on 48.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile. Label only.
