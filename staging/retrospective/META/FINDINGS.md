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

---

# 2014-2017 (hindsight)

Patterns seen in `outcome.json` for the 209 META weekly dates of 2014-01-03 to 2017-12-29 (retro/README.md, "META 2014-2017"). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its build, validation
outputs, README section and firewall result were committed and pushed (e015e0dba); the outcomes were computed on 2026-11-30 by the session
that built it. Every date has its 2-year horizon; the 3-year line covers the dates whose third year is complete. No dividend was paid in
the horizons. The same conventions as above (hurdle +32.2% over two years; "Call held" is `call_check_2y`).
## 2014 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY | 37 | +67.9% | +45.2% to +98.3% | 37 | 37 | +49.5% | 0 |
| class RICH, legacy tier BUY | 1 | +61.8% | +61.8% to +61.8% | 1 | 1 | +41.8% | 0 |
| class RICH, legacy tier ACCUMULATE | 2 | +52.5% | +52.0% to +52.5% | 2 | 2 | +36.7% | 0 |
| class FAIR, legacy tier ACCUMULATE | 3 | +57.6% | +51.5% to +62.3% | 3 | 3 | +35.4% | 0 |
| class CHEAP, legacy tier BUY | 9 | +90.1% | +75.8% to +108.3% | 9 | 9 | +62.7% | 9 |
| latest print Q3 2013 (2014-01-03 to 2014-01-24) | 4 | +79.9% | +68.0% to +91.8% | 4 | 4 | +62.8% | 0 |
| latest print Q4 2013 (2014-01-31 to 2014-04-17) | 12 | +66.3% | +51.5% to +98.3% | 12 | 12 | +41.8% | 0 |
| latest print Q1 2014 (2014-04-25 to 2014-07-18) | 13 | +88.6% | +61.2% to +108.3% | 13 | 13 | +59.7% | 9 |
| latest print Q2 2014 (2014-07-25 to 2014-10-24) | 14 | +66.5% | +61.6% to +78.6% | 14 | 14 | +44.9% | 0 |
| latest print Q3 2014 (2014-10-30 to 2014-12-26) | 9 | +53.8% | +45.2% to +77.2% | 9 | 9 | +52.0% | 0 |

3-year: +95.0% to +162.9% (median +131.9%), cleared the 3-yr hurdle 52, beat SPY 52
max drawdown within 2y: -22.1% to -16.6%; 2-yr landing: {'BASE': 41, 'BULL': 11}

## 2015 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY | 22 | +74.2% | +46.7% to +93.0% | 22 | 22 | +56.8% | 0 |
| class RICH, legacy tier BUY | 31 | +75.6% | +61.5% to +95.0% | 31 | 31 | +49.6% | 0 |
| latest print Q3 2014 (2015-01-02 to 2015-01-23) | 4 | +65.7% | +46.7% to +70.7% | 4 | 4 | +52.3% | 0 |
| latest print Q4 2014 (2015-01-30 to 2015-04-17) | 12 | +72.7% | +67.0% to +78.9% | 12 | 12 | +53.5% | 0 |
| latest print Q1 2015 (2015-04-24 to 2015-07-24) | 14 | +84.1% | +68.2% to +93.0% | 14 | 14 | +58.6% | 0 |
| latest print Q2 2015 (2015-07-31 to 2015-10-30) | 14 | +83.4% | +67.6% to +95.0% | 14 | 14 | +52.8% | 0 |
| latest print Q3 2015 (2015-11-06 to 2015-12-31) | 9 | +68.7% | +61.5% to +75.3% | 9 | 9 | +43.3% | 0 |

3-year: +18.1% to +148.8% (median +100.7%), cleared the 3-yr hurdle 42, beat SPY 47
max drawdown within 2y: -16.6% to -13.7%; 2-yr landing: {'BASE': 32, 'BULL': 21}

