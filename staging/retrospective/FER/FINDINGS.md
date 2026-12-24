# FER 2015-2026: findings

**Hindsight only.** These are labels computed after the models were built, validated, committed and firewalled. They are hypotheses to test on
other tickers and periods, never inputs (retro/README.md, "FER 2014-2017"). Returns are in euros with the flexible dividend's cash price; the
benchmark is SPY in dollars, so the comparison also holds the euro's move against the dollar.

# 2015-2017

## Results by class and period

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 149 | -0.2 | -14.2 | +8.9 | -17.1 | +26.7 | -13.7 | -1.4 | -21.9 | 117/149 |
| 2015 H1 | 18 | -3.4 | -4.5 | +3.4 | -14.3 | -2.0 | -35.8 | -9.2 | -31.6 | 18/18 |
| 2015 H2 | 27 | -14.2 | -24.4 | -6.6 | -37.9 | -5.8 | -49.0 | -15.0 | -31.6 | 27/27 |
| 2016 H1 | 25 | +3.7 | -12.3 | +1.9 | -35.4 | +23.8 | -21.6 | -0.4 | -21.9 | 25/25 |
| 2016 H2 | 27 | +10.0 | -7.7 | +9.9 | -24.9 | +56.9 | +12.2 | +2.4 | -21.9 | 27/27 |
| 2017 H1 | 26 | -5.0 | -19.5 | +18.2 | -6.4 | +34.9 | +6.8 | -2.4 | -21.9 | 20/26 |
| 2017 H2 | 26 | +0.7 | -14.4 | +47.9 | +25.1 | +31.0 | -11.6 | +13.2 | -18.1 | 0/26 |
| all | 149 | -0.2 | -14.2 | +8.9 | -17.1 | +26.7 | -13.7 | -1.4 | -21.9 | 117/149 |

2-year scenario landing by class: RICH BASE 42, RICH BEAR 1, RICH BULL 48, RICH XBULL 58

(`python3 retro/generators/fer/findings_tables.py`; medians.)

## What the labels say

- **The class carried no information by itself.** All 149 dates are RICH, so 117 hits of 149 is the hit rate of saying RICH every week. The median two-year return was
  +8.9% against a 32% hurdle and 17 points behind SPY.
- **The misses are all late.** The first is 2017-01-27, and every date of the second half of 2017 missed: the share returned a median +48% over the two years to late 2019, 25 points ahead of SPY.
- **The tier separated the dates; the class did not.** Ratio B falls when the price comes near the BEAR scenario:

  | Tier | Dates | 2y total %, median | 2y vs SPY, median | Missed the 32% hurdle | Lagged SPY |
  |---|---|---|---|---|---|
  | AVOID | 108 | +4.3 | -25.4 | 108 of 108 | 103 of 108 |
  | WATCHLIST | 24 | +32.7 | +7.9 | 12 of 24 | 9 of 24 |
  | ACCUMULATE | 15 | +50.9 | +27.7 | 3 of 15 | 3 of 15 |
  | BUY | 2 | +12.7 | -27.4 | 2 of 2 | 2 of 2 |

  Read with care: 12 of the 15 ACCUMULATE dates and 15 of the 24 WATCHLIST dates are in 2017, so this is largely one episode, the rise of 2018-2019.
- **The price level did most of the work.** Rank correlation with the two-year return: price -0.58, adjusted gap -0.23. With one year of EPS as the anchor on every date, the P/E is the price, so this is
  a statement about a share that moved between 16 and 23 euros and nothing finer.
- **The signals were weak, and two had the wrong sign:** 407 ETR traffic +0.33, like-for-like sales +0.15, EBITDA margin -0.15, EBIT margin -0.31, construction order book -0.33.
- **The EPP floor held nearly every time.** The low of the next two years was at or under the floor on 7 of 149 dates, and a median 7% above it. The lowest close was 15.95 on 2016-06-27, after the vote in the United Kingdom.

## What to doubt

- The windows overlap: 149 weekly dates hold about three independent two-year periods.
- One year of EPS (EUR 0.55) anchors every date. With FY2015 kept, 97 dates would be CHEAP, and with growth as reported in BASE, 54 classes would change. The class result rests on those rules, which were older than this ticker.
- Net profit is a poor anchor for a holder of the 407 ETR and Heathrow: it moved from 0.55 to 0.98 to 0.51 on sales of assets, derivatives and tax. An anchor on the projects' dividends is a hypothesis for a later method, not for this archive.

# 2018-2021

Hindsight only, computed after the 209 models, the README part and the firewall result were committed (retro/README.md, "FER 2018-2021").

