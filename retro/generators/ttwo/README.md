# Take-Two source ledger

A release can lift bookings well before the corresponding revenue appears in earnings. An acquisition can increase both revenue and dilution. A loss can leave the company without a useful multiple for years. These three problems matter together for Take-Two. Each weekly snapshot identifies the earnings basis used, the next-quarter comparison, and the annual vintage controlling the history.

The [builder](../../build_ttwo.py) and [r2 template](../../templates/ttwo_engine.py.tmpl) use the [fact sheet](../../facts/TTWO.json), the shared calendar of [themes](../../taxonomy_eras.json) and daily market data. The 989 weeks run from January 4, 2008 through December 11, 2026. No week is dropped for a loss. The [filing manifest](filings.csv) lists 311 accessions under CIK 946581, including 186 used directly in the fact sheet. A blank source column identifies a file screened during preparation. The SHA-256 covers the downloaded file at the recorded URL. One June 2008 10-Q uses its primary HTML because EDGAR returned 404 for the complete submission.

## Reproduction

Use the repository root and a scratch directory outside the checkout. The market cache must include TTWO trading dates for publication timing and TTWO and ^GSPC daily quotes for valuation. Preserve the same market-data vintage for byte comparisons. The generator and checker need only Python's standard library. The download script respects the shared EDGAR user-agent rule, reuses cached files and verifies the hashes, accession dates and available local acceptance headers.

```sh
scratch=$(mktemp -d)
python3 -I retro/tools/edgar.py --sleep .86 index 946581 "$scratch"
python3 -I retro/generators/ttwo/download.py "$scratch"
python3 -I retro/generators/ttwo/prepare.py "$scratch"
python3 -I retro/generators/ttwo/gen_ttwo.py "$scratch" "$scratch/TTWO.json"
cmp "$scratch/TTWO.json" retro/facts/TTWO.json
python3 -I retro/tools/verbatim.py "$scratch/checklist.json"
python3 retro/tools/forward_refs.py TTWO
```

[prepare.py](prepare.py) converts primary filings and financial exhibits into numbered rows, preserving the early plain-text statements. The [generator](gen_ttwo.py) writes the checked-in ledger if the optional second argument is omitted. Each source points to the specific statement or exhibit. The evidence dictionary preserves its original row numbers, with excerpts from the same row grouped together. The checklist verifies 2,394 strings on 2,371 rows. It includes the revenue, expense, EPS and geographic rows, the outlook, and excerpts supporting title risks, cash, adjustments and changes in basis.

Rebuild each period separately. The closing day of the last week can be truncated at the specified cutoff. Within an earnings week take the first trading day strictly after the effective publication day if one exists that week. Otherwise take the week's last trading day. The five date counts are 105, 209, 208, 209 and 258.

```sh
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2008-01-01 2009-12-31
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2010-01-04 2013-12-31
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2014-01-06 2017-12-29
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2018-01-01 2021-12-31
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2022-01-03 2026-12-11
python3 -I retro/generators/ttwo/verify.py "$scratch/TTWO"
```

[verify.py](verify.py) can also run without an argument against staging. It reads only model input literals. It reconciles the filing manifest, annual and quarterly statements, all 989 weekly EPS and revenue histories, the dated 10-Q changes, outlook basis, recurring spending amendment and theme watch. The shared review exercises prices and time truncation separately.

## Publication and revisions

The 78 earnings disclosures start with Q3 and Q4 FY2007. The first provides the prior quarter for the opening week. The 81 outlook records include four changes outside an earnings release. The 27 annual vintages include seven Q4 results available before the annual filing. The 20 annual profiles include the transition filing. Another 27 notices cover selected transactions, release dates, fiscal and accounting changes. The model uses the latest event of each kind since the annual vintage and retains the calendar change. This is a filing record, so a press report, a studio announcement or an analyst call can move the stock before a filing enters the ledger.

Use Eastern acceptance time. The shared rule credits an acceptance at or after 4 p.m. to the next trading session. Date-only records precede the opening. The quoted period end and the time when the filing became usable are separate. The model never reads a later year's release for an earlier current-quarter comparison.