## 2016 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier BUY | 2 | +93.4% | +89.3% to +93.4% | 2 | 2 | +63.1% | 0 |
| class FAIR, legacy tier BUY | 49 | +42.1% | +6.5% to +88.9% | 32 | 34 | +45.9% | 26 |
| class CHEAP, legacy tier BUY | 1 | +72.9% | +72.9% to +72.9% | 1 | 1 | +59.7% | 1 |
| latest print Q3 2015 (2016-01-08 to 2016-01-22) | 3 | +89.3% | +88.9% to +93.4% | 3 | 3 | +63.1% | 0 |
| latest print Q4 2015 (2016-01-29 to 2016-04-22) | 13 | +65.7% | +37.7% to +74.2% | 13 | 13 | +52.4% | 5 |
| latest print Q1 2016 (2016-04-29 to 2016-07-22) | 13 | +63.7% | +47.6% to +80.0% | 13 | 13 | +47.6% | 2 |
| latest print Q2 2016 (2016-07-29 to 2016-10-28) | 14 | +28.3% | +10.7% to +44.3% | 6 | 6 | +41.5% | 11 |
| latest print Q3 2016 (2016-11-04 to 2016-12-30) | 9 | +19.2% | +6.5% to +24.5% | 0 | 2 | +47.0% | 9 |

3-year: +28.5% to +77.7% (median +55.7%), cleared the 3-yr hurdle 29, beat SPY 44
max drawdown within 2y: -43.0% to -13.7%; 2-yr landing: {'BULL': 6, 'BASE': 46}

## 2017 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY | 4 | +12.7% | +11.8% to +18.1% | 0 | 0 | +33.4% | 4 |
| class CHEAP, legacy tier BUY | 48 | +17.1% | +3.6% to +30.1% | 0 | 9 | +4.3% | 9 |
| latest print Q3 2016 (2017-01-06 to 2017-01-27) | 4 | +12.7% | +11.8% to +18.1% | 0 | 0 | +33.4% | 4 |
| latest print Q4 2016 (2017-02-03 to 2017-04-28) | 13 | +22.2% | +17.1% to +28.5% | 0 | 3 | +19.9% | 3 |
| latest print Q1 2017 (2017-05-05 to 2017-07-21) | 12 | +25.2% | +15.5% to +30.1% | 0 | 6 | +10.6% | 6 |
| latest print Q2 2017 (2017-07-28 to 2017-10-27) | 14 | +9.1% | +3.6% to +15.8% | 0 | 0 | -1.5% | 0 |
| latest print Q3 2017 (2017-11-03 to 2017-12-29) | 9 | +9.0% | +6.9% to +17.9% | 0 | 0 | -0.8% | 0 |

3-year: +6.9% to +74.9% (median +52.7%), cleared the 3-yr hurdle 28, beat SPY 46
max drawdown within 2y: -43.0% to -43.0%; 2-yr landing: {'BASE': 4, 'BEAR': 48}

Ranks across all 209 dates:
- Spearman price: 2y -0.77, m12-24 -0.76
- Spearman epp_gap: 2y +0.25, m12-24 +0.21
- Spearman ratio_b: 2y +0.19, m12-24 +0.21
- Spearman adj_gap: 2y -0.54, m12-24 -0.38
- Spearman proxy: 2y -0.08, m12-24 +0.05

## What the outcomes say (hypotheses)

- **2014-2015: every one of the 105 dates cleared the hurdle and beat SPY over two years (+45.2% to +108.3%), whatever the class.**
  The 9 CHEAP dates of 2014 held; FAIR and RICH "missed" on all 96 others by doing far better than the call. RICH in 2015 (31 dates,
  median +75.6%) returned the same as FAIR (22, +74.2%): the class did not rank the dates.
- **2016 split by entry date.** The dates to mid-2016 cleared the hurdle; those after the Q2 and Q3 2016 prints (from 2016-07-29)
  returned +6.5% to +44.3%, and 26 FAIR calls held as the stock tracked the market.
