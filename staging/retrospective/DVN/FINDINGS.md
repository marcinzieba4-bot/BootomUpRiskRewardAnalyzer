# DVN retrospective findings (hindsight)

Patterns seen in `outcome.json` for the DVN weekly dates: 105 from 2008-01-04 to 2009-12-31, all Devon Energy Corporation (NYSE: DVN).
They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its
point-in-time build, validation outputs, README section and firewall result were committed and pushed (`190976c4b2`), on 2026-12-23.
The tables come from `retro/generators/dvn/findings_tables.py`. Weekly dates overlap: 105 rows are about one price cycle, not 105 tests.

## Overall

- The 2-year call held on 76 of 105 dates: RICH on 61 of 77, CHEAP on 15 of 26, FAIR on neither of 2.
- Two years later the stock stood nearest the BEAR scenario on 67 dates, BULL on 30 and BASE on 8.
- No date of 2008 cleared the 15%/yr hurdle over two years; 26 of 2009's 53 did, all dated 2009-01-16 to 2009-07-31.
- Over three years none of 2008's dates and 6 of 2009's cleared it.

## 2008 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier AVOID (2008-01-04 to 2008-09-26) | 37 | -37.3% | -47.4% to -9.0% | 0 | 5 | -37.7% | 32 |
| class RICH, legacy tier WATCHLIST (2008-02-07 to 2008-10-31) | 4 | -19.4% | -26.5% to -18.0% | 0 | 0 | -19.2% | 4 |
| class CHEAP, legacy tier BUY (2008-10-10 to 2008-12-26) | 9 | +9.3% | -2.6% to +22.9% | 0 | 0 | -1.6% | 0 |
| class FAIR, legacy tier BUY (2008-10-17 to 2008-10-24) | 2 | -2.6% | -4.8% to -2.6% | 0 | 0 | -4.7% | 0 |
| FY07E $6.29 (FY06's) (2008-01-04 to 2008-02-01) | 5 | -12.2% | -17.9% to -9.0% | 0 | 5 | -29.8% | 0 |
| FY08E $6.97 (FY07's) (2008-02-07 to 2008-12-26) | 47 | -32.3% | -47.4% to +22.9% | 0 | 0 | -34.2% | 36 |
| latest print Q3 2007 (2008-01-04 to 2008-02-01) | 5 | -12.2% | -17.9% to -9.0% | 0 | 5 | -29.8% | 0 |
| latest print Q4 2007 (2008-02-07 to 2008-05-02) | 13 | -31.9% | -43.9% to -22.5% | 0 | 0 | -38.7% | 13 |
| latest print Q1 2008 (2008-05-08 to 2008-08-01) | 13 | -42.8% | -47.4% to -30.9% | 0 | 0 | -43.2% | 13 |
| latest print Q2 2008 (2008-08-07 to 2008-10-31) | 13 | -30.8% | -40.0% to +13.4% | 0 | 0 | -28.6% | 10 |
| latest print Q3 2008 (2008-11-06 to 2008-12-26) | 8 | +9.3% | -2.6% to +22.9% | 0 | 0 | -1.6% | 0 |

## 2009 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-01-02 to 2009-05-01) | 17 | +72.6% | +16.5% to +131.5% | 15 | 12 | +39.2% | 15 |
| class RICH, legacy tier BUY (2009-02-05 to 2009-09-04) | 15 | +40.7% | +5.0% to +61.4% | 11 | 4 | +26.5% | 4 |
| class RICH, legacy tier ACCUMULATE (2009-06-05 to 2009-12-11) | 15 | +0.8% | -15.6% to +29.1% | 0 | 0 | +16.0% | 15 |
| class RICH, legacy tier WATCHLIST (2009-09-18 to 2009-12-31) | 6 | -11.2% | -13.9% to -3.3% | 0 | 0 | +9.8% | 6 |
| FY08E $6.97 (FY07's) (2009-01-02 to 2009-01-30) | 5 | +37.1% | +16.5% to +43.3% | 3 | 0 | +9.3% | 3 |
| FY09E $6.97 (FY07's) (2009-02-05 to 2009-12-31) | 48 | +31.2% | -15.6% to +131.5% | 23 | 16 | +23.8% | 37 |
| latest print Q3 2008 (2009-01-02 to 2009-01-30) | 5 | +37.1% | +16.5% to +43.3% | 3 | 0 | +9.3% | 3 |
| latest print Q4 2008 (2009-02-05 to 2009-05-01) | 13 | +86.8% | +51.3% to +131.5% | 13 | 12 | +44.2% | 12 |
| latest print Q1 2009 (2009-05-07 to 2009-07-31) | 13 | +40.7% | +23.1% to +61.4% | 10 | 4 | +26.6% | 3 |
| latest print Q2 2009 (2009-08-06 to 2009-10-30) | 13 | -2.0% | -15.6% to +12.3% | 0 | 0 | +19.5% | 13 |
| latest print Q3 2009 (2009-11-05 to 2009-12-31) | 9 | -3.7% | -13.9% to +6.0% | 0 | 0 | +13.9% | 9 |

## Reading it (hypotheses)

- **RICH through mid-2008 was the useful call.** At 13-17x the last full year's earnings, against a 9x median, the 37 RICH/AVOID dates lost
  9% to 47% over two years. The class rests on the FY2003 start of the window.
- **The first CHEAP dates came too early.** The nine CHEAP dates of October to December 2008 returned -2.6% to +22.9%, never beating SPY.
  Their BASE growth of +115%/yr came from derivative gains inside Q3 2008 revenue.
- **CHEAP worked at the 2009 low.** The 12 CHEAP dates on the Q4 2008 print, at 6-8x FY07 earnings, returned +67% to +132% over two years.
- **RICH in May to July 2009 was mostly wrong** (3 of 13 held), because falling revenue set BASE growth at -32%/yr while the multiple was
  near its median. RICH held on all 22 dates from August 2009.
- **The FY2008 exclusion.** With the company's $9.91, 36 of the 2009 RICH dates would have read CHEAP. That would have been right for much of
  the first half and wrong from August. This is not evidence for changing the rule.
