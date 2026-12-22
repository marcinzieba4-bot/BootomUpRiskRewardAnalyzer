# Audit of the six weekly retrospectives

The six series use the same r2 rules and return definitions as the other weekly studies. The weekly reports contain the information the investor could use then. The [staged index](../staging/retrospective/index.json) also carries separate hindsight fields. Keep those fields and the findings out of every forecast.

## What was investable

**TTWO and EA** use reported revenue. Bookings measure sales activity on a different clock. The release calendar, deferred revenue and volatile profits make a mechanical growth rate fragile. The notes identify the year and basis of the earnings used when a loss prevents an ordinary P/E. EA's last observation is the final Nasdaq close, with no price path after entry.

**TMUS** begins on February 18, 2016. Splicing the earlier MetroPCS price history onto T-Mobile's statements would give the wrong operating comparison. The first comparable profitable years and the entry rule are documented in the [T-Mobile ledger](generators/tmus/README.md).

**VZ and T** use the prices that traded on the decision date. The providers' series apply distribution factors to earlier quotes. Valuation must distinguish a clean trading-day comparison from a return that crosses a separation. The outcome convention uses the vendor-adjusted series with ex-date cash added separately. For a position held across a distribution it approximates converting the spun interest into the parent at the adjustment factor. It does not follow a second position in the distributed shares. This matters particularly for WarnerMedia. No second cash credit for distributed shares enters returns.

**DTEGY** follows one US ADR representing one ordinary share. Published euro earnings and the latest ECB fixing available by each US close give the dollar multiple on that date. The forecast holds the current conversion constant. The gross dividend proposal in the report differs from ADR cash in the realized return. The outcome makes no investor-specific withholding or fee adjustment.

## What changed in the second review

We regenerated all 5,492 reports from the same dated facts and prices. The original r2 scores, classifications, scenario prices, tiers and outcomes are unchanged. Where the model carries a past profit into the open year, the report identifies its basis. Verizon and T-Mobile include additional earlier filing references for the wireless and quarterly comparisons.

**Downside checks.** The model measures downside to BEAR even when a shrinking revenue base makes BASE lower. All affected reports show an alternative using the lower price: 144 in the second review, 92 after the Claude review's fixes (TTWO 78, T 14; EA's 52 all came from margin steps derived from guided costs, which that review removed), 54 since TTWO moved to method r3 (TTWO 40, T 14) and 40 since T's FY2008 gap (owner decision 4): T's 14 weeks, 2011-10-21 to 2012-01-20, had BEAR capped at 0%, and the FY2002–FY2003 step now restored to the history sets it at −20.0%. Before that change, the alternative moved AT&T's trading tier twice. Under r2, Take-Two's 2014-08-07 report also suppressed the implied add level because rounding brought BASE to zero; no r3 date does. A lower scenario remains a model estimate with no guarantee of a floor.

**Operating evidence.** The weekly comparisons keep service revenue separate from equipment sales, distinguish churn definitions and isolate profit attributable to Deutsche Telekom shareholders. The publishers explain the different timing of reported revenue and bookings. Take-Two’s [recognition test](generators/ttwo/recognition.py) uses the subsequent release only in the hindsight analysis. Revenue guidance got the direction of the next quarter’s growth right in 31 of 36 pairs, compared with 23 for each of bookings and contemporaneous reported growth.

The seven new sensitivity cases supplement 54 existing cases. Each of the 54 original replays produced identical dated results. Because the second review followed observation of returns, even a successful alternative needs fresh evidence before it could justify a change to the valuation method.

**Training exports (owner decision 7, 2026-12-22).** The downside alternatives and operating comparisons above were chosen after returns were seen. Training exports therefore leave them out: each engine marks them, and `retro/tools/export_training.py` drops the marked blocks and the constants only they read. It then reruns every date and checks that metrics, classes and tiers are unchanged. The staged reports keep the lines. See [the decision](six_ticker_review.md).

## What changed in the Claude review (2026-12-21)

A review of each series against method r2, the filings and the Claude-built precedents ([summary](six_ticker_review.md)) left the facts unchanged except for VZ dividend timing, two TTWO 10-Ks added for Rule T and quote fields. It fixed the builder deviations below and rewrote the report text. Metrics changed on TTWO 264 dates (16 price states, 0 tiers), VZ 2 (0, 0), T 59 (0, 0) and EA 417 (133 states, 144 tiers). TMUS and DTEGY changed in wording only. The tables in this file that follow from the main case were re-measured where the price data allowed; the EA sensitivity table could not be (see its note).