- **2017: the CHEAP calls failed.** 48 of 52 dates were CHEAP, on FY16's $3.49 (the year that nearly tripled EPS, its multiple falling
  from ~100x to 38-50x against a window whose median still carried 2013-2016's lower EPS). None cleared the hurdle (+3.6% to +30.1% over
  two years, median +17.1%), 9 beat SPY, and every 2017 date sat through a 43% drawdown within two years; the two-year price landed
  nearest BEAR on 48 dates.
- **The ranks ran through the price; the valuation measures turned.** Across the 209 dates the entry price ranks the two-year return
  at -0.77 (a lower price, a higher return). Ratio B (+0.19) and the EPP gap (+0.25) now carry the opposite sign to 2012-2013's (-0.70,
  -0.57), and the adjusted gap -0.54 against +0.52: Ratio B and the floor looked most favourable in 2017, after the EPS jump, when the
  returns were lowest. The proxy composite ranks nothing (-0.08).
- **The frozen signals told little.** Revenue and MAU growth sat at BEAR on every date against the start-up's rule-T bands, so the
  composite moved on the margins, the opex gap and the multiple; the sensitivity runs (README) show the signals alone at BEAR or XBULL
  would have moved 124 to 139 classes.

Hypotheses for the live model, to test on other tickers and periods, never to fold back into this archive: a single-year EPS step-up
priced against a window built on the lower years reads as CHEAP before the market has had a year to re-rate (here it preceded the weakest
returns of the series); and rule-T bands fixed on a start-up's years cannot separate a 50% grower from a 20% one once the business
matures.

# 2018-2021 (hindsight)

Patterns seen in `outcome.json` for the 209 META weekly dates of 2018-01-05 to 2021-12-31 (retro/README.md, "META 2018-2021"). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its build, validation
outputs, README section and firewall result were committed and pushed (466dff94c); the outcomes were computed on 2026-11-30 by the session
that built it. Every date has its 2-year horizon; the 3-year line covers the dates whose third year is complete. No dividend was paid in
the horizons. The same conventions as above (hurdle +32.2% over two years; "Call held" is `call_check_2y`).
## 2018 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 52 | +22.4% | -21.1% to +118.3% | 23 | 34 | +14.3% | 34 |
| latest print Q3 2017 (2018-01-05 to 2018-01-26) | 4 | +21.6% | +11.7% to +22.5% | 0 | 2 | +2.2% | 2 |
| latest print Q4 2017 (2018-02-02 to 2018-04-20) | 12 | +6.2% | -21.1% to +20.8% | 0 | 1 | +8.1% | 1 |
| latest print Q1 2018 (2018-04-27 to 2018-07-20) | 13 | +16.9% | +8.0% to +27.0% | 0 | 8 | +1.3% | 8 |
| latest print Q2 2018 (2018-07-27 to 2018-10-26) | 14 | +64.0% | +33.5% to +90.6% | 14 | 14 | +29.9% | 14 |
| latest print Q3 2018 (2018-11-01 to 2018-12-28) | 9 | +99.9% | +73.4% to +118.3% | 9 | 9 | +62.3% | 9 |

3-year: +40.0% to +167.5% (median +82.3%), cleared the 3-yr hurdle 43, beat SPY 46
max drawdown within 2y: -43.0% to -34.6%; 2-yr landing: {'BEAR': 39, 'BASE': 13}

## 2019 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 52 | +75.8% | +50.5% to +105.0% | 52 | 52 | +53.8% | 52 |
| latest print Q3 2018 (2019-01-04 to 2019-01-25) | 4 | +86.6% | +67.5% to +95.0% | 4 | 4 | +64.0% | 4 |
| latest print Q4 2018 (2019-02-01 to 2019-04-18) | 12 | +66.5% | +50.5% to +78.6% | 12 | 12 | +48.1% | 12 |
| latest print Q1 2019 (2019-04-26 to 2019-07-19) | 13 | +73.8% | +58.3% to +94.2% | 13 | 13 | +44.6% | 13 |
| latest print Q2 2019 (2019-07-26 to 2019-10-25) | 14 | +92.5% | +74.9% to +105.0% | 14 | 14 | +61.0% | 14 |
| latest print Q3 2019 (2019-11-01 to 2019-12-27) | 9 | +70.4% | +57.8% to +78.1% | 9 | 9 | +58.6% | 9 |

