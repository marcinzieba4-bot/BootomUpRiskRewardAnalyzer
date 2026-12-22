# DHR retrospective findings (hindsight)

Patterns seen in `outcome.json` for the DHR weekly dates: 105 from 2008-01-04 to 2009-12-31, all Danaher Corporation (NYSE: DHR).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (2fd2f464d8, 17b99b58fc,
f7a1c5cedf, 8c3a195556), on 2026-12-21/22. The one-line 2026 profile that `retro_tool outcome` copies into each `outcome.json`
(`profile_drift`: today DURABLE, risk 1, "Danaher: life-science tools compounder") was first seen there, after every model had been
built, validated and committed. Every date has its 6-month, 1-, 2- and 3-year horizons. The 15%/yr hurdle is +32.2% over two years.
"Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY), RICH should miss the hurdle and lag it, FAIR
sits between. Tables: `python3 retro/generators/dhr/findings_tables.py 2008,2009`.
## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY (2008-01-04 to 2008-01-04) | 1 | -11.0% | -11.0% to -11.0% | 0 | 1 | -26.8% | 1 |
| class CHEAP, legacy tier BUY (2008-01-11 to 2008-12-26) | 51 | +2.6% | -11.4% to +81.3% | 12 | 51 | -9.1% | 51 |
| FY07E $3.44 (FY06's, GAAP; no guide) (2008-01-04 to 2008-01-18) | 3 | -2.1% | -11.0% to -0.7% | 0 | 3 | -21.7% | 3 |
| FY08E $3.83 (FY07's, adjusted; no guide) (2008-01-25 to 2008-12-26) | 49 | +3.3% | -11.4% to +81.3% | 12 | 49 | -9.1% | 49 |
| latest print Q3 2007 (2008-01-04 to 2008-01-18) | 3 | -2.1% | -11.0% to -0.7% | 0 | 3 | -21.7% | 3 |
| latest print Q4 2007 (2008-01-25 to 2008-04-11) | 12 | +1.8% | -5.0% to +8.2% | 0 | 12 | -12.8% | 12 |
| latest print Q1 2008 (2008-04-18 to 2008-07-11) | 13 | +2.1% | -4.6% to +10.5% | 0 | 13 | -9.5% | 13 |
| latest print Q2 2008 (2008-07-18 to 2008-10-10) | 13 | -4.4% | -11.4% to +48.7% | 1 | 13 | -8.2% | 13 |
| latest print Q3 2008 (2008-10-17 to 2008-12-26) | 11 | +62.1% | +46.9% to +81.3% | 11 | 11 | +44.6% | 11 |
3y (52 dates with one): 12 of 52 cleared, 52 beat SPY; range -1.0% to +90.2%

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-12-31) | 46 | +69.9% | +23.8% to +106.5% | 39 | 46 | +49.3% | 46 |
| class FAIR, legacy tier BUY (2009-09-04 to 2009-10-02) | 2 | +31.4% | +30.1% to +31.4% | 0 | 2 | +49.0% | 1 |
| class RICH, legacy tier BUY (2009-09-11 to 2009-10-16) | 5 | +29.6% | +25.1% to +35.3% | 1 | 5 | +42.2% | 0 |
| FY08E $3.83 (FY07's, adjusted; no guide) (2009-01-02 to 2009-01-23) | 4 | +75.4% | +63.7% to +80.9% | 4 | 4 | +50.1% | 4 |
| FY09E $4.23 (FY08's, adjusted; no guide) (2009-01-27 to 2009-12-31) | 49 | +63.5% | +23.8% to +106.5% | 36 | 49 | +46.7% | 43 |
| latest print Q3 2008 (2009-01-02 to 2009-01-23) | 4 | +75.4% | +63.7% to +80.9% | 4 | 4 | +50.1% | 4 |
| latest print Q4 2008 (2009-01-27 to 2009-04-17) | 12 | +90.5% | +63.4% to +106.5% | 12 | 12 | +57.7% | 12 |
| latest print Q1 2009 (2009-04-24 to 2009-07-17) | 13 | +77.2% | +63.5% to +87.3% | 13 | 13 | +49.1% | 13 |
| latest print Q2 2009 (2009-07-24 to 2009-10-16) | 13 | +32.1% | +25.1% to +65.7% | 6 | 13 | +49.0% | 7 |
| latest print Q3 2009 (2009-10-23 to 2009-12-31) | 11 | +31.6% | +23.8% to +49.6% | 5 | 11 | +35.0% | 11 |
3y (53 dates with one): 43 of 53 cleared, 53 beat SPY; range +44.3% to +112.7%

## What the labels suggest (hypotheses only)

- **The calls held on 99 of 105 dates:** CHEAP on 97 of 97, FAIR on 2 of 3, RICH on none of 5. Every date beat SPY over two years
  (+1.8 to +36.4 points in 2008, +4.4 to +34.9 in 2009) and over three, so the CHEAP calls held on the benchmark leg even where the
  return missed the hurdle (39 of 51 CHEAP dates of 2008, 2008-01-11 to 2008-10-03, returned -11% to +30% over two years).
- **The five RICH dates of September-October 2009** (BASE on Q2 2009's -15% core growth, the only forward input with no guide filed)
  returned +25% to +35% over two years and beat SPY on all five: the call failed on both legs. They rest on the fallback that reads the
  latest quarter's core growth as the next two years' revenue growth, at the trough of the cycle; the model was CHEAP again from the Q3
  2009 print. This is the one place the classes and the labels part.
- **The best entries were the Q3 2008 to Q1 2009 prints' dates** (2008-10-17 to 2009-07-17, 11.7-15.5x the last full year's adjusted EPS,
  the 0th-7th percentile of the window): +47% to +107% over two years, every one clearing the hurdle.
- **The adjusted EPS anchor did not decide much:** GAAP throughout moves 8 classes (README, "DHR"), all in July-October 2009, where the
  labels are all positive; the calls at both anchors are CHEAP or near it in 2008.
- **Scenario landing:** BASE 86, BEAR 10 (late January to March 2008, after the fall in 2008-2009), BULL 9.
- **The kind:** CYCLICAL then, on the 10-Ks' own risk factor; DURABLE at risk 1 in today's profile (a life-science tools company after the
  2016 and 2023 separations). The label never changed a class.
