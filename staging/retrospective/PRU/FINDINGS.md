# PRU 2008-2009: findings (HINDSIGHT)

**Everything below is hindsight.** It was written after the 105 models were built, validated, firewalled, committed and pushed (retro/README.md, "PRU").
These are hypotheses for the live model, to be tested on other tickers and periods. None may feed `retro/facts/PRU.json`, `retro/build_pru.py`, the
engine or any rule of any ticker. Tables: `python3 retro/generators/pru/findings_tables.py 2008,2009` (2-year total returns from `outcome.json`;
"call held" is `call_check_2y`: CHEAP should clear the 15%/yr hurdle or beat SPY).

## What happened

- **The class did not discriminate at all.** All 105 dates are CHEAP and BUY. The call held on 50 of them.
- **Buying before October 2008 lost money on almost every date.** The 39 dates to 2008-09-26 returned -41% to +0.2% over two years, median -21%. Six of them held,
  each because SPY fell a little more.
- **CHEAP paid from the crash to July 2009.** The call held on all 43 dates from 2008-10-10 to 2009-07-31, median +105%, up to +478% from $11.38 on 2009-03-06.
- **From August 2009 it stopped paying.** The 22 dates from 2009-08-07 returned -6% to +31%, and 1 held.
- The price landed in the BEAR case on 94 dates and in BASE on 11. It never reached BULL.

## Observations (hypotheses)

1. **The distance below the floor separated good from bad dates; the class did not.** At more than 60% below the EPP floor the call held on 26 of 26 dates (median +138%), at 40-60%
   below on 18 of 30, at 20-40% below on 4 of 15, and nearer the floor or above it on 2 of 34.
2. **The multiple says the same.** Below 5x the call held on 33 of 33 dates, at 5-8x on 12 of 34, at 8x and more on 5 of 38. The first line is one crash and one rebound.
3. **The signals pointed the wrong way.** The proxy composite was highest where the calls failed (2.40-2.45 to April 2008 and 3.20 from November 2009: 0 of 25 held) and lowest where they
   paid (1.50 from October 2008 to February 2009 and from May to August 2009: 29 of 30). Quarterly figures lag the price in a crash and a rebound.
4. **The peak-year anchor hid the change.** FY07's $7.58 stood for 97 dates. The scenario prices built on it were too high throughout: 94 landings in BEAR.
5. **The adjusted operating basis would not have helped.** It moves no class, only 14 tiers.
6. **Few independent observations.** The 105 weeks hold about four episodes: the slide to September 2008, the crash, the rebound and the plateau. Overlapping two-year windows
   make the counts look firmer than they are.

## 2008 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-31) | 53 | -17.9% | -41.3% to +241.3% | 12 | 19 | -28.9% | 19 |
| FY07E $6.36 (last full year, FY06) (2008-01-04 to 2008-02-22) | 8 | -32.8% | -41.3% to -27.9% | 0 | 0 | -50.2% | 0 |
| FY08E $7.58 (last full year, FY07) (2008-02-29 to 2008-12-31) | 45 | -15.5% | -34.5% to +241.3% | 12 | 19 | -26.1% | 19 |
| latest print Q3 2007 (2008-01-04 to 2008-02-22) | 8 | -32.8% | -41.3% to -27.9% | 0 | 0 | -50.2% | 0 |
| latest print Q4 2007 (2008-02-29 to 2008-04-25) | 9 | -19.3% | -26.4% to -11.9% | 0 | 0 | -40.3% | 0 |
| latest print Q1 2008 (2008-05-02 to 2008-07-25) | 13 | -15.4% | -22.3% to +0.2% | 0 | 6 | -28.3% | 6 |
| latest print Q2 2008 (2008-08-01 to 2008-10-24) | 13 | -22.1% | -34.5% to +56.7% | 2 | 3 | -26.1% | 3 |
| latest print Q3 2008 (2008-10-31 to 2008-12-31) | 10 | +119.0% | +63.5% to +241.3% | 10 | 10 | +106.7% | 10 |

## 2009 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-09 to 2009-12-31) | 52 | +59.7% | -6.2% to +477.5% | 30 | 30 | +45.8% | 31 |
| FY08E $7.58 (last full year, FY07) (2009-01-09 to 2009-02-20) | 7 | +144.5% | +94.6% to +272.1% | 7 | 7 | +114.0% | 7 |
| FY09E $7.58 (last full year, FY07) (2009-02-27 to 2009-12-31) | 45 | +36.7% | -6.2% to +477.5% | 23 | 23 | +29.9% | 24 |
| latest print Q3 2008 (2009-01-09 to 2009-02-20) | 7 | +144.5% | +94.6% to +272.1% | 7 | 7 | +114.0% | 7 |
| latest print Q4 2008 (2009-02-27 to 2009-05-08) | 11 | +170.0% | +42.5% to +477.5% | 11 | 10 | +143.5% | 11 |
| latest print Q1 2009 (2009-05-12 to 2009-08-07) | 13 | +62.9% | +16.7% to +95.8% | 12 | 12 | +47.4% | 12 |
| latest print Q2 2009 (2009-08-11 to 2009-11-06) | 13 | +1.2% | -6.2% to +30.8% | 0 | 1 | +20.0% | 1 |
| latest print Q3 2009 (2009-11-10 to 2009-12-31) | 8 | +7.3% | -1.4% to +15.3% | 0 | 0 | +18.2% | 0 |

Three years on, 11 of the 53 dates of 2008 and 17 of the 52 dates of 2009 cleared the hurdle.
