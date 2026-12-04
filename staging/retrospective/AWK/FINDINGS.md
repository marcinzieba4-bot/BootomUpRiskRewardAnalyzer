# AWK 2009-02-27 to 2009-12-31: findings (HINDSIGHT)

**Hindsight.** Everything below comes from `outcome.json` (labels), computed after the build, validation, README section and firewall
were committed and pushed. These are hypotheses for the live model, never inputs: nothing here may feed `retro/facts/AWK.json`,
`retro/build_awk.py`, the engine or any rule (retro/README.md, "The one rule"). Tables: `retro/generators/awk/findings_tables.py 2009`.
Every date has a 2-year and a 3-year horizon. The 60 refused dates of 2008-01-04 to 2009-02-20 have no model and no outcome. One stock's
point returns depend on where the price happened to be; read the m12-24 average-price column first.

## What the series says

- **Every built date was a good entry.** All 45 dates cleared the 15%/yr hurdle over two years (+43.5% to +82.5% total) and over three
  (+77.2% to +115.0%), 40 beat SPY over two years, all 45 over three. The worst drawdown inside two years was only -14% to -17%. The
  scenario landing was XBULL on 43 dates and BULL on 2. So the classes sorted good entries from better ones, not good from bad.
- **CHEAP held, RICH missed.** The 28 CHEAP dates (all of February-July 2009 and five in the autumn) returned a median +65.7% (m12-24
  average +36.5%) and the call held on all 28. The 17 RICH dates returned a median of about +51% and the call held on none: RICH here
  meant a price a turn or two above the median of a window under two years long, on a regulated utility whose earnings kept growing.
- **The five early dates that trailed SPY** (2009-02-27 to 2009-03-27) are the market's March 2009 low: AWK fell less (its beta was
  0.5) and rose less than the index, though each still returned +56% to +75%.
- **Profile drift:** the live profile reads American Water as DURABLE, risk 1 ("Regulated water utility, bond proxy"); every built date
  read DURABLE, risk 2. No drift in kind.

## Hypotheses (to test on other tickers and periods, never to fold back here)

1. **A P/E window under two years cannot tell RICH from FAIR on a steady compounder.** The window's median (18x) carried the crisis
   prices of late 2008 and early 2009, so an ordinary recovery multiple read RICH. A test: on other listings inside the window (PM, V,
   AVGO, META), compare classes on dates with a window under two years against the same rule once the window passes three.
2. **The goodwill impairment reading was decisive and is now tempting to defend on outcomes.** Read as recurring, it would have built no
   date; the company's figure built 45 good entries. That comparison is hindsight and is not a reason to keep or change the reading.
3. **Rule T from four years under a private owner set tight bands** (revenue XBULL at +7%, the O&M gap's BULL at 0pp): the margins and
   gaps scored BULL or XBULL on most 2009 quarters. Whether thresholds from pre-listing years are too easy is worth a cross-ticker look.

## Tables

```

## 2009 (45 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY (2009-02-27 to 2009-11-06) | 28 | +65.7% | +50.8% to +82.5% | 28 | 23 | +36.5% | 28 |
| class RICH, legacy tier BUY (2009-08-07 to 2009-11-20) | 11 | +55.2% | +44.2% to +63.5% | 11 | 11 | +35.4% | 0 |
| class RICH, legacy tier ACCUMULATE (2009-11-27 to 2009-12-11) | 3 | +48.8% | +43.5% to +52.1% | 3 | 3 | +29.4% | 0 |
| class RICH, legacy tier WATCHLIST (2009-12-18 to 2009-12-31) | 3 | +50.0% | +47.3% to +51.1% | 3 | 3 | +28.5% | 0 |
| FY09E $1.10 (FY08's) (2009-02-27 to 2009-12-31) | 45 | +61.2% | +43.5% to +82.5% | 45 | 40 | +34.6% | 28 |
| latest print Q4 2008 (2009-02-27 to 2009-05-01) | 10 | +63.6% | +56.2% to +76.7% | 10 | 5 | +28.7% | 10 |
| latest print Q1 2009 (2009-05-07 to 2009-07-31) | 13 | +68.9% | +50.8% to +82.5% | 13 | 13 | +36.5% | 13 |
| latest print Q2 2009 (2009-08-07 to 2009-11-06) | 14 | +57.6% | +44.2% to +69.6% | 14 | 14 | +38.2% | 5 |
| latest print Q3 2009 (2009-11-10 to 2009-12-31) | 8 | +51.1% | +43.5% to +63.5% | 8 | 8 | +29.4% | 0 |
3y (45 dates with one): 45 of 45 cleared, 45 beat SPY; range +77.2% to +115.0%
1y range 11.1 32.2 excess 2y -28.3 48.5
drawdown -16.5 -14.2
landing {'BULL': 2, 'XBULL': 43}
```