3-year: -50.8% to +144.0% (median -9.7%), cleared the 3-yr hurdle 5, beat SPY 5
max drawdown within 2y: -34.6% to -34.6%; 2-yr landing: {'BASE': 44, 'BEAR': 8}

## 2020 (53 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 21 | +10.5% | -21.3% to +62.2% | 8 | 5 | +53.9% | 8 |
| class FAIR, legacy tier BUY | 22 | -42.1% | -69.1% to -13.3% | 0 | 0 | -4.1% | 0 |
| class RICH, legacy tier BUY | 10 | -43.3% | -54.3% to -30.9% | 0 | 0 | -10.0% | 10 |
| latest print Q3 2019 (2020-01-03 to 2020-01-24) | 4 | +50.4% | +41.6% to +62.2% | 4 | 4 | +49.0% | 4 |
| latest print Q4 2019 (2020-01-31 to 2020-04-24) | 13 | +10.5% | -3.1% to +49.4% | 4 | 1 | +74.5% | 4 |
| latest print Q1 2020 (2020-05-01 to 2020-07-24) | 13 | -21.3% | -32.0% to -0.9% | 0 | 0 | +28.6% | 0 |
| latest print Q2 2020 (2020-07-31 to 2020-10-23) | 13 | -43.3% | -54.3% to -30.9% | 0 | 0 | -7.5% | 10 |
| latest print Q3 2020 (2020-10-30 to 2020-12-31) | 10 | -57.6% | -69.1% to -55.8% | 0 | 0 | -27.8% | 0 |

3-year: -40.2% to +38.2% (median +17.7%), cleared the 3-yr hurdle 0, beat SPY 0
max drawdown within 2y: -76.7% to -33.0%; 2-yr landing: {'BASE': 21, 'BEAR': 32}

## 2021 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class FAIR, legacy tier BUY | 6 | -7.8% | -51.4% to -3.0% | 0 | 0 | -31.9% | 3 |
| class CHEAP, legacy tier BUY | 46 | -20.0% | -41.3% to +5.9% | 0 | 5 | -46.3% | 5 |
| latest print Q3 2020 (2021-01-08 to 2021-01-22) | 3 | -49.2% | -51.4% to -45.5% | 0 | 0 | -34.1% | 0 |
| latest print Q4 2020 (2021-01-29 to 2021-04-23) | 13 | -30.8% | -41.3% to -27.2% | 0 | 0 | -40.0% | 0 |
| latest print Q1 2021 (2021-04-30 to 2021-07-23) | 13 | -20.0% | -27.0% to -9.5% | 0 | 0 | -49.8% | 0 |
| latest print Q2 2021 (2021-07-30 to 2021-10-22) | 13 | -15.3% | -23.4% to -3.1% | 0 | 0 | -46.5% | 0 |
| latest print Q3 2021 (2021-10-27 to 2021-12-31) | 10 | +0.9% | -7.8% to +5.9% | 0 | 5 | -24.6% | 8 |

3-year: +30.3% to +100.5% (median +62.9%), cleared the 3-yr hurdle 29, beat SPY 52
max drawdown within 2y: -76.7% to -73.7%; 2-yr landing: {'BEAR': 42, 'BASE': 10}
Ranks across all 209 dates:
- Spearman price: 2y -0.73, m12-24 -0.78
- Spearman epp_gap: 2y -0.87, m12-24 -0.68
- Spearman ratio_b: 2y -0.88, m12-24 -0.69
- Spearman adj_gap: 2y +0.73, m12-24 +0.52
- Spearman proxy: 2y -0.70, m12-24 -0.55

