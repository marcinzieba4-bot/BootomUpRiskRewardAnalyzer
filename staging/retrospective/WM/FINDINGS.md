# WM retrospective findings (hindsight)

Patterns seen in `outcome.json` for the WM weekly dates: 105 from 2008-01-04 to 2009-12-31, all Waste Management, Inc. (NYSE: WMI, then
WM). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (6e15f78ac, a1277f76f, 54d537f1d,
cea4a6a53, 0cec19b1d), on 2026-11-30. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1, "Waste Management: landfill/collection moat ...") was first seen there, after every model had
been built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends
($0.24-$0.29 a quarter in the range). The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the
hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it, FAIR sits between. Tables from
`retro/generators/wm/findings_tables.py 2008,2009`.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +6.6% | -10.1% to +50.3% | 2 | 41 | -8.4% | 42 |
| FY07E $2.05 (the Q3 2007 release's $2.03-2.07) (2008-01-04 to 2008-02-08) | 6 | +17.2% | +3.0% to +18.4% | 0 | 6 | -5.7% | 6 |
| FY08E $2.21 (the Q4 2007 release's $2.19-2.23) (2008-02-14 to 2008-04-25) | 11 | +7.4% | +0.5% to +11.1% | 0 | 11 | -10.3% | 11 |
| FY08E $2.21 (the Q1 2008 release's $2.19-2.23) (2008-04-30 to 2008-07-25) | 13 | -6.3% | -10.1% to +2.4% | 0 | 13 | -14.2% | 13 |
| FY08E $2.21 (the Q2 2008 release's $2.19-2.23) (2008-07-30 to 2008-12-26) | 22 | +22.0% | +1.3% to +50.3% | 2 | 11 | +8.5% | 12 |
| latest print Q3 2007 (2008-01-04 to 2008-02-08) | 6 | +17.2% | +3.0% to +18.4% | 0 | 6 | -5.7% | 6 |
| latest print Q4 2007 (2008-02-14 to 2008-04-25) | 11 | +7.4% | +0.5% to +11.1% | 0 | 11 | -10.3% | 11 |
| latest print Q1 2008 (2008-04-30 to 2008-07-25) | 13 | -6.3% | -10.1% to +2.4% | 0 | 13 | -14.2% | 13 |
| latest print Q2 2008 (2008-07-30 to 2008-10-24) | 13 | +4.6% | +1.3% to +50.3% | 2 | 11 | -5.9% | 12 |
| latest print Q3 2008 (2008-10-31 to 2008-12-26) | 9 | +25.3% | +20.1% to +28.0% | 0 | 0 | +10.5% | 0 |
3y (52 dates with one): 0 of 52 cleared, 34 beat SPY; range -11.7% to +45.4%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-11-20) | 47 | +34.9% | +3.8% to +69.1% | 24 | 5 | +25.2% | 27 |
| class FAIR, legacy tier BUY (2009-11-27 to 2009-12-18) | 4 | +1.9% | -0.5% to +3.2% | 0 | 0 | +6.5% | 3 |
| class RICH, legacy tier BUY (2009-12-24 to 2009-12-31) | 2 | +4.7% | +4.5% to +4.7% | 0 | 0 | +3.8% | 2 |
| FY08E $2.21 (the Q2 2008 release's $2.19-2.23) (2009-01-02 to 2009-02-06) | 6 | +24.2% | +16.3% to +34.9% | 1 | 0 | +7.0% | 1 |
| FY09E $2.22 (the last full year, FY08's $2.22) (2009-02-13 to 2009-07-24) | 24 | +48.8% | +31.0% to +69.1% | 23 | 2 | +31.2% | 23 |
| FY09E $1.97 (the Q2 2009 release's $1.95-1.99) (2009-07-31 to 2009-10-23) | 13 | +15.1% | +6.2% to +24.0% | 0 | 3 | +20.6% | 3 |
| FY09E $1.97 (the Q3 2009 release's $1.95-1.99) (2009-10-30 to 2009-12-31) | 10 | +4.5% | -0.5% to +21.5% | 0 | 0 | +7.0% | 5 |
| latest print Q3 2008 (2009-01-02 to 2009-02-06) | 6 | +24.2% | +16.3% to +34.9% | 1 | 0 | +7.0% | 1 |
| latest print Q4 2008 (2009-02-13 to 2009-04-24) | 11 | +51.9% | +38.1% to +69.1% | 11 | 0 | +32.9% | 11 |
| latest print Q1 2009 (2009-04-30 to 2009-07-24) | 13 | +46.2% | +31.0% to +57.2% | 12 | 2 | +29.6% | 12 |
| latest print Q2 2009 (2009-07-31 to 2009-10-23) | 13 | +15.1% | +6.2% to +24.0% | 0 | 3 | +20.6% | 3 |
| latest print Q3 2009 (2009-10-30 to 2009-12-31) | 10 | +4.5% | -0.5% to +21.5% | 0 | 0 | +7.0% | 5 |
3y (53 dates with one): 3 of 53 cleared, 0 beat SPY; range +8.0% to +64.3%

## What the labels suggest (hypotheses only)

- **The calls held on 74 of 105 dates:** CHEAP on 69 of 99, FAIR on 3 of 4, RICH on 2 of 2. Every one was legacy tier BUY.
- **CHEAP in 2008 meant "beat a falling market", not "clear the hurdle":** the 52 CHEAP dates of 2008 returned -10% to +50% over two
  years (median +6.6%), only 2 cleared the hurdle, 41 beat SPY. The dates of spring 2008 at 15-17x the FY2008 projection returned -10% to
  +11%; the class rested on the window's 2001-2003 multiples (29-41x in 2001), which put a 16-17x price at the 14th-35th percentile of
  WM's own range (the sensitivity's FY2001-excluded and five-year-window readings, 21 and 20 classes, are the hypothesis to test, never a
  change to this archive). No 2008 entry cleared the hurdle over three years either.
- **The best entries were the deepest discounts:** the 24 dates of February-July 2009 (FY08's $2.22 standing, 10.5-13.2x, the 0th-8th
  percentile, the price 12-30% under the EPP floor) returned +31% to +69% over two years and 23 cleared the hurdle, though only 2 beat a
  rebounding SPY. The CHEAP dates from the Q2 2009 print (14-16x) returned +6% to +24% and none cleared it.
- **The late-2009 FAIR and RICH dates** (16.7-17.2x, BASE -10.7%/yr on revenues falling 14%) returned -0.5% to +4.7% over two years: the
  calls held, but on a BASE that read a 2009 revenue drop (commodity, fuel-surcharge and volume declines) as the forward rate.
- **Drawdowns were moderate for a 2008 entry** (-34% to -43% within two years); the yield signal (BULL on every
  date) and the volume signal (BEAR on every date from Q3 2007) never changed state, so the class moved with the price and the window.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile (risk 1). Label only.
- One stock and two years: the pattern "an early low-EPS year in the window makes a steady compounder look cheap" is a hypothesis to test
  on other tickers whose history starts after losses, not a rule.
