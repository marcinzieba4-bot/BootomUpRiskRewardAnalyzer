# MMM retrospective findings (hindsight)

Patterns seen in `outcome.json` for the MMM weekly dates: 105 from 2008-01-04 to 2009-12-31, all 3M Company (NYSE: MMM). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (258c69828, a4e6780cf and 6ce664763, d4bef59cf and ca7554a5d,
61790b05d), on 2026-11-30. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today
DURABLE, risk 3, "3M: diversified industrial; PFAS litigation ...") was first seen there, after every model had been built, validated and
committed. Every date has its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends ($0.48-$0.51 a quarter in the
range). The 15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark
(SPY), RICH should miss the hurdle and lag it, FAIR sits between.
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | +18.1% | +3.8% to +71.9% | 13 | 49 | +8.8% | 52 |
| FY07E $5.58 (the Q3 2007 release's $5.54-5.62) (2008-01-04 to 2008-01-25) | 4 | +13.7% | +6.5% to +16.7% | 0 | 4 | -13.2% | 4 |
| FY08E $4.98 (FY07's, a bound or no range) (2008-01-30 to 2008-10-17) | 38 | +16.8% | +3.8% to +71.9% | 3 | 38 | +2.1% | 38 |
| FY08E $5.44 (the Q3 2008 release's $5.40-5.48) (2008-10-22 to 2008-12-05) | 7 | +43.3% | +32.3% to +62.5% | 7 | 4 | +31.5% | 7 |
| FY08E $5.125 (the 8-K of 2008-12-08's $5.10-5.15) (2008-12-12 to 2008-12-26) | 3 | +59.9% | +57.9% to +62.6% | 3 | 3 | +48.8% | 3 |
| latest print Q3 2007 (2008-01-04 to 2008-01-25) | 4 | +13.7% | +6.5% to +16.7% | 0 | 4 | -13.2% | 4 |
| latest print Q4 2007 (2008-01-30 to 2008-04-18) | 12 | +9.1% | +3.8% to +13.1% | 0 | 12 | -10.9% | 12 |
| latest print Q1 2008 (2008-04-25 to 2008-07-18) | 13 | +16.5% | +7.1% to +25.5% | 0 | 13 | +0.8% | 13 |
| latest print Q2 2008 (2008-07-25 to 2008-10-17) | 13 | +26.6% | +17.3% to +71.9% | 3 | 13 | +13.2% | 13 |
| latest print Q3 2008 (2008-10-22 to 2008-12-26) | 10 | +52.2% | +32.3% to +62.6% | 10 | 7 | +39.2% | 10 |
3y (52 dates with one): 3 of 52 cleared, 46 beat SPY; range +13.5% to +58.8%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 44 | +63.5% | +2.7% to +130.4% | 30 | 30 | +48.3% | 30 |
| class FAIR, legacy tier BUY (2009-08-07 to 2009-10-02) | 4 | +17.2% | +5.7% to +19.3% | 0 | 0 | +23.1% | 4 |
| class RICH, legacy tier BUY (2009-09-11 to 2009-10-16) | 5 | +9.3% | +4.5% to +13.6% | 0 | 0 | +19.3% | 5 |
| FY08E $5.125 (the 8-K of 2008-12-08's $5.10-5.15) (2009-01-02 to 2009-01-23) | 4 | +63.5% | +52.8% to +76.6% | 4 | 4 | +48.5% | 4 |
| FY09E $4.50 (the Q4 2008 release's $4.30-4.70) (2009-01-30 to 2009-04-17) | 12 | +94.1% | +70.3% to +130.4% | 12 | 12 | +70.8% | 12 |
| FY09E $4.10 (the Q1 2009 release's $3.90-4.30) (2009-04-24 to 2009-07-17) | 13 | +67.5% | +55.7% to +75.2% | 13 | 13 | +48.6% | 13 |
| FY09E $4.20 (the Q2 2009 release's $4.10-4.30) (2009-07-24 to 2009-10-16) | 13 | +13.6% | +4.5% to +43.5% | 1 | 1 | +22.8% | 10 |
| FY09E $4.525 (the Q3 2009 release's $4.50-4.55) (2009-10-23 to 2009-12-04) | 7 | +10.0% | +4.8% to +15.9% | 0 | 0 | +13.6% | 0 |
| FY09E $4.525 (the 8-K of 2009-12-08's $4.50-4.55) (2009-12-11 to 2009-12-31) | 4 | +4.8% | +2.7% to +5.8% | 0 | 0 | +6.4% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +63.5% | +52.8% to +76.6% | 4 | 4 | +48.5% | 4 |
| latest print Q4 2008 (2009-01-30 to 2009-04-17) | 12 | +94.1% | +70.3% to +130.4% | 12 | 12 | +70.8% | 12 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +67.5% | +55.7% to +75.2% | 13 | 13 | +48.6% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +13.6% | +4.5% to +43.5% | 1 | 1 | +22.8% | 10 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +7.4% | +2.7% to +15.9% | 0 | 0 | +12.8% | 0 |
3y (53 dates with one): 26 of 53 cleared, 23 beat SPY; range +19.1% to +118.4%

## What the labels suggest (hypotheses only)

- **The calls held on 91 of 105 dates:** CHEAP on all 52 of 2008 and 30 of 44 in 2009, FAIR on 4 of 4, RICH on 5 of 5. The 14 misses are
  CHEAP dates of the 2009 recovery's second half (3 of the Q2 2009 print's, all 11 of the Q3 2009 print's): +2.7% to +15.9% over two
  years, under the hurdle and behind SPY.
- **2008's CHEAP held mostly by beating a falling market, not by clearing the hurdle:** 13 of 52 cleared 15%/yr (all from the Q2 2008
  print on), 49 beat SPY; the January-July entries (13-16x on FY07's $4.98) returned +4% to +26% after drawdowns of -47% to -50%. The
  dates on the guides of late 2008 (10-11x) returned +32% to +63%. CHEAP against a 21x ten-year median was not cheap against what 2009
  printed; CHEAP did not mean safe (every 2008 entry fell 29-50% within two years).
- **The best entries were the deepest discounts:** the Q4 2008 print's dates (9-12x FY09E $4.50, under the EPP floor) returned +70% to
  +130% over two years, every one clearing the hurdle.
- **The 9 FAIR and RICH dates of August-October 2009 were right**, and the CHEAP dates that followed the Q3 2009 print (17-18x, BASE
  -1.7%/yr, the median 19x) were not: the class turned back to CHEAP on the raised guide and a smaller revenue decline while the stock had
  already priced the recovery. The five-year window (29 classes, all 2009, mostly CHEAP to RICH) and the signals at BEAR (31) are the
  sensitivities that pointed the other way; hypotheses to test elsewhere, never changes to this archive.
- **Scenario landing:** BEAR 56, BASE 40, BULL 9 of 105: the two-year price mostly landed at or under the BEAR scenario price, which
  rested on the ten-year window's 10th-percentile multiple (14-16x) that 2009's prints broke through.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile, at a higher risk (3; the later
  PFAS litigation, which no 2008-2009 filing priced). Label only.
- One stock and two years: "a ten-year own-multiple median sets the CHEAP line too high going into a recession" is a hypothesis to test on
  other industrials over the same dates, not a rule.
