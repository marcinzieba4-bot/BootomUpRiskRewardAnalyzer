# META retrospective findings (hindsight)

Patterns seen in `outcome.json` for the 86 META weekly dates, 2012-05-18 (the listing day) to 2013-12-31: Facebook, Inc., NASDAQ: FB
(META is the series key). They are **labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was
scored only after its point-in-time build, validation outputs, README section and firewall result were committed and pushed
(bf66231ca); the outcomes were computed on 2026-11-30. Every date has its 6-month, 1-, 2- and 3-year horizons. No dividend was paid in
the horizons. Medians of an even count take the upper middle value. The 15%/yr hurdle is +32.2% over two years and +52.1% over three.
"Call held" is `call_check_2y`: CHEAP should clear the hurdle or beat the benchmark (SPY); FAIR should land within 15 points of the
benchmark; RICH should miss the hurdle and lag it. One stock over 19 months mostly tests "buy lower" (retro/README.md, "Scoring a
single stock").

## 2012 (33 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 30 | +235.0% | +51.8% to +314.3% | 30 | 30 | +169.0% | 30 |
| class FAIR, legacy tier BUY | 3 | +177.8% | +177.5% to +190.3% | 3 | 3 | +144.4% | 0 |
| latest print Q1 2012 (2012-05-18 to 2012-07-20) | 10 | +116.0% | +51.8% to +137.9% | 10 | 10 | +70.7% | 10 |
| latest print Q2 2012 (2012-07-27 to 2012-10-19) | 13 | +270.3% | +217.1% to +314.3% | 13 | 13 | +198.7% | 13 |
| latest print Q3 2012 (2012-10-25 to 2012-12-28) | 10 | +211.8% | +177.5% to +293.5% | 10 | 10 | +175.6% | 7 |

3-year: +111.6% to +454.3% (median +311.9%), cleared the 3-yr hurdle 33, beat SPY 33
max drawdown within 2y: -53.6% to -29.5%; 2-yr landing: {'BASE': 33}

## 2013 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 36 | +194.3% | +100.8% to +267.0% | 36 | 36 | +165.3% | 36 |
| class FAIR, legacy tier BUY | 17 | +96.7% | +79.9% to +145.1% | 17 | 17 | +68.1% | 0 |
| latest print Q3 2012 (2013-01-04 to 2013-01-25) | 4 | +153.5% | +145.1% to +172.8% | 4 | 4 | +134.9% | 3 |
| latest print Q4 2012 (2013-02-01 to 2013-04-26) | 13 | +194.5% | +155.3% to +225.7% | 13 | 13 | +165.3% | 13 |
| latest print Q1 2013 (2013-05-03 to 2013-07-19) | 12 | +239.4% | +179.0% to +267.0% | 12 | 12 | +211.0% | 12 |
| latest print Q2 2013 (2013-07-26 to 2013-10-25) | 14 | +107.7% | +79.9% to +185.1% | 14 | 14 | +84.5% | 8 |
| latest print Q3 2013 (2013-11-01 to 2013-12-31) | 10 | +112.1% | +88.8% to +132.1% | 10 | 10 | +73.8% | 0 |

3-year: +110.5% to +405.6% (median +249.4%), cleared the 3-yr hurdle 53, beat SPY 53
max drawdown within 2y: -29.5% to -22.1%; 2-yr landing: {'BASE': 45, 'BULL': 8}

Ranks across all 86 dates: Spearman price: 2y -0.95, m12-24 -0.90; Spearman epp_gap: 2y -0.57, m12-24 -0.58; Spearman ratio_b: 2y -0.70, m12-24 -0.71; Spearman adj_gap: 2y +0.52, m12-24 +0.57; Spearman proxy: 2y -0.46, m12-24 -0.37; ; [exited with code 0].

## What the outcomes say (hypotheses)

- **Every one of the 86 dates cleared the 15%/yr hurdle over two and three years and beat SPY.** Two-year total returns ran from +51.8%
  (the listing day, $38.23) to +314.3% (late August 2012, about $18); three-year returns from +110.5% to +454.3%.
- **CHEAP held on all 66 dates; FAIR "missed" on all 20 by doing far better than the market,** +79.9% to +190.3% over two years, well
  outside the 15-point band around SPY. The FAIR dates (late 2012 and September-December 2013) were the highest prices relative to the
  stock's own short window and the floor; they returned less than the CHEAP dates (median +96.7% in 2013 against +194.3%), so the ranking
  inside the series pointed the right way even where the label did not.
- **The ranks ran through the price.** Across the 86 dates the entry price ranks the two-year return at Spearman -0.95 (-0.90 for the
  m12-24 average price); Ratio B at -0.70, the EPP gap at -0.57, the adjusted gap at +0.52. The proxy composite ranks them the wrong way
  (-0.46): its best readings came with Q2 2013's margin rebound against the IPO-charge quarter, after which the price had already moved.
- **The two-year price landed nearest BASE on 78 dates and BULL on 8 (2013).** BASE was +24% to +46%/yr; BULL the pre-IPO +114.5%/yr
  CAGR. The BEAR price (flat EPS at the window's 10th percentile) was never approached at two years, though the 2012 entries sat through
  drawdowns of 30-54% within their first two years.
- **The anchor was low.** Every date priced FY11's $0.46 (FY2012 excluded); the multiples of 39-120x on it are what made the short
  window's ranks, not the level, carry the class. Whether excluding FY2012 or anchoring on the pre-IPO year helped cannot be told from
  one stock: the sensitivity runs (README, "META") show FY2012 at GAAP would have moved 39 classes, mostly toward RICH, on dates that
  went on to return +80% to +267%.

Hypotheses for the live model, to test on other tickers and periods, never to fold back into this archive: a newly listed company's
short own-history window may understate the multiple a hypergrowth business can hold; and the FAIR band around the benchmark is
narrow for a stock whose growth inputs (BASE +24% to +46%) sit far above the market's.