**Method r3 (same day, owner decision).** After the review the owner moved TTWO and EA to method r3: where the latest release guides the full fiscal year and a full year on the same revenue measure precedes it, that full-year growth replaces the next-quarter guide in BASE and the growth factor ([rule](README.md#method-r3-frozen-2026-12-21-the-full-year-revenue-guide-for-base)). Against the r2 series, metrics changed on TTWO 936 dates (159 price states, 153 tiers) and EA 839 (63 states, 101 tiers). The TTWO tables in this file were re-measured on the r3 series; the EA tables could not be.

**Method r4 (same day, owner decision).** The owner then capped the age of the EPS anchor: a week is built only if its anchor is the current year's guide, the latest full year, or a year carried across one excluded year ([rule](README.md#method-r4-frozen-2026-12-21-a-two-year-cap-on-the-eps-anchors-age)). TTWO, EA and DTEGY move to r4. It drops 241 TTWO weeks, 194 EA weeks and 208 DTEGY weeks, and the remaining weeks' numbers are unchanged. VZ, T and TMUS never carry an anchor that old. The TTWO and DTEGY tables in this file were re-measured on the r4 series.

**DTEGY Rule T (same day, owner decision).** The owner approved the ten-year calibration of DTEGY's signal bands, FY1997–FY2006 with the German GAAP years from Deutsche Telekom's 2002–2004 annual reports, keeping the 2002 write-down seam as published ([details](generators/dtegy/README.md#decade-rule-t-owner-decision-3-2026-12-21)). It is r2's own Rule T, so DTEGY stays on r4. Against the r4 series, the proxy changes on 702 of 781 weeks and the price state on 70, with no tier moves. The DTEGY rows in this file were re-measured.

**T's FY2008 gap (2026-12-22, owner decision 4).** The pension recast that made FY2008 a loss no longer restarts T's history in FY2009: FY2008 is a gap, its own days leave the P/E window, and earlier years stay as published, the reading XOM, AVGO and NKE apply, now stated in r2 ([details](generators/t/README.md#decision-4-fy2008-as-a-gap-2026-12-22)). T stays on r2. Metrics change on 368 weeks from 2011-01-14 to 2018-01-26, with 51 price states and 98 tiers. The restored years bring a basis seam (recast FY2006–07 against old-basis FY2001–05) that sets XBULL at +46.5%/yr to January 2015. The T rows in this file were re-measured.

**VZ's anchor and T's perimeter (2026-12-22, owner decision 6).** VZ's EPS outlooks from January 25, 2022 exclude acquisition amortization, which its history keeps, so they now give no EPS value and the last full year carries forward (the PEP 2008 core rule and the AVGO rule; [details](generators/vz/README.md#decision-6-one-eps-basis-from-2022-2026-12-22)). 255 weeks change, with 87 price states and 82 tiers. T's P/E readings now use one perimeter after the WarnerMedia spin-off: pre-April-11 days whose EPS is on the continuing basis use the distribution-adjusted price, a new r2 note ([details](generators/t/README.md#decision-6-one-perimeter-after-the-separation-2026-12-22)). 243 weeks change, with 6 price states and 21 tiers. VZ's BEAR seams and T's pension marks stay as published. The owner then applied the same rule to VZ, from dated recasts added to its fact sheet (Idearc's FY2005–06, Frontier's FY2010): 652 weeks change, with 16 price states and 13 tiers. Both stay on r2. The VZ and T rows in this file were re-measured.

## Validation before scoring

1. Reconstruct as-of prices, run the standard point-in-time validator and compare the engine, printed report, classification and exported metrics. Check the original publication clock independently of the quarter end. The weekly rule uses the first session strictly after a newly eligible release when one exists that week. Otherwise it takes the week's last session.
2. Remove all later dated records, stock quotes and index quotes. Rebuild into a temporary directory and require exact equality to each saved model. This checks both date filtering and the price windows. Corporate action metadata still supplies the conversion from vendor units back to as-traded units.
3. Perturb an active quarter's revenue, a figure in the current annual vintage and, where applicable, the dividend rate in separate temporary copies. Count each newly observed effective date once. The tests ask whether the model bytes respond. A responsive input need not change the investment decision.
4. Review the later-token scan against the literal inputs. Counts, money, percentages and even date fragments can coincide with later figures. A hit is a request to check provenance. The positive control looks for a token of the current release. Independent replay is especially important when the same figure already occurred in an earlier statement.

| Series | Weeks | Ledger sources | Prints used | Quarter | Annual | Dividend | Warnings | Later-token pairs | Matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TTWO | 748 | 188 | 58 | 58 | 18 | — | 209 | 1,513,056 | 912 |
| TMUS | 565 | 89 | 44 | 44 | 17 | 14 | 0 | 466,607 | 16 |
| VZ | 989 | 310 | 77 | 77 | 48 | 77 | 0 | 1,102,631 | 0 |
| T | 989 | 229 | 77 | 77 | 43 | 64 | 0 | 1,931,073 | 51 |
| DTEGY | 781 | 106 | 61 | 61 | 16 | 16 | 0 | 1,479,598 | 726 |
| EA | 777 | 173 | 61 | — | — | — | 72 | 1,368,660 | 153 |

TTWO, DTEGY and EA are counted after method r4 dropped the weeks whose EPS anchor is over two fiscal years old. Their replays also rebuild every dropped week and require the cap to reject it: 241 TTWO and 208 DTEGY weeks. EA's replay could not be re-run because its recent prices answer 403, so its response counts are omitted.

### Sources and timing

Independent checks matched 754 filing accessions in the five US ledgers to SEC submissions metadata. New York acceptance after the close moves availability to the next trading session. One market announcement precedes the eligibility of the later SEC copy. The WarnerMedia joint release is dated Friday, April 8, 2022 and the separation traded on Monday, April 11. The April 11 evening filing was available by April 12. The first affected weekly close is April 14. No weekly model relies on that filing ahead of its eligibility. The German evidence uses the company's own dated reports and ECB fixings.

The match and warning breakdowns in the TTWO, DTEGY and EA bullets were counted on the full series, before method r4 dropped weeks. The table above has the current totals.

* [TTWO](generators/ttwo/README.md) compares 58 interim statements with the release columns. For Q1 FY2021 the 10-Q reports $91.821 million in prior marketing expense against the release's $74.833 million. Both were usable by the same weekly entry, and the 10-Q decides the comparison. The 2,404 verified excerpts include the material adjustments and the two 10-Ks added so that each Rule T change comes from one filing. Calendar warnings come from fiscal labels, launch schedules of the time, margins and guidance amounts. Of 1,103 matches, 775 are the magnitude of the fixed negative 1,410 bp gross margin threshold. Ten are the $210 million low end of the December 17, 2009 quarter guide, which BASE keeps from 2009-12-24 to 2010-02-26 because its year-ago base includes distribution; the same token already matched on 2009-12-18. The rest trace to dated guidance, growth and margins, earlier quotes, multiples and counts of observations.
* [TMUS](generators/tmus/README.md) matches 967 verbatim excerpts and 360 current and comparative financial statement amounts using original-accession XBRL. Three numeric matches are P/E counts. The other 13 are a $1,085M decline in quarterly equipment sales, disclosed in July 2022 ($4,130M against $5,215M).
* [VZ](generators/vz/README.md) verifies 4,225 excerpts and 708 statement cells across 59 quarterly reports. Each revision has its own effective date. Fiscal 2010 and 2016 have gaps between initial and adjusted EPS availability; on 2011-01-26 FY2010 is excluded as distorted. Dividend declarations without a time enter the next session. The Claude review added 10 excerpts from four filings, checked separately. Both the calendar and token scans were clear.
* [T](generators/t/README.md) matches 1,295 excerpts. Dividend timing uses contemporary evidence and the issuer's payment history. The 2008 increase is dated conservatively from documented public availability. The calendar scan was clear. All 51 numeric matches trace to the reported quarterly comparisons, including sales changes of $1,775M, $1,023M and $1,142M and a $2,625M change in the nonoperating balance.
* [DTEGY](generators/dtegy/README.md) checks 100 PDF hashes, 926 page and field references, 100 verbatim profile quotes and 5,619 ECB fixings. Of 1,074 numeric matches, 956 are URL fragments, four are translated dividends or EPS, and 114 are reported changes in EBIT or revenue (€1,785M, €2,356M and €3,867M). All 52 calendar warnings refer to €2,024M of FY2008 group earnings.
* [EA](generators/ea/README.md) verifies 2,641 source fragments. There are 57 interim release comparisons and one final 10-Q used directly. The 72 calendar warnings are latest-print amounts (net bookings, revenue and margin changes) on 55 dates, 17 counts of eligible P/E observations and 9 fiscal source names such as Q1-2025. The 264 numeric matches cover P/E sample sizes (170), quarterly calculations (78), public guidance (12) and calibration thresholds (4). The 52 matches added in the Claude review are the P/E day count 1,259 on the FY2020 dates, whose window now holds FY2015–FY2019 only.

### EA price reconstruction

The current Yahoo symbol returned one close. [The EA price adapter](ea_prices.py) recovers 7,443 daily observations from January 2, 1997 through August 4, 2026. It reads the unadjusted-for-cash close from [Paul Mooney's Yahoo archive](https://www.kaggle.com/datasets/paultimothymooney/stock-market-data) up to August 3, 2021 and the [Stock Analysis daily series](https://stockanalysis.com/api/symbol/s/EA/history?range=Max) thereafter. Both use a consistent split basis. The 342 common full sessions before the archive's partial last day agree within half a cent. The 2000 and 2003 splits predate all staged entries.

Two additional copies of Yahoo prices check the join. [Jackson Crow's data](https://www.kaggle.com/datasets/jacksoncrow/stock-market-dataset) agree with the first archive on all 7,693 common closes, including dates before the working sample. [S&P 500 history](https://www.kaggle.com/datasets/andrewmvd/sp-500-stocks) agrees with Stock Analysis on 766 common sessions from August 4, 2021 through August 20, 2024. The final Nasdaq close of $209.70 matches Yahoo. All 23 ex-dates and $4.25 of cash from [CompaniesMarketCap](https://companiesmarketcap.com/electronic-arts/dividends/) reconcile with [Digrin](https://www.digrin.com/stocks/detail/EA/) and the payment rates in EA's filings. The $210 deal consideration is never appended as a traded close. These comparisons detect transcription, join and adjustment errors. Copies of Yahoo share a common underlying feed.

In the Claude review (2026-12-21) the Stock Analysis endpoint answered with a Cloudflare challenge and no other daily source was reachable. Dates before 2021-08-04 were rebuilt from the archive. The 262 later dates kept the market block of their staged models (price, P/E window, volatility) after a check that their EPS inputs had not changed; on 657 earlier dates this method reproduced a full rebuild byte for byte. The prices themselves are unchanged.

### Independent market history check

All 12 daily DTEGY quotes for October 16–31, 2019 in the downloaded feed match Dynatrace (DT), including volume. [The price repair](generators/dtegy/README.md#october-2019-quote-correction) restores the ADR from Macrotrends. The two affected weekly closes are $17.74 on October 18 and $17.62 on October 25. The latter entry moves from FAIR to CHEAP and still misses its test. The repair changes 105 two-year paths and return figures for ten entry dates. The earnings data and scoring rules remain fixed. All 2,499 other common closes agree within half a cent plus floating-point tolerance. Rebuilding the full series also corrects the rolling window and prior entries whose return paths cross those dates.

As-traded closes over 2,513 overlapping sessions in the Macrotrends captures for VZ, T, TMUS, TTWO and SPY each matched the working series within the same tolerance. EA had seven differences among 2,417 sessions. Two were $0.03 and $0.04, and five in July 2026 were against a repeated $208.90 mark. We retained the trading-day series described above. All seven discrepancies were below 0.2%.

## How sensitive are the calls?

Each line compares the saved model with one alternative using only data public on the same day. The denominator includes dates on which that alternative has no effect. The five period columns count changes among CHEAP, FAIR and RICH. The remaining columns count changes over the full series. “Tier” is the legacy Ratio B recommendation. “Prices” means at least one scenario price changed. “Floor” means the EPP amount changed. Changes need not be in the same direction. Do not sum rows because the same week can change in more than one test.

The two signal extremes set the five operating observations to their BEAR or XBULL cutoffs. The theme score stays fixed. Deutsche Telekom's bands had ties at the BEAR cutoffs, and a separate five-score test broke them; both ended with the decade Rule T, so its BEAR cutoffs already put all five operating signals at BEAR. Flat shares removes the historical net share change from BASE. Zero dividend removes the forecast payout while leaving entry prices untouched. A five-year window recalculates the multiple distribution, the annual lows and the current percentile. Issuer-specific variants and exclusions are defined in the linked sensitivity code.

### [TTWO](generators/ttwo/sensitivity.py) · 748 starts

Measured on the method r4 series (2026-12-21): r3's full-year rule, with the 241 weeks whose EPS anchor is over two fiscal years old dropped. “Quarter revenue guide (r2)” restores r2's next-quarter input on the 718 weeks where the full-year guide applies. It replaces the earlier “Full-year revenue growth” row, which measured the same switch from the r2 side.

| Variant | 08–09 | 10–13 | 14–17 | 18–21 | 22–26 | State | Tier | Proxy | Prices | Floor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 11 | 27 | 74 | 79 | 5 | 196 | 0 | 748 | 0 | 0 |
| XBULL cutoffs | 5 | 0 | 9 | 19 | 7 | 40 | 0 | 733 | 0 | 0 |
| Flat shares | 3 | 0 | 4 | 1 | 0 | 8 | 18 | 0 | 748 | 0 |
| Five-year P/E | 5 | 0 | 113 | 56 | 10 | 184 | 162 | 0 | 748 | 615 |
| Last positive actual EPS | 0 | 0 | 37 | 109 | 35 | 181 | 223 | 0 | 344 | 344 |
| Reported quarter growth | 0 | 23 | 25 | 37 | 24 | 109 | 128 | 0 | 732 | 0 |
| Quarter revenue guide (r2) | 5 | 10 | 26 | 18 | 7 | 66 | 74 | 0 | 718 | 0 |
| Implied operating margin step | 0 | 0 | 0 | 9 | 0 | 9 | 41 | 0 | 272 | 0 |

### [TMUS](generators/tmus/sensitivity.py) · 565 starts

| Variant | 08–09 | 10–13 | 14–17 | 18–21 | 22–26 | State | Tier | Proxy | Prices | Floor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | — | — | 3 | 93 | 94 | 190 | 0 | 565 | 0 | 0 |
| XBULL cutoffs | — | — | 10 | 2 | 14 | 26 | 0 | 565 | 0 | 0 |
| Flat shares | — | — | 0 | 5 | 16 | 21 | 23 | 0 | 513 | 0 |
| Zero forecast dividend | — | — | 0 | 0 | 14 | 14 | 0 | 0 | 0 | 0 |
| Five-year P/E | — | — | 0 | 28 | 34 | 62 | 45 | 0 | 363 | 156 |
| GAAP FY2017 | — | — | 0 | 61 | 62 | 123 | 11 | 0 | 462 | 455 |
| Include FY2022 | — | — | 0 | 0 | 15 | 15 | 7 | 0 | 202 | 104 |
| Service growth for BASE | — | — | 2 | 41 | 3 | 46 | 35 | 0 | 565 | 0 |
| Account churn proxy | — | — | 0 | 0 | 0 | 0 | 0 | 33 | 0 | 0 |
| Trailing four quarterly EPS | — | — | 29 | 29 | 49 | 107 | 93 | 0 | 517 | 517 |
| Flat sales across Sprint closing | — | — | 0 | 51 | 0 | 51 | 25 | 0 | 51 | 0 |

### [VZ](generators/vz/sensitivity.py) · 989 starts

Measured after owner decision 6 (2026-12-22), including its one-perimeter rule for VZ's distributions. “Amortization-excluding guidance” restores the pre-decision anchor, the numeric outlook, on the 255 weeks from 2022-01-26; it replaces the “Comparable annual EPS” row, which measured the same switch from the other side. “Price as traded before distributions” restores the earlier mixed perimeter. “Exclude amortization” uses the issuer's adjusted figures on both sides.

| Variant | 08–09 | 10–13 | 14–17 | 18–21 | 22–26 | State | Tier | Proxy | Prices | Floor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 49 | 16 | 83 | 151 | 15 | 314 | 0 | 989 | 0 | 0 |
| XBULL cutoffs | 27 | 16 | 53 | 35 | 2 | 133 | 0 | 989 | 0 | 0 |
| Flat shares | 2 | 1 | 14 | 12 | 1 | 30 | 14 | 0 | 950 | 0 |
| Zero forecast dividend | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Five-year P/E | 26 | 2 | 35 | 118 | 3 | 184 | 176 | 0 | 989 | 604 |
| Reported earnings | 44 | 125 | 139 | 47 | 12 | 367 | 370 | 0 | 989 | 817 |
| Amortization-excluding guidance | 0 | 0 | 0 | 0 | 87 | 87 | 82 | 0 | 255 | 255 |
| Quarter growth for sales floors | 0 | 0 | 6 | 0 | 0 | 6 | 0 | 0 | 52 | 0 |
| Remove guidance | 0 | 0 | 6 | 4 | 0 | 10 | 2 | 0 | 283 | 184 |
| Vendor P/E basis | 7 | 1 | 26 | 5 | 0 | 39 | 70 | 0 | 623 | 238 |
| Price as traded before distributions | 2 | 2 | 10 | 2 | 0 | 16 | 13 | 0 | 592 | 110 |
| Exclude amortization | 0 | 0 | 0 | 0 | 129 | 129 | 151 | 0 | 203 | 203 |

### [T](generators/t/sensitivity.py) · 989 starts

Measured after owner decision 6 (2026-12-22), which gave T's P/E readings one perimeter after the WarnerMedia spin-off. “Price as traded before separation” restores the earlier mixed perimeter on the 243 weeks from 2022-04-22; “Yahoo P/E after separation” applies the adjusted price to every pre-distribution day.

| Variant | 08–09 | 10–13 | 14–17 | 18–21 | 22–26 | State | Tier | Proxy | Prices | Floor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 53 | 84 | 21 | 26 | 53 | 237 | 0 | 989 | 0 | 0 |
| XBULL cutoffs | 2 | 30 | 41 | 15 | 14 | 102 | 0 | 989 | 0 | 0 |
| Flat shares | 12 | 13 | 14 | 5 | 3 | 47 | 110 | 0 | 950 | 0 |
| Zero forecast dividend | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Five-year P/E | 11 | 34 | 20 | 12 | 64 | 141 | 203 | 0 | 989 | 632 |
| Positive GAAP EPS | 0 | 49 | 118 | 123 | 34 | 324 | 383 | 0 | 829 | 761 |
| Issuer-adjusted EPS | 0 | 0 | 23 | 148 | 53 | 224 | 311 | 0 | 568 | 568 |
| Yahoo P/E after separation | 0 | 0 | 0 | 0 | 58 | 58 | 68 | 0 | 244 | 244 |
| Price as traded before separation | 0 | 0 | 0 | 0 | 6 | 6 | 21 | 0 | 241 | 0 |
| Quarterly growth only | 0 | 0 | 0 | 2 | 0 | 2 | 2 | 0 | 110 | 0 |
| Skip one-sided revenue floors | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 |

Since the Claude review (2026-12-21) the saved model itself skips one-sided revenue floors (the UNP/LOW rule), so the last row now measures only the six weeks of April–May 2014, where the helper keeps the superseded January range.
| Combined growth in FY07 | 16 | 0 | 0 | 0 | 0 | 16 | 16 | 0 | 16 | 0 |

### [DTEGY](generators/dtegy/sensitivity.py) · 781 starts

Measured on the method r4 series with the decade Rule T (2026-12-21), with the 208 weeks whose EPS anchor is over two fiscal years old dropped.

| Variant | 08–09 | 10–13 | 14–17 | 18–21 | 22–26 | State | Tier | Proxy | Prices | Floor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 0 | 0 | 6 | 128 | 98 | 232 | 0 | 781 | 0 | 0 |
| XBULL cutoffs | 1 | 0 | 52 | 35 | 30 | 118 | 0 | 781 | 0 | 0 |
| Flat shares | 0 | 0 | 2 | 1 | 0 | 3 | 9 | 0 | 610 | 0 |
| Zero forecast dividend | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Five-year P/E | 0 | 0 | 8 | 23 | 74 | 105 | 205 | 0 | 721 | 497 |
| Current exchange rate throughout P/E history | 0 | 0 | 47 | 17 | 29 | 93 | 148 | 0 | 781 | 520 |
| Issuer-adjusted EPS throughout | 0 | 3 | 6 | 87 | 176 | 272 | 325 | 0 | 781 | 781 |
| Issuer-adjusted EPS plus point guidance | 0 | 3 | 6 | 87 | 169 | 265 | 325 | 0 | 781 | 781 |
| Cumulative revenue growth instead of latest quarter | 0 | 0 | 16 | 17 | 6 | 39 | 45 | 0 | 527 | 0 |

### [EA](generators/ea/sensitivity.py) · 777 starts (table measured on 971)

**Out of date since the Claude review (2026-12-21) and the moves to methods r3 and r4.** Method r4 dropped 194 weeks whose EPS anchor is over two fiscal years old, so the series now has 777. Method r3 changed the main case on 839 dates. Before that, the review changed it on 417 dates (no margin step derived from guided costs; the FY2020 outlook fails the one-off test), so every row below may change. "No margin guide" now differs from the main case only on the 65 dates with an explicit margin range, and "Last usable EPS" matches it on the dates that already use last usable EPS. Re-run `python3 retro/tools/extended_review.py EA sensitivity` once the recent price source answers.

| Variant | 08–09 | 10–13 | 14–17 | 18–21 | 22–26 | State | Tier | Proxy | Prices | Floor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BEAR cutoffs | 10 | 7 | 29 | 9 | 70 | 125 | 0 | 971 | 0 | 0 |
| XBULL cutoffs | 15 | 0 | 25 | 4 | 37 | 81 | 0 | 971 | 0 | 0 |
| Flat shares | 3 | 4 | 1 | 0 | 3 | 11 | 18 | 0 | 710 | 0 |
| Zero forecast dividend | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Five-year P/E | 58 | 88 | 114 | 0 | 116 | 376 | 441 | 0 | 866 | 784 |
| All positive GAAP years | 0 | 9 | 86 | 114 | 88 | 297 | 306 | 0 | 744 | 608 |
| Last usable EPS | 3 | 0 | 81 | 27 | 96 | 207 | 226 | 0 | 690 | 690 |
| Reported revenue growth | 23 | 43 | 11 | 1 | 43 | 121 | 149 | 0 | 869 | 0 |
| No margin guide | 0 | 0 | 12 | 14 | 55 | 81 | 92 | 178 | 482 | 0 |
| Bookings growth signal | 0 | 0 | 0 | 2 | 0 | 2 | 0 | 170 | 0 | 0 |

When the market-implied score reaches a flat end of the house valuation curve, several grid points can produce the same fitted price. The fixed engine selects one grid point. A boundary score should be read alongside the price residual, particularly if the observed price compounded at the hurdle lies outside the scenario range.

## How much did valuation add?

> **Note (2026-12-21).** Not recomputed after the Claude review, the moves to methods r3 and r4, DTEGY's decade Rule T, T's FY2008 gap or decision 6 (VZ's anchor and T's perimeter, 2026-12-22): the TTWO, VZ, T, DTEGY and EA rows describe the earlier series. The per-ticker FINDINGS tables are current; EA's DIAGNOSTICS is not ([summary](six_ticker_review.md)).

The linked scorecards compare each model with three simple controls, then change the P/E history from up to ten years to five. Only starts with two-year outcomes enter this table. CHEAP, FAIR and RICH show passes from assigning that label on every date. Each has a different return test. “Net” is the change in passes from the shorter valuation history. The final two columns keep only the first entry of each original price-state run.

| Scorecard | Weeks | Original | CHEAP | FAIR | RICH | Five-year | Net | Openings | Net at openings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [TTWO](../staging/retrospective/TTWO/DIAGNOSTICS.md) | 885 | 533 | 558 | 211 | 327 | 437 | -96 | 67 | -7 |
| [TMUS](../staging/retrospective/TMUS/DIAGNOSTICS.md) | 461 | 224 | 328 | 256 | 131 | 203 | -21 | 17 | -2 |
| [VZ](../staging/retrospective/VZ/DIAGNOSTICS.md) | 885 | 364 | 365 | 347 | 516 | 400 | +36 | 68 | -7 |
| [T](../staging/retrospective/T/DIAGNOSTICS.md) | 885 | 599 | 317 | 370 | 568 | 585 | -14 | 34 | -2 |
| [DTEGY](../staging/retrospective/DTEGY/DIAGNOSTICS.md) | 885 | 472 | 394 | 383 | 490 | 492 | +20 | 65 | +2 |
| [EA](../staging/retrospective/EA/DIAGNOSTICS.md) | 866 | 595 | 379 | 221 | 487 | 381 | -214 | 42 | -9 |

AT&T and Electronic Arts exceeded every constant label on the full weekly count. Neither exceeded a constant RICH label at run openings. Verizon’s shorter window gained 36 weekly passes but lost seven at openings. These observations overlap even at many run openings. Selecting an assumption on these results would import hindsight into the training set.

The [scorecard calculation](tools/extended_scorecard.py) also compares rank correlations and rescored alternatives by entry period. Each alternative faces the same realized two-year path. The most recent period includes only completed entries. Weekly reports use dated, public evidence. All scoring against later returns stays in the findings and scorecards.

## Hindsight checks

> **Note (2026-12-21).** Not recomputed after the Claude review, the moves to methods r3 and r4, DTEGY's decade Rule T, T's FY2008 gap or decision 6 (VZ's anchor and T's perimeter, 2026-12-22): the TTWO, VZ, T, DTEGY and EA rows describe the earlier series. The per-ticker FINDINGS tables are current; EA's DIAGNOSTICS is not ([summary](six_ticker_review.md)).

The medians below use completed two-year entries. “Held” counts starts meeting the price-state test. The linked report for each stock explains the timing, repeated starts and changes in the reported business. These descriptive results do not determine the parameters above.

| Company | Two-year starts | Median TR % | vs SPY pp | M12–24 % | Drawdown % | Clear | Beat | Held |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [TTWO](../staging/retrospective/TTWO/FINDINGS.md) | 885 | +46.4 | +9.0 | +40.4 | -31.9 | 515 | 520 | 533 |
| [TMUS](../staging/retrospective/TMUS/FINDINGS.md) | 461 | +34.4 | +4.8 | +28.3 | -26.0 | 245 | 277 | 224 |
| [VZ](../staging/retrospective/VZ/FINDINGS.md) | 885 | +18.3 | -12.7 | +5.2 | -19.4 | 228 | 278 | 364 |
| [T](../staging/retrospective/T/FINDINGS.md) | 885 | +12.5 | -13.0 | +0.3 | -25.7 | 193 | 266 | 599 |
| [DTEGY](../staging/retrospective/DTEGY/FINDINGS.md) | 885 | +16.8 | -7.4 | +5.6 | -25.2 | 283 | 311 | 472 |
| [EA](../staging/retrospective/EA/FINDINGS.md) | 866 | +18.6 | -12.1 | +18.0 | -27.7 | 359 | 328 | 595 |


The reference date for outcomes is December 18, 2026, except for EA. The [return verifier](tools/extended_labels.py) looks up both stock and SPY endpoints, adds ex-date cash without reinvestment, checks the compounded 15% hurdle, and verifies daily extrema, drawdown and mean price from months 12 through 24. A partial path can have a drawdown or an average before it has a two-year verdict. Only completed horizons count in the findings.

The existing house date function caps a target day at 30, or 28 in February. The last two columns test this detail using the true calendar anniversary followed by the same preceding-session rule. They count changed two-year closing dates and changed verdicts, respectively. All archived labels follow the original convention.

| Findings | Paths | 6m | 1y | 2y | 3y | Endpoints | Verdicts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [TTWO](../staging/retrospective/TTWO/FINDINGS.md) | 989 | 964 | 937 | 885 | 833 | 7 | 0 |
| [TMUS](../staging/retrospective/TMUS/FINDINGS.md) | 565 | 540 | 513 | 461 | 409 | 3 | 0 |
| [VZ](../staging/retrospective/VZ/FINDINGS.md) | 989 | 964 | 937 | 885 | 833 | 7 | 0 |
| [T](../staging/retrospective/T/FINDINGS.md) | 989 | 964 | 937 | 885 | 833 | 6 | 0 |
| [DTEGY](../staging/retrospective/DTEGY/FINDINGS.md) | 989 | 964 | 937 | 885 | 833 | 7 | 0 |
| [EA](../staging/retrospective/EA/FINDINGS.md) | 970 | 944 | 918 | 866 | 814 | 6 | 0 |

### Dividend units and rounding

The raw AT&T feed pairs split-adjusted prices with dividends still stated in original units before April 11, 2022. The outcome routine retains the ex-dates, checks each amount against the published quarterly rate, and puts the cash on the same basis as the closes. It divides pre-separation rates by 1.324 before restoring the entry share basis. It also retains the full $0.2775 quarterly rate once in force. The January 4, 2008 start earns $3.24 over two years, four payments of $0.40 and four of $0.41. Scaling the original dividends again would give $4.29. The correction changes 43 of 885 two-year verdicts versus that double count. Only the corrected results are archived.

Verizon's earlier dividends already include the distribution adjustment. The vendor rounds some later rates to three decimals. The Take-Two feed also reports $0.001 for the September 2008 rights redemption, compared with the issuer's $0.0001. Substituting full precision for these two series changes 30 and one displayed two-year returns, respectively, each by 0.1 percentage point. No two-year verdict changes. Both series keep the standard vendor convention. T-Mobile's May 2013 special cash item predates every eligible entry.

A CHEAP call passes on either reaching the hurdle or beating SPY. RICH requires missing the hurdle and lagging SPY. FAIR uses an absolute spread of at most 15 percentage points. The results are sensitive to those asymmetric definitions and to one-decimal rounding. The five reporting periods are divisions of a shared history. Adjacent weeks share almost all their daily returns. Each findings document includes two internally disjoint chains and separate counts using only the first observation per quarter or per uninterrupted price state. Those last two groups can still overlap.

## Reproduction

Run from the repository root with a complete checkout. The filing ledgers describe raw downloads and reconstruction. The original market responses live in the ignored price cache. Their fingerprints below identify this run. A refreshed feed can revise old prices or corporate actions. The EA adapter records the URLs and hashes of its three inputs in the generated metadata.

```sh
scratch=$(mktemp -d)
python3 retro/tools/test_extended_scorecard.py
python3 retro/generators/ttwo/recognition.py --check
for ticker in TTWO TMUS VZ T DTEGY EA
do
    python3 retro/tools/extended_review.py "$ticker" audit
    python3 retro/tools/extended_review.py "$ticker" replay --cache retro/.cache
    python3 retro/tools/extended_review.py "$ticker" sensitivity --cache retro/.cache --details > "$scratch/$ticker.json"
    python3 retro/tools/forward_refs.py "$ticker"
    python3 retro/tools/leak_scan.py "$ticker" --show 10000
    python3 retro/tools/extended_labels.py "$ticker" --cache retro/.cache
    python3 retro/tools/extended_findings.py "$ticker" --check
    python3 retro/tools/extended_scorecard.py "$ticker" "$scratch/$ticker.json" --check
done
```

The audit and findings checks can also run without price files. Run the recognition test and the final three checks inside the loop only after the models have been frozen. The detailed sensitivity file goes to a temporary directory. The text scanners can return a finding for a legitimate match. Inspect the dated source in each case.

| Cache | SHA-256 |
| --- | ---: |
| TTWO | 198862dde715d0e119ea6d351789a7a671f559d4922d26faa6ed243c87eef3f5 |
| TMUS | ff021f005ef0b828462848d2acd0a499f9d2007f11ddc49a539dc489e9fe9332 |
| VZ | 61710c1266455d06f1d583a5c87bbef3402c1156fca2420295cc35778a3c5951 |
| T | 761803e83b290c04908ff6c8d5afdc183480dc2f4750a2bac1284f00e36d1af5 |
| DTEGY | b5610f682028d80f105f85f9c98f208d080c2fea3cded994cb07d19721ada4bc |
| EA | ed74f9e7c2780aee884f1a2c6362bbf41c5b973d505460b451b2e4014b555734 |
| S&P 500 | 0ac95630cadfa9486d7f7f1ab7064c3675492099c7cc1f698a7dacf2201e8576 |
| SPY | ff5dcdef4923d476b292c992950c6efe2f47ce209922c6fe51dcdf7ca95fc800 |

These fingerprints are from the Codex run. The Claude review of 2026-12-21 refreshed the caches for TTWO, TMUS, VZ, T, DTEGY, the S&P 500 and SPY, so the local files no longer match them. With the refreshed files, replays rebuilt every unchanged model byte for byte, and the TMUS diagnostics came out byte-identical. The TTWO and VZ diagnostics were regenerated from the refreshed files.
