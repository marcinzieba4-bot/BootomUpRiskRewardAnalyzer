# SYK retrospective findings (hindsight)

Patterns seen in `outcome.json` for the SYK weekly dates: 105 from 2008-01-04 to 2009-12-31, all Stryker Corporation (NYSE: SYK). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its point-in-time build,
validation outputs, README section and firewall result were committed and pushed (a140ffc37, 07450be30, ef2e85fb1, 80772c70d), on
2026-12-01. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json` (`profile_drift`: today DURABLE, risk 1,
"Stryker: orthopaedics/medtech compounder") was first seen there, after every model had been built, validated and committed. Every date has
its 6-month, 1-, 2- and 3-year horizons. Total returns include the dividends (the annual $0.33 and $0.40, then $0.15 a quarter). The
15%/yr hurdle is +32.2% over two years. "Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY).

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2008-01-04 to 2008-12-26) | 52 | -15.9% | -33.1% to +42.6% | 6 | 7 | -23.6% | 13 |
| FY07E $2.4 (2008-01-04 to 2008-01-18) | 3 | -22.5% | -26.9% to -13.9% | 0 | 0 | -41.6% | 0 |
| FY08E $2.88 (2008-01-25 to 2008-12-19) | 48 | -15.9% | -33.1% to +42.6% | 5 | 7 | -23.3% | 12 |
| FY08E $2.83 (2008-12-26 to 2008-12-26) | 1 | +37.6% | +37.6% to +37.6% | 1 | 0 | +30.7% | 1 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -22.5% | -26.9% to -13.9% | 0 | 0 | -41.6% | 0 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | -11.3% | -23.4% to -8.1% | 0 | 0 | -30.3% | 0 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | -15.9% | -20.3% to -7.3% | 0 | 7 | -23.7% | 7 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -24.8% | -33.1% to -0.7% | 0 | 0 | -21.3% | 0 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +35.0% | -5.4% to +42.6% | 6 | 0 | +29.9% | 6 |
3y (52 dates with one): 0 of 52 cleared, 2 beat SPY; range -33.3% to +30.9%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 53 | +41.5% | -5.9% to +101.7% | 30 | 21 | +32.3% | 32 |
| FY08E $2.83 (2009-01-02 to 2009-01-23) | 4 | +43.1% | +32.1% to +48.4% | 3 | 0 | +27.2% | 3 |
| FY09E $3.17 (2009-01-29 to 2009-04-17) | 12 | +80.5% | +38.2% to +101.7% | 12 | 8 | +55.5% | 12 |
| FY09E $3 (2009-04-22 to 2009-10-16) | 26 | +45.2% | +4.6% to +68.6% | 15 | 13 | +35.3% | 17 |
| FY09E $2.95 (2009-10-22 to 2009-12-31) | 11 | +0.8% | -5.9% to +11.6% | 0 | 0 | +11.2% | 0 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +43.1% | +32.1% to +48.4% | 3 | 0 | +27.2% | 3 |
| latest print Q4 2008 (2009-01-29 to 2009-04-17) | 12 | +80.5% | +38.2% to +101.7% | 12 | 8 | +55.5% | 12 |
| latest print Q1 2009 (2009-04-22 to 2009-07-17) | 13 | +57.0% | +43.1% to +68.6% | 13 | 9 | +40.0% | 13 |
| latest print Q2 2009 (2009-07-23 to 2009-10-16) | 13 | +11.6% | +4.6% to +47.6% | 2 | 4 | +28.0% | 4 |
| latest print Q3 2009 (2009-10-22 to 2009-12-31) | 11 | +0.8% | -5.9% to +11.6% | 0 | 0 | +11.2% | 0 |
3y (53 dates with one): 7 of 53 cleared, 0 beat SPY; range +9.1% to +79.0%

## What the labels suggest (hypotheses only)

- **The calls held on 45 of 105 dates,** every one CHEAP: 13 of 52 in 2008 and 32 of 53 in 2009; 36 cleared the hurdle and 28 beat SPY
  over two years. CHEAP did not mean safe: every entry fell 27-57% at some point within two years.
- **2008's CHEAP was early:** the 41 dates from January to 2008-10-10 (17.8-30.1x, on FY07E $2.40 and the FY2008 point guide of $2.88;
  under the 27x EPP floor from late February, 26% under it at most) returned -33% to -1% over two years, and 34 of them lagged SPY. The
  guide held almost to the year's end (FY2008 came in at the adjusted $2.83), but the multiple kept falling into 2009 (10x at the March
  low). The Q3 2008 print's 11 dates of October-December 2008 (13-19x, 30-52% under the floor) returned +35% at the median, 6 clearing
  the hurdle.
- **The deepest discounts were the best entries:** the Q4 2008 and Q1 2009 prints' 25 dates (9.9-13.8x FY09E, 42-59% under the floor)
  returned +38% to +102% over two years, every one clearing the hurdle. Across the series, the 58 dates 30% or more under the EPP floor
  held 38 times (median +40%); the 47 others held 7 times (median -17%).
- **The CHEAP dates after the Q3 2009 print missed** (+0.8% median, -5.9% to +11.6%; 15.6-17.6x on FY09E $2.95, 26-35% under the floor,
  BASE +1.1%/yr, three signals at BEAR): the class stayed CHEAP on the window's 30-31x median while the price ($46-52) had recovered 48-66%
  from its 2009-03-09 low of $31.19. No tested encoding, a five-year window included, moved any of them; only the signals at BEAR moved a
  class (the first two 2008 dates).
- **Scenario landing:** BEAR on all 105: the two-year price landed nearest the BEAR scenario price (the window's 10th-percentile multiple,
  17-25x, on flat EPS) on every date, so the scenarios, not only the class, rested on the 1998-2007 multiples that the recession ended.
- **The kind held:** DURABLE then (no 10-K called the business cyclical), DURABLE in today's profile, at a lower risk (1). Label only.
- One stock and two years: "a growth company's own ten-year multiple sets the CHEAP line too high when its growth halves" is a hypothesis
  to test on other medical technology companies over the same dates, not a rule.