## What the outcomes say (hypotheses)

- **CHEAP held through 2019, then failed with the 2022 drawdown.** 2018's 52 CHEAP dates split by entry: those after the Q2 2018 print
  (the July 2018 fall, from 2018-07-27) returned +33.5% to +118.3% and cleared the hurdle on all 23, those before it had medians of +6.2% to
  +21.6%, none clearing it. All 52 of 2019 (CHEAP, 21-28x the last full year) cleared the hurdle and beat SPY (+50.5% to +105.0%). From mid-2020 the
  two-year windows end in 2022's fall (a 74-77% drawdown within two years for the 2021 dates): no 2021 date cleared the hurdle, and the
  46 CHEAP calls of 2021 (on FY20's $10.09, 26-43x) returned -41.3% to +5.9%.
- **2020's FAIR and RICH dates were the worst entries and the class said so, weakly.** The 22 FAIR (median -42.1%) and 10 RICH (-43.3%)
  dates of mid-to-late 2020, when the price stood at the 56th-66th percentile of its window on FY19's FTC-depressed $6.43, did worse than
  2020's 21 CHEAP dates (+10.5%); the RICH calls "held" (10 of 10) only because the price fell. The class ranked the 2020 dates, not the
  2021 ones, which were CHEAP at the 23rd-65th percentile and lost money.
- **The valuation measures ranked the returns this time.** Across the 209 dates the entry price ranks the two-year return at -0.73,
  Ratio B at -0.88, the EPP gap at -0.87 and the adjusted gap at +0.73, roughly the reverse of 2014-2017's signs (+0.19, +0.25, -0.54)
  and close to 2012-2013's. The proxy composite ranks it too, inversely (-0.70).
- **The one-off call mattered where the returns turned.** FY2019 at a derived $8.55 (instead of GAAP $6.43) would have moved 35 classes,
  25 FAIR and 9 RICH to CHEAP, all on 2020-05-22 to 2021-01-22, dates whose two-year returns ran from -1% to -69%: the GAAP reading (the method's) was the
  more cautious here; it is a hindsight observation, not a reason to change the rule.

Hypotheses for the live model, to test on other tickers and periods, never to fold back into this archive: a multiple measured against
a window anchored on a year depressed by a non-recurring charge reads richer than the business, and in 2020 that caution was right for
reasons (2022's re-rating) no filing of the time contained; and a run of CHEAP calls on a stock whose revenue growth rebounds on an easy
comparison (2021) says little about the next two years.


# 2022-2026 (hindsight)

Patterns seen in `outcome.json` for the 256 META weekly dates of 2022-01-07 to 2026-11-27 (retro/README.md, "META 2022-2026"). They are
**labels and hypotheses**: never feed them back into the method or the fact sheet. The batch was scored only after its build, validation
outputs, README section and firewall result were committed and pushed (29a880a36); the outcomes were computed on 2026-11-30 by the
session that built it. Only the 152 dates to 2024-11-29 have a 2-year horizon (the 3-year line only 2022-2023's); the dates of December 2024
to November 2026 have 1-year or 6-month horizons at most and are summarized below the tables, not scored. Dividends (from 2024) are in the
total returns. The same conventions as above (hurdle +32.2% over two years; "Call held" is `call_check_2y`).
## 2022 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 52 | +193.3% | +6.1% to +519.2% | 48 | 52 | +133.2% | 52 |
| latest print Q3 2021 (2022-01-07 to 2022-01-28) | 4 | +26.5% | +6.1% to +30.6% | 0 | 4 | -9.8% | 4 |
| latest print Q4 2021 (2022-02-04 to 2022-04-22) | 12 | +130.2% | +100.3% to +161.9% | 12 | 12 | +47.3% | 12 |
| latest print Q1 2022 (2022-04-29 to 2022-07-22) | 13 | +186.6% | +116.1% to +216.0% | 13 | 13 | +114.9% | 13 |
| latest print Q2 2022 (2022-07-29 to 2022-10-21) | 13 | +225.8% | +185.3% to +367.0% | 13 | 13 | +165.1% | 13 |
| latest print Q3 2022 (2022-10-28 to 2022-12-30) | 10 | +417.3% | +381.3% to +519.2% | 10 | 10 | +327.9% | 10 |

3-year: +79.6% to +661.1% (median +327.7%), cleared the 3-yr hurdle 52, beat SPY 52
max drawdown within 2y: -73.4% to -18.4%; 2-yr landing: {'BASE': 52}

## 2023 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class CHEAP, legacy tier BUY | 19 | +234.2% | +128.8% to +386.2% | 19 | 19 | +185.1% | 19 |
| class FAIR, legacy tier BUY | 2 | +161.7% | +140.3% to +161.7% | 2 | 2 | +131.5% | 0 |
| class RICH, legacy tier BUY | 6 | +151.0% | +143.0% to +162.9% | 6 | 6 | +107.4% | 0 |
| class RICH, legacy tier ACCUMULATE | 10 | +138.4% | +103.8% to +154.2% | 10 | 10 | +107.7% | 0 |
| class FAIR, legacy tier ACCUMULATE | 7 | +155.7% | +150.3% to +172.0% | 7 | 7 | +113.2% | 0 |
| class RICH, legacy tier WATCHLIST | 8 | +93.2% | +80.8% to +101.5% | 8 | 8 | +99.1% | 0 |
| latest print Q3 2022 (2023-01-06 to 2023-01-27) | 4 | +345.6% | +336.2% to +386.2% | 4 | 4 | +277.9% | 4 |
| latest print Q4 2022 (2023-02-03 to 2023-04-21) | 12 | +234.2% | +128.8% to +327.3% | 12 | 12 | +185.1% | 12 |
| latest print Q1 2023 (2023-04-28 to 2023-07-21) | 13 | +148.3% | +129.8% to +174.6% | 13 | 13 | +110.9% | 3 |
| latest print Q2 2023 (2023-07-28 to 2023-10-20) | 13 | +150.8% | +121.4% to +172.0% | 13 | 13 | +112.9% | 0 |
| latest print Q3 2023 (2023-10-27 to 2023-12-29) | 10 | +94.6% | +80.8% to +154.2% | 10 | 10 | +100.3% | 0 |

3-year: +76.1% to +411.2% (median +136.0%), cleared the 3-yr hurdle 47, beat SPY 47
max drawdown within 2y: -34.2% to -18.4%; 2-yr landing: {'BASE': 4, 'BULL': 48}

## 2024 (52 dates)

| Group | Dates | Median 2-yr total return | Range | Cleared 15%/yr hurdle | Beat SPY | Median m12-24 avg price | Call held |
|---|---|---|---|---|---|---|---|
| class RICH, legacy tier WATCHLIST | 16 | +16.6% | +1.1% to +88.3% | 3 | 2 | +13.4% | 13 |
| class RICH, legacy tier AVOID | 3 | +62.8% | +22.9% to +71.6% | 2 | 2 | +70.2% | 1 |
| class FAIR, legacy tier ACCUMULATE | 26 | +28.9% | +9.1% to +53.2% | 10 | 3 | +38.2% | 18 |
| class FAIR, legacy tier WATCHLIST | 3 | +9.7% | +8.7% to +15.2% | 0 | 0 | +26.4% | 0 |
| latest print Q3 2023 (2024-01-05 to 2024-01-26) | 4 | +72.5% | +62.8% to +88.3% | 4 | 4 | +79.0% | 0 |
| latest print Q4 2023 (2024-02-02 to 2024-04-19) | 12 | +29.8% | +9.1% to +49.6% | 5 | 2 | +38.1% | 11 |
| latest print Q1 2024 (2024-04-26 to 2024-07-26) | 14 | +28.9% | +8.7% to +53.2% | 5 | 1 | +41.6% | 7 |
| latest print Q2 2024 (2024-08-02 to 2024-10-25) | 13 | +19.2% | +4.9% to +33.2% | 1 | 0 | +21.6% | 9 |
| latest print Q3 2024 (2024-11-01 to 2024-11-29) | 5 | +9.2% | +1.1% to +16.6% | 0 | 0 | +11.7% | 5 |
max drawdown within 2y: -34.2% to -34.2%; 2-yr landing: {'BULL': 8, 'BASE': 40, None: 4}

## 2025-2026 (no 2-year horizon yet)

- 2025 (52 dates; 1-year total return where complete): CHEAP 4 (the April 2025 dates) +14.2% to +37.7% (median +20.0%); FAIR 22 -16.7%
  to +5.6% (median -1.8%), 4 more with 6 months only (-16.9% to -11.8%); RICH 22 -26.9% to +7.9% (median -14.1%).
- 2026 (48 dates): 6-month returns for the 22 dates to May 2026 (FAIR 21, median -3.1%; CHEAP 1, +43.2%); nothing yet for the 26 after.

Ranks across the 152 dates with a 2-year horizon:
- Spearman price: 2y -0.94, m12-24 -0.86
Spearman epp_gap: 2y -0.73, m12-24 -0.62
Spearman ratio_b: 2y -0.82, m12-24 -0.69
Spearman adj_gap: 2y +0.58, m12-24 +0.44
Spearman proxy: 2y -0.82, m12-24 -0.72

## What the outcomes say (hypotheses)

- **The 2022 CHEAP calls were the batch's best and the class held on every one.** On FY21's $13.77 the stock fell to 6.6-17.2x, the
  0th-4th percentile of its own window, and all 52 dates of 2022 were CHEAP: two-year returns +6.1% to +519.2% (median +193.3%), 48 cleared
  the hurdle and all 52 beat SPY; only the four January dates (on FY20's $10.09, at 30-33x) missed it. The deepest drawdown came first
  (-73% within two years for the early dates), so the call needed the full horizon.
- **The class turned FAIR and RICH too early in 2023.** On FY22's $8.59, a GAAP year carrying the restructuring, the multiple read 20-46x,
  and from May 2023 the class went FAIR or RICH while the stock still doubled (FAIR and RICH dates of 2023: +80.8% to +172.0%, every one
  clearing the hurdle, "call held" on none). The derived readings without the one-offs move 63 classes in all, 37 of them FY2025's alone
  (from 2026-02-06), so about 26 on 2023-2025 dates, from 2023-05-19: a hindsight observation on the GAAP rule, not a reason to change it.
- **2024's RICH and FAIR calls were roughly right on the relative measure.** Two-year returns fell to +1% to +88% (FAIR/ACCUMULATE median
  +28.9%, RICH/WATCHLIST +16.6%), 15 of 48 cleared the hurdle and only 7 beat SPY; the RICH calls "held" on 14 of 19.
- **2025's RICH dates lag so far; its few CHEAP dates lead.** On one-year returns RICH (median -14.1%) trails FAIR (-1.8%) and the 4 CHEAP
  dates of April 2025 (+20.0%), the order the class implies. FY2025 at a derived $29.69 (without the tax charge) would have moved 31 FAIR
  dates of 2026 to CHEAP; their 6-month returns so far (median -3.1%) do not favour it. Too early to call.
- **The valuation measures ranked the returns again.** Across the 152 dates the entry price ranks the two-year return at -0.94, Ratio B at
  -0.82, the EPP gap at -0.73 and the proxy composite at -0.82, the signs of 2018-2021 and 2012-2013.

Hypotheses for the live model, to test on other tickers and periods, never to fold back into this archive: a multiple measured on a
year depressed by restructuring charges reads richer than the business (2023, as 2020 did with the FTC charge, but this time the
caution was wrong); and the deepest-percentile entries (2022) paid most, after a drawdown that tested the call first.
