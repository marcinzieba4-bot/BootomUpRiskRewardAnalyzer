# AMZN retrospective findings (hindsight)

Patterns in `outcome.json` for the 105 AMZN weekly dates from 2008-01-04 to 2009-12-31. They are **labels and hypotheses**: never feed them back into the method or the fact
sheet, and never into another ticker's. The batch was scored on 2026-12-23, after its build, validation outputs, README section and firewall result were committed and pushed
(f866dc04f, e48120c30, 1f7b20ec2). The hurdle is 15% a year, +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat SPY, RICH should
miss both, FAIR should land within 15 points of SPY. The year tables come from `retro/generators/amzn/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-01-25) | 4 | +59.4% | +50.8% to +60.7% | 4 | 4 | +13.4% | 0 |
| class CHEAP, legacy tier ACCUMULATE (2008-02-01 to 2008-12-26) | 20 | +75.3% | +51.8% to +252.6% | 20 | 20 | +50.2% | 20 |
| class CHEAP, legacy tier BUY (2008-02-29 to 2008-12-12) | 15 | +225.1% | +51.6% to +335.2% | 15 | 15 | +156.3% | 15 |
| class FAIR, legacy tier ACCUMULATE (2008-04-04 to 2008-10-31) | 8 | +71.5% | +52.3% to +188.7% | 8 | 8 | +39.8% | 0 |
| class FAIR, legacy tier WATCHLIST (2008-08-08 to 2008-08-29) | 4 | +56.7% | +44.3% to +59.4% | 4 | 4 | +47.9% | 0 |
| class CHEAP, legacy tier WATCHLIST (2008-09-19 to 2008-09-19) | 1 | +83.1% | +83.1% to +83.1% | 1 | 1 | +54.0% | 1 |
| FY07E $0.45 (FY06's) (2008-01-04 to 2008-01-25) | 4 | +59.4% | +50.8% to +60.7% | 4 | 4 | +13.4% | 0 |
| FY08E $1.12 (FY07's) (2008-02-01 to 2008-12-26) | 48 | +77.5% | +44.3% to +335.2% | 48 | 48 | +50.8% | 36 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +59.4% | +50.8% to +60.7% | 4 | 4 | +13.4% | 0 |
| latest print Q4 2007 (2008-02-01 to 2008-04-18) | 12 | +78.1% | +59.0% to +101.1% | 12 | 12 | +38.0% | 10 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | +62.1% | +51.6% to +77.6% | 13 | 13 | +43.3% | 8 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +75.3% | +44.3% to +225.1% | 13 | 13 | +54.9% | 9 |
| latest print Q3 2008 (2008-10-24 to 2008-12-26) | 10 | +252.6% | +188.7% to +335.2% | 10 | 10 | +170.1% | 9 |

Three years: all 52 dates cleared the hurdle and beat SPY (+108.2% to +424.4%).

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier ACCUMULATE (2009-01-02 to 2009-02-27) | 5 | +231.1% | +164.4% to +265.9% | 5 | 5 | +152.5% | 5 |
| class CHEAP, legacy tier BUY (2009-01-23 to 2009-03-06) | 5 | +192.0% | +178.3% to +250.4% | 5 | 5 | +141.5% | 5 |
| class FAIR, legacy tier ACCUMULATE (2009-03-13 to 2009-03-27) | 3 | +142.5% | +131.3% to +144.9% | 3 | 3 | +114.9% | 0 |
| class FAIR, legacy tier WATCHLIST (2009-04-03 to 2009-09-11) | 18 | +150.0% | +110.5% to +181.2% | 18 | 18 | +110.7% | 0 |
| class RICH, legacy tier AVOID (2009-04-24 to 2009-12-31) | 22 | +115.1% | +28.0% to +165.1% | 20 | 22 | +82.5% | 0 |
| FY08E $1.12 (FY07's) (2009-01-02 to 2009-01-23) | 4 | +250.4% | +231.1% to +265.9% | 4 | 4 | +173.9% | 4 |
| FY09E $1.49 (FY08's) (2009-01-30 to 2009-12-31) | 49 | +140.8% | +28.0% to +199.2% | 47 | 49 | +100.7% | 6 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +250.4% | +231.1% to +265.9% | 4 | 4 | +173.9% | 4 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | +164.4% | +130.4% to +199.2% | 12 | 12 | +118.1% | 6 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +148.0% | +115.1% to +181.2% | 13 | 13 | +99.2% | 0 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +147.0% | +110.5% to +166.3% | 13 | 13 | +106.9% | 0 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +43.9% | +28.0% to +98.1% | 9 | 11 | +48.8% | 0 |

Three years: all 53 dates cleared the hurdle and beat SPY (+70.4% to +267.5%).

## What the labels suggest (hypotheses only)

- **Nearly every date was a good entry, whatever the class.** 103 of 105 dates cleared the two-year hurdle and all 105 beat SPY (median return +121.8%). So the call "held" on
  every CHEAP date (46 of 46) and on no FAIR (0 of 33) or RICH (0 of 26) date. That says how the stock did, not that the classes worked.
- **CHEAP did not beat FAIR.** Median two-year returns: CHEAP +127.3%, FAIR +137.6%, RICH +82.9%. RICH was the weakest group, but even it beat SPY by a median 69 points.
- **RICH hid two different situations.** In January 2008 it rested on FY2006's $0.45; one print later the EPS in force was $1.12. In 2009 it rested on FY2008's $1.49, a completed
  year's EPS under a stock priced on growth. The two dates that missed the hurdle are the last two (2009-12-24 and 2009-12-31, 90-93x).
- **The multiple ranked returns, the composite did not.** Rank correlation with the two-year return: P/E -0.91, adjusted gap +0.32, proxy composite -0.35. The best entries
  were October 2008 to January 2009 at 34-51x. Neighbouring weeks overlap, so this is close to one episode, not 105 tests.
- **A CHEAP call was no protection on the way.** Dates to August 2008 later drew down 57-61% (low of $35.03 on 2008-11-20), most of them CHEAP or FAIR.
- **Dates on which all robustness variants agreed held less often** (5 of 21; 16 of them are RICH) than dates with two states (38 of 56). Dates with three states held on 3 of 28.
- **Landing.** The two-year price fell nearest BULL on 58 dates, BASE on 25 and XBULL on 22, never BEAR. BEAR's -43.9% a year comes from FY2004's tax benefit leaving the base.
- **The kind held:** DURABLE, risk 2 then; DURABLE, risk 1 in the 2026 profile that `retro_tool outcome` copies into each file. Label only.