**Corrected on 2026-12-24:** Yahoo lists the dividend of 2023-07-05 net of Dutch tax (EUR 0.244); the scoring now uses the company's gross EUR 0.2871 (`gross_dividend` in retro/retro_tool.py). 78 outcomes of this part changed, 2020-07-10 to
2021-12-30, by at most 0.3 points of return. No label changed: held, hurdle and SPY are as before on every date.

## Results by class and period

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| RICH | 209 | +10.9 | +6.6 | +20.7 | +2.3 | +42.6 | -14.7 | +10.3 | -28.6 | 94/209 |
| 2018 H1 | 26 | +24.2 | +15.9 | +45.6 | +31.9 | +40.6 | -15.7 | +40.9 | -42.6 | 0/26 |
| 2018 H2 | 26 | +48.3 | +36.6 | +33.9 | +5.3 | +52.5 | -13.3 | +37.2 | -42.6 | 4/26 |
| 2019 H1 | 26 | +16.8 | +13.9 | +13.7 | -32.6 | +25.1 | -31.6 | +7.4 | -42.6 | 26/26 |
| 2019 H2 | 26 | -10.8 | -28.6 | +4.2 | -47.7 | +1.6 | -31.2 | -10.5 | -42.6 | 26/26 |
| 2020 H1 | 26 | -0.8 | -42.0 | +4.7 | -45.9 | +22.8 | -26.9 | +2.9 | -28.6 | 25/26 |
| 2020 H2 | 27 | +14.7 | -17.0 | +16.0 | +0.1 | +43.1 | +8.2 | +11.2 | -17.8 | 13/27 |
| 2021 H1 | 25 | +12.3 | +3.9 | +26.9 | +22.9 | +64.1 | +34.1 | +13.4 | -17.8 | 0/25 |
| 2021 H2 | 27 | +3.1 | +11.4 | +22.7 | +20.8 | +56.9 | +26.3 | +6.2 | -17.8 | 0/27 |
| all | 209 | +10.9 | +6.6 | +20.7 | +2.3 | +42.6 | -14.7 | +10.3 | -28.6 | 94/209 |

2-year scenario landing by class: RICH BASE 17, RICH BEAR 1, RICH BULL 41, RICH XBULL 150

(`python3 retro/generators/fer/findings_tables.py --from 2018-01-01 --to 2021-12-31`; medians.)

## What the labels say

- **RICH was the wrong call more often than not.** All 209 dates are RICH and 94 hits is worse than a coin toss: the median date returned +20.7% in two years, 2 points ahead of SPY. Every date of the first half of 2018 and of 2021 missed.
- **The tier separated the dates again; the class did not.**

  | Tier | Dates | 2y total %, median | 2y vs SPY, median | Missed the 32% hurdle | Lagged SPY |
  |---|---|---|---|---|---|
  | AVOID | 132 | +15.1 | -22.6 | 127 of 132 | 79 of 132 |
  | WATCHLIST | 17 | +16.9 | +3.5 | 15 of 17 | 6 of 17 |
  | ACCUMULATE | 15 | +34.0 | +22.9 | 7 of 15 | 5 of 15 |
  | BUY | 45 | +36.2 | +19.4 | 14 of 45 | 11 of 45 |

  Read with care: 43 of the 45 BUY dates run from February 2018 to early January 2019, one episode of a share between 16 and 19 euros before the rise of 2019.
- **The price level did most of the work, as in 2015-2017.** Rank correlation with the two-year return: price -0.71. The anchor moved only between 0.55, 0.62 and 0.61, so the P/E is still close to being the price.
- **The adjusted gap ranked the dates better than before** (+0.46; it was -0.23 in 2015-2017), so its sign is not stable.
- **The signals were weak:** 407 ETR traffic +0.27, order book +0.15, like-for-like sales +0.14, EBIT margin -0.07, EBITDA margin -0.12.
- **The pandemic did not break the pattern.** The low close of the fall, 18.96 among the weekly dates (2020-03-20), was AVOID, and returned +40.6%: with 2019 out, the model compared it with a P/E range of calmer years.

## What to doubt

- The windows overlap: 209 weekly dates hold about four independent two-year periods, one of them the pandemic.
- The BUY result holds two years of EPS on two bases as its anchor. Leaving FY2017 out, a test that EUR 14M decides, moves 73 tiers.
- The value that the market paid for (the 407 ETR, the Texas managed lanes, the sale of Services) is hardly in an EPS that was a loss in two of the four years. RICH measures the anchor as much as the share.

# 2022-2026