- The September 2008 release lacked full tables. The September 5 10-Q supplies them. The December 2009 release uses the December 18 8-K/A tables. Both supplements were available on the effective release date. The 2014, 2015 and 2017 10-Q amendments concern exhibits.
- The [May 2017 amendment](https://www.sec.gov/Archives/edgar/data/946581/000110465917034639/a17-14088_1ex99d1.htm) changes recurrent spending from 26% to 24% of Q4 revenue and adds tables. Its after-close acceptance makes the correction effective May 24, a day after the original release.
- The 58 interim reports were compared with both columns of the corresponding quarterly release for every modeled statement line. The ledger records each filing date and only the differences. For example, the [Q1 FY2021 release](https://www.sec.gov/Archives/edgar/data/946581/000110465920089634/tm2026335d1_ex99-1.htm) transposed marketing and general administration for the prior period. The [10-Q](https://www.sec.gov/Archives/edgar/data/946581/000162828020011493/ttwo-20200630.htm), available at the same August 4 close, puts marketing at $91.821m. Current marketing of $84.779m fell 7.7% while revenue grew 53.8%. The resulting gap is −61.5 points.
- The diluted common share count in the GAAP EPS table takes precedence over a total including participating awards. For example, Q3 FY2014 uses 111.812m diluted common shares against a 125.042m release total. The 13.230m difference is participating shares. For a loss the basic and diluted count often coincide. EPS itself comes from the issuer's diluted line. Convertible interest and participating allocations can make net income divided by shares a poor substitute.
- Quarterly sales and net income sum to the corresponding twelve-month results for all 18 complete sets including October 2010. The archive keeps the original releases and the comparative amounts reported later. Differences between quarterly sums and annual figures above $0.11m are FY2008 operating income −$0.757m, FY2023 R&D −$1.2m, and FY2024 marketing +$1.7m and R&D +$8.0m. The FY2008 annual report discusses the foreign exchange reclassification. The later annual reports refer to immaterial reclassifications. No specific cause is assumed for every difference.

## October to March

The October 2010 change of calendar creates an overlap. Take-Two still issued three- and twelve-month results through October 31. The December 17 snapshot can use the October quarter against the prior October quarter. The twelve-month $1,159.017m of sales and $0.58 of EPS would double-count months of the new annual series, so they do not extend fiscal history.

The [10-KT](https://www.sec.gov/Archives/edgar/data/946581/000104746910010503/a2201436z10-kt.htm) available December 20 reports a five-month transition to March 31, 2010 with $359.231m of revenue and a $0.34 continuing loss per share. It also recasts prior years after the sale of Jack of All Games. FY2008 EPS changes from $1.28 to $1.22. The stub supplies no annual valuation observation. The [May 2011 release](https://www.sec.gov/Archives/edgar/data/946581/000110465911031132/a11-12843_1ex99d1.htm) supplies a twelve-month March 2010 comparison of $762.941m and a $1.39 continuing loss. It enters revenue and share history only from that publication. FY2011 has $1,136.876m and positive EPS of $0.62.

The February 2011 release covers the quarter ending December 31. It overlaps the preceding October quarter, so sequential growth is unavailable. The December and February guides lack matching published quarter bases in this ledger. The two outlooks therefore use the latest reported year-on-year quarterly revenue growth for 23 weeks. The first two FY2012 comparisons then use the quarterly data from the FY2011 10-K.

## Revenue, expenses and scenario inputs

The five data signals use reported sales growth, gross margin change, marketing growth less sales growth, R&D growth less sales growth and operating margin change. Marketing and development intensity capture spending ahead of launches. This can penalize a successful development cycle while the product is still unreleased. The gross and operating margins can also reflect overlapping pressures. The weights and selection are judgments made with knowledge of the issuer's longer history.

Rule T uses FY1998–2007 annual changes from FY1997–2007 amounts available by December 20, 2007. The early statements cover several reporting conventions, including restated historical figures. The 10-Ks published in 2000, 2002, 2004 and twice in 2007 provide the observations. Historical annual inputs set a single set of thresholds. The latest quarter supplies the value scored. Lower gaps are better. The BEAR trigger extends the worst observation by its distance from the median. Whole points and 10-basis-point increments round the bands.

| Signal | Weight | BEAR | BASE | BULL | XBULL |
|---|---:|---:|---:|---:|---:|
| Net revenue growth, % | 20% | −49 | −14 | 22 | 99 |
| Gross margin change, bp | 20% | −3,110 | −1,410 | 300 | 770 |
| Marketing growth gap, pp | 15% | 63 | 33 | 3 | −16 |
| Research growth gap, pp | 15% | 292 | 152 | 13 | −107 |
| Operating margin change, bp | 15% | −4,320 | −2,120 | 80 | 700 |
| Theme score, held at 2 | 15% | 1 | 2 | 3 | 4 |

For the outlook, divide the next-quarter dollar endpoints by the prior comparable release. Use GAAP guidance in 770 weeks. The other 196 weeks with a measurable guide use 15 deferral-adjusted revenue outlooks starting in October 2012. Use prior adjusted revenue where already published. The first three use prior reported revenue. The issuer discontinued this presentation in August 2016. From then on report bookings or the separately labeled operational metric alongside GAAP figures. The mix of recurrent spending uses the issuer's definition at each date, including advertising after Zynga. Topic 606 took effect April 1, 2018 on a modified retrospective basis.

| Effective change | Treatment |
|---|---|
| 2009-07-14 | BioShock 2 moved. Revise Q3 to $120–130m and FY2009 to $960–1,000m. |
| 2009-12-04 | Use $325–350m for preliminary Q4 and $950–975m for FY2009 pending full results. |
| 2009-12-22 | Remove distribution from guidance. Q1 FY2010 falls to $90–140m and the year to $710–910m. Prior-year releases still include distribution. |
| 2012-01-17 | Max Payne 3 moved. Subtract the announced $210–230m annual impact from $1,000–1,100m to give a derived $770–890m bridge. Retain the last quarter guide. |

The May 2022 guide was standalone. The company reported the Zynga close in a filing effective May 26. The [first combined print](https://www.sec.gov/Archives/edgar/data/946581/000162828022021573/ttwo1q23earningsrelease.htm) on August 9 includes only 39 days of Zynga and changes annual GAAP EPS guidance from $1.90–2.15 to a $2.50–2.75 loss. The comparison remains distorted for a year. No pro forma earnings enter earlier periods. A provisional transaction, including EA's $26 offer reduced to $25.74 in 2008 or Codemasters in 2020, stays outside standalone scenarios.

Launch notices affect the narrative as filed. The [November 2026 sell-through disclosure](https://www.sec.gov/Archives/edgar/data/946581/000162828026075217/exhibit9918k.htm) enters on November 20. A retail launch estimate does not replace publisher revenue guidance. The bridge splits the full-year midpoint by the latest quarter's geography. Early releases supply rounded geographic percentages. The bridge EPS check retains the last full-year GAAP net margin through losses. The issuer does not explicitly target operating margin in these outlooks. The main margin step is zero.

## Interpreting the weekly checks

The release comparison divides the quarter’s midpoint by the full-year midpoint on the same revenue basis. The remaining three quarters include any already reported results. Annual growth uses consecutive fiscal years on GAAP revenue, excluding the distribution sale and calendar break. A deal can still make year-over-year growth unrepresentative. The difference between the quarterly and annual growth rates measures the risk of projecting a launch quarter into both forecast years.

Recurrent revenue is approximate because the issuer rounds the percentage. Multiply the current quarter’s GAAP revenue by that share. For annual Grand Theft Auto exposure `s` expressed as a fraction of sales, a 1% shortfall requires growth of `s / (1 − s)` percent elsewhere to offset it. This uses the mix in the latest available annual filing. No percentage is imputed for the two filings that supply only narrative evidence.

When earnings roll forward from an earlier profitable year, multiply that EPS by the current diluted share count and divide by midpoint sales to see the net margin it requires. A negative BULL bridge gets a similar test with BULL EPS, projected shares and BULL revenue. Both are approximations, especially on deferral-adjusted sales. Adding back goodwill impairment alone measures the remaining operating loss before interest and tax. It leaves the reported net margin and the P/E history intact.

If BASE falls below BEAR, the report also measures downside to the lowest price against the original BULL upside. The usual tier cutoffs apply to this second ratio. A rounded zero leaves no usable add level. These display checks leave r2 scores, classifications and scenario prices unchanged.

The separate [recognition test](recognition.py) checks, in hindsight, whether bookings, revenue or management’s outlook better anticipated the next release. Run `python3 -I retro/generators/ttwo/recognition.py --check` from the repository root to verify the [published results](../../../staging/retrospective/TTWO/FINDINGS.md#did-bookings-anticipate-next-quarters-revenue). Add `--details` to print each pair. The builder never imports this test.

## P/E, durability and checks

The April 2005 3-for-2 split precedes every snapshot. Restated figures and Yahoo history share the same basis. FY2001 had a loss, so the first positive EPS observation here is FY2002. The 2008 [rights redemption](https://www.sec.gov/Archives/edgar/data/946581/000110465908059700/a08-23903_18k.htm) paid $0.0001 per right. The vendor shows $0.001. No regular annual cash dividend enters valuation. A vendor cash event in a separate total-return calculation can therefore differ from the contractual amount.

Use positive GAAP diluted EPS from continuing operations where separately stated. Omit FY2006–07, FY2009–10, FY2012–13, FY2015–16 and FY2023–26 when present in the rolling history. Retain their full-year revenue and shares. Positive endpoints can still define a two-year run across a loss. The company's adjusted earnings remove recurring share compensation and can also change the timing of recognition. They cannot isolate unusual charges. For example, FY2016 included $71.285m of reorganization charges. The FY2018 transition tax of $18.1m and FY2019 $107.1m valuation allowance benefit do not meet the r2 exclusion tests. FY2024 and FY2025 included goodwill impairment of $2,342.1m and $3,545.2m.

For the guided fiscal year and any gap to the full-year release, use the positive GAAP guide midpoint if available, else the last positive actual. This leaves FY2005 at $0.50 in the opening weeks and FY2022 at $3.58 for an extended period after the acquisition. From May 22, 2026 a $0.55–0.75 FY2027 outlook replaces that anchor. A low denominator can inflate the multiple. The mechanical two-year extrapolation of one quarter's release schedule can also send BASE below BEAR or well above historical annual growth.

The issuer's [FY2007 filing](https://www.sec.gov/Archives/edgar/data/946581/000104746907010213/a2181758z10-k.htm) identifies an industry cycle and dependence on hit releases. This study follows the AMD convention for industry language. DURABLE, risk 2, reflects the ability to reuse franchises. It allows substantial business volatility. Grand Theft Auto exposure rises from 13.1% of sales in FY2007 to 68.9% in FY2014 and falls to 12.4% in [FY2026](https://www.sec.gov/Archives/edgar/data/946581/000162828026037434/ttwo-20260331.htm). The annual filing supplies a new concentration or product-mix quote and cash observation. Franchise and liquidity scores stay at +0.4 and +0.3 by house convention. They cannot measure the quality of a new title or net leverage after a deal. GENAI moves to watch with the FY2024 competitive-risk disclosure. The filing alone establishes neither displacement of paid games nor market repricing.

The [sensitivity helper](sensitivity.py) changes one numerical assumption at a time for the shared review. A five-year P/E and a last-positive-actual anchor each recompute the P/E distribution, current percentile and annual lows. Two separate tests repeat latest reported growth or use matching full-year revenue growth. The latter skips the distribution sale, calendar break and missing adjusted comparatives. The final test infers a margin from midpoint costs and expenses only if both it and the preceding operating margin are positive. Range endpoints need not occur together. Each stress holds the descriptive record fixed.