Hindsight only, computed after the 259 models, the README part and the firewall result were committed (retro/README.md, "FER 2022-2026"). Prices to 2026-12-22, completed closes only.
A two-year result exists for the 155 dates to 2024-12-20, a one-year result for the 207 to 2025-12-19 and a six-month result for the 233 to 2026-06-19. The rest are open: their
blanks are not results. The dividend of 2023-07-05 is scored at the company's gross EUR 0.2871, not Yahoo's EUR 0.244 (net of tax). The outcomes were first computed without this correction and then run again: 78 changed, 2022-01-07 to
2023-06-30, by at most 0.3 points. One label changed, the one-year comparison of 2023-03-10 with SPY (level before, 0.2 points ahead now); no "held" or hurdle label did.

## Results by class and period

| group | dates | 1y total % | 1y vs SPY | 2y total % | 2y vs SPY | 3y total % | 3y vs SPY | to avg m12-m24 % | max drawdown % | call hit 2y |
|---|---|---|---|---|---|---|---|---|---|---|
| CHEAP | 17 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -9.0 | 0/0 |
| FAIR | 22 | +27.6 | +17.8 | +79.0 | +35.7 | n/a | n/a | +52.3 | -25.2 | 0/5 |
| RICH | 220 | +26.6 | +7.6 | +57.3 | +18.1 | +96.5 | +32.6 | +37.0 | -15.0 | 5/150 |
| 2022 H1 | 25 | +15.9 | +18.7 | +51.5 | +27.3 | +81.5 | +40.2 | +26.7 | -15.0 | 0/25 |
| 2022 H2 | 27 | +22.7 | +7.9 | +57.0 | +8.2 | +118.2 | +32.3 | +39.0 | -11.0 | 0/27 |
| 2023 H1 | 26 | +30.8 | +3.5 | +58.5 | +13.9 | +120.8 | +45.8 | +38.5 | -11.0 | 0/26 |
| 2023 H2 | 26 | +28.9 | -1.1 | +72.7 | +22.1 | +85.0 | +18.5 | +42.0 | -14.6 | 0/26 |
| 2024 H1 | 26 | +23.0 | +8.1 | +72.4 | +30.8 | n/a | n/a | +41.8 | -15.4 | 0/26 |
| 2024 H2 | 26 | +34.9 | +17.9 | +46.3 | +13.0 | n/a | n/a | +48.6 | -26.0 | 5/25 |
| 2025 H1 | 26 | +40.4 | +18.0 | n/a | n/a | n/a | n/a | +29.9 | -31.6 | 0/0 |
| 2025 H2 | 26 | +3.0 | -7.9 | n/a | n/a | n/a | n/a | +4.3 | -31.6 | 0/0 |
| 2026 H1 | 26 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -30.1 | 0/0 |
| 2026 H2 | 25 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | -11.2 | 0/0 |
| all | 259 | +26.9 | +7.6 | +57.7 | +18.6 | +96.5 | +32.6 | +37.3 | -15.0 | 5/155 |

2-year scenario landing by class: CHEAP None 17, FAIR BULL 5, FAIR None 17, RICH BULL 38, RICH None 70, RICH XBULL 112 (None: the two-year window is still open)

(`python3 retro/generators/fer/findings_tables.py --from 2022-01-01 --to 2026-12-31`; medians. The open windows' drawdowns run to the last close only.)

## What the labels say

- **RICH was wrong nearly every week.** 145 of the 150 scored RICH dates missed the call: the median date returned +57.3% in two years, 18 points ahead of SPY. The worst scored date, 2024-10-18, returned +18.4%.
- **The five FAIR dates of spring 2024 missed the other way.** They returned a median +79.0%, far above the band that FAIR expects.
- **No CHEAP date can be judged yet.** All 17 are in 2026. The first, 2026-03-20, was down 9.6% after six months, 28 points behind SPY, as the share fell to 43.22 on 2026-10-15. At the last close, 57.30, the median CHEAP
  date is up about 13% before dividends.
- **The tier said nothing here.** 153 of the 155 scored dates are AVOID, and 147 of them cleared the 32% hurdle. The pattern of 2015-2021, in which ACCUMULATE and BUY beat AVOID, has no dates to repeat itself on.
- **The price level stopped ranking the dates.** Rank correlation with the two-year return: price +0.01 (it was -0.58 and -0.71), adjusted gap +0.12, P/E percentile +0.09.
- **The signals stayed weak:** like-for-like sales +0.38, 407 ETR traffic +0.22, order book -0.06, EBITDA margin -0.10, EBIT margin -0.15.
- **The EPP floor was never near.** No date saw the floor within two years; the low of the window was a median 78% above it.

## What to doubt

- The windows overlap: 155 weekly dates hold about one and a half independent two-year periods, both in one long rise from 23 to 63 euros.
- The anchor lagged the company. EUR 0.61, 0.32 and 0.60 stood for a group whose value lies in the 407 ETR and the US managed lanes, and whose two largest years (2021 and 2024) are out as one-off gains. RICH measured that gap.
- The classes of 2026 rest on FY2025's EUR 1.21 and on 2022's P/E of about 150. Without FY2025 there would be no CHEAP date in the sample.

# Across 2015-2026

Hindsight only: 617 dates, 513 of them scored over two years (`python3 retro/tools/all_years_summary.py FER`; `--check` proves the tables below).

| Label | dates | right | the same call on every date | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|---|---|
| FAIR | 5 | 0 (0%) | 32% | +79.0% | +35.7 | 100% |
| RICH | 508 | 216 (43%) | 42% | +24.6% | +5.3 | 55% |
| All | 513 | 216 (42%) |  | +24.7% | +5.7 | 56% |

| Year | price range | CHEAP/FAIR/RICH | median 2y return | median vs SPY, points | cleared 15%/yr | calls right |
|---|---|---|---|---|---|---|
| 2015 | 18.96-23.14 | 0/0/45 | -2.9% | -28.6 | 0 | 45 of 45 |
| 2016 | 16.15-20.14 | 0/0/52 | +6.4% | -30.1 | 0 | 52 of 52 |
| 2017 | 16.95-20.75 | 0/0/52 | +27.1% | +3.4 | 24 | 20 of 52 |
| 2018 | 16.30-19.77 | 0/0/52 | +37.9% | +21.6 | 37 | 4 of 52 |
| 2019 | 18.02-27.18 | 0/0/52 | +8.8% | -38.2 | 0 | 52 of 52 |
| 2020 | 18.57-29.87 | 0/0/53 | +14.5% | -21.2 | 2 | 38 of 53 |
| 2021 | 19.80-27.56 | 0/0/52 | +24.5% | +22.1 | 8 | 0 of 52 |
| 2022 | 22.82-26.83 | 0/0/52 | +54.1% | +14.1 | 51 | 0 of 52 |
| 2023 | 25.22-33.02 | 0/0/52 | +62.7% | +17.5 | 52 | 0 of 52 |
| 2024 | 33.22-41.00 | 0/5/46 | +59.7% | +23.2 | 46 | 5 of 51 |

| Group | dates | median 2y return | median vs SPY, points | beat SPY |
|---|---|---|---|---|
| tier BUY | 47 | +35.9% | +15.7 | 72% |
| tier ACCUMULATE | 30 | +43.2% | +27.5 | 73% |
| tier WATCHLIST | 43 | +26.7% | +6.3 | 63% |
| tier AVOID | 393 | +21.6% | +1.9 | 52% |
| price above the EPP floor | 513 | +24.7% | +5.7 | 56% |
| label holds in every robustness variant | 440 | +22.1% | +2.2 | 52% |
| label changes in some variant | 73 | +46.3% | +22.7 | 81% |

- **The label carried no information in twelve years.** 508 of the 513 scored dates are RICH, and RICH held on 216 of them (43%), as often as RICH said every week would. CHEAP said every week would have held on 296 (58%).
- **The calls were right while earnings and price stood still, and wrong through the rise.** RICH held on every scored date of 2015, 2016 and 2019 and on 38 of 53 in 2020; it held on none of 2021 to 2023.
- **Within a year the price ranked the dates, across the years it did not.** A lower price was the better entry in nine of ten years, but over all dates the sign is wrong (+0.34), because the share went from 16 to 41 euros over the scored dates.
- **The adjusted gap (+0.59) and the composite (+0.58) have the right sign over all dates.** Year by year they fail in three and four of ten, so much of it is the drift of both with time.
- **ACCUMULATE and BUY beat AVOID** (medians +43.2% and +35.9% against +21.6%), on 77 dates, 64 of them in 2016 to 2018.
- **The anchor is the finding.** Seven of the twelve full years from 2014 to 2025 are out or were losses for at least a time, so one to five years of EPS carry every class. Where the EPS in use was the highest of its history, RICH held on 182
  of 262 dates; where it was lower, on 34 of 246.
- **Hypotheses only,** to test on other tickers and periods and never to fold into FER's method or fact sheet: (1) for a holder of equity-accounted concessions, the dividends that the projects pay may be a better anchor than net profit; (2) a class
  that rests on fewer than three usable years of EPS may deserve a flag of its own; (3) a year whose EPS is a small fraction of its neighbours' lifts the 90th percentile of the P/E range for a decade, and XBULL with it.
