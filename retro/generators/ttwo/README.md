# Take-Two source ledger

Three things make Take-Two hard to model. A launch can lift bookings well before the revenue reaches earnings. An acquisition adds revenue and new shares at the same time. A loss can leave the company without a usable P/E for years. Each weekly report therefore names the earnings basis it uses, the next-quarter comparison and the annual filing behind its history.

The [builder](../../build_ttwo.py) and the [r4 template](../../templates/ttwo_engine.py.tmpl) read the [fact sheet](../../facts/TTWO.json), the shared [theme calendar](../../taxonomy_eras.json) and daily market data. The 989 eligible weeks run from January 4, 2008 to December 11, 2026. No week is dropped for a loss alone. [Method r4](../../README.md#method-r4-frozen-2026-12-21-a-two-year-cap-on-the-eps-anchors-age) (2026-12-21) drops the 241 whose EPS anchor is over two fiscal years old, so 748 are staged, from December 19, 2008. The [filing manifest](filings.csv) lists 311 accessions under CIK 946581. The fact sheet uses 188 of them directly; a blank source column marks a file that was only screened. Each SHA-256 covers the file downloaded from the recorded URL. One June 2008 10-Q uses its primary HTML, because EDGAR returned 404 for the complete submission.

## Reproduction

Work from the repository root with a scratch directory outside the checkout. The market cache needs TTWO trading dates (for publication timing) and TTWO and ^GSPC daily quotes (for valuation). Keep the same market-data vintage for byte comparisons. The generator and the checker use only Python's standard library. The download script follows the shared EDGAR user-agent rule, reuses cached files and checks hashes, accession dates and the acceptance headers it can see.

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

[prepare.py](prepare.py) turns primary filings and financial exhibits into numbered rows and keeps the early plain-text statements as they are. The [generator](gen_ttwo.py) writes the checked-in ledger when the second argument is left out. Each source points to one statement or exhibit. The evidence keeps the original row numbers. The checklist verifies 2,404 strings on 2,381 rows: revenue, expense, EPS and geography rows, the outlooks, and the excerpts behind title risks, cash, adjustments and changes in basis.

Rebuild each period separately. The last week can be cut at the given end date. In an earnings week, take the first trading day strictly after the effective publication day if there is one that week; otherwise take the week's last trading day. The five periods hold 105, 209, 208, 209 and 258 dates.

```sh
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2008-01-01 2009-12-31
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2010-01-04 2013-12-31
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2014-01-06 2017-12-29
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2018-01-01 2021-12-31
python3 retro/build_ttwo.py --out "$scratch/TTWO" --weekly 2022-01-03 2026-12-11
python3 -I retro/generators/ttwo/verify.py "$scratch/TTWO"
```

Without `--out` the builder writes to `staging/retrospective/TTWO`; without dates or `--weekly` it builds nothing. [verify.py](verify.py) also runs without an argument against staging. It reads only the model input literals. It reconciles the filing manifest, the annual and quarterly statements, all 989 weekly EPS and revenue histories, the dated 10-Q changes, the outlook basis, the December 2009 and Max Payne 3 records, the recurrent-spending amendment, the Rule T sources and thresholds, and the empty theme watch. The shared review checks prices and time truncation separately.

## Publication and revisions

The 78 earnings disclosures start with Q3 and Q4 FY2007; the first gives the prior quarter for the opening week. The 81 outlook records include four changes made outside an earnings release. There are 27 annual vintages, seven of them Q4 results that came out before the annual filing, and 20 annual profiles, including the transition filing. Another 27 notices cover selected deals, release dates, and fiscal and accounting changes. The model uses the latest event of each kind since the annual vintage and keeps the calendar change. This is a filing record: a press report, a studio announcement or an analyst call can move the stock before a filing enters the ledger.

Times are Eastern acceptance times. Under the shared rule, an acceptance at or after 4 p.m. counts from the next trading session, and a date-only record counts from the open. The period a filing covers and the time it became usable are kept apart. The model never uses a later year's release for an earlier quarter's comparison.

- The September 2008 release had no full tables; the September 5 10-Q supplies them. The December 2009 release uses the tables in the December 18 8-K/A. Both supplements were available on the release's effective date. The 2014, 2015 and 2017 10-Q amendments only concern exhibits.
- The [May 2017 amendment](https://www.sec.gov/Archives/edgar/data/946581/000110465917034639/a17-14088_1ex99d1.htm) changes recurrent spending from 26% to 24% of Q4 revenue and adds tables. It was accepted after the close, so the correction counts from May 24, a day after the original release.
- Each of the 58 interim reports was compared with both columns of its quarterly release, line by line. The ledger records each filing date and only the differences. For example, the [Q1 FY2021 release](https://www.sec.gov/Archives/edgar/data/946581/000110465920089634/tm2026335d1_ex99-1.htm) swapped marketing and general administration for the prior period. The [10-Q](https://www.sec.gov/Archives/edgar/data/946581/000162828020011493/ttwo-20200630.htm), available at the same August 4 close, puts prior marketing at $91.821m. Current marketing of $84.779m fell 7.7% while revenue grew 53.8%, a gap of −61.5 points.
- The diluted common share count in the GAAP EPS table is used, not a total that includes participating awards. For example, Q3 FY2014 uses 111.812m diluted common shares, not the 125.042m release total; the 13.230m difference is participating shares. In a loss the basic and diluted counts often match. EPS itself is the issuer's diluted line, because convertible interest and participating allocations make net income divided by shares a poor substitute.
- Quarterly sales and net income add up to the twelve-month results for all 18 complete sets, including October 2010. The archive keeps the original releases and the comparatives reported later. The differences between quarterly sums and annual figures above $0.11m are FY2008 operating income −$0.757m, FY2023 R&D −$1.2m, and FY2024 marketing +$1.7m and R&D +$8.0m. The FY2008 annual report explains a foreign exchange reclassification; later reports refer to immaterial reclassifications. No cause is assumed for the rest.

## October to March

The October 2010 change of fiscal year creates an overlap. Take-Two still issued three- and twelve-month results to October 31. The December 17 report can compare the October quarter with the prior October quarter. The twelve-month figures ($1,159.017m of sales and $0.58 of EPS) would double-count months of the new annual series, so they do not extend the fiscal history.

The [10-KT](https://www.sec.gov/Archives/edgar/data/946581/000104746910010503/a2201436z10-kt.htm), available December 20, reports a five-month transition period to March 31, 2010 with $359.231m of revenue and a $0.34 continuing loss per share. It also recasts earlier years after the sale of Jack of All Games; FY2008 EPS changes from $1.28 to $1.22. The stub period adds no annual valuation point. The [May 2011 release](https://www.sec.gov/Archives/edgar/data/946581/000110465911031132/a11-12843_1ex99d1.htm) gives a twelve-month March 2010 comparison of $762.941m and a $1.39 continuing loss. It enters revenue and share history only from that date. FY2011 has $1,136.876m of revenue and EPS of $0.62.

The February 2011 release covers the quarter to December 31, which overlaps the October quarter, so no sequential growth is shown. The December and February guides have no matching published quarter in this ledger, so for 23 weeks the outlook uses the latest reported year-on-year quarterly growth instead. The first two FY2012 comparisons then use the quarterly data in the FY2011 10-K.

## Revenue, expenses and scenario inputs

The five data signals are reported sales growth, gross margin change, marketing growth less sales growth, R&D growth less sales growth, and operating margin change. Marketing and development spending capture investment ahead of launches, so a successful development cycle can score badly before the game ships. The gross and operating margins can reflect the same pressure twice. The weights and the choice of signals are judgements made with knowledge of the issuer's longer history (see the list below).

Rule T sets fixed thresholds from the FY1998–2007 annual changes in filings available by December 20, 2007. Each change comes from the latest filing that reports both years in full (the AAPL and LOW rule): the 10-Ks of January 2000, January 2001, February 2002, December 2002, February 2004, March 2007 (the FY2006 report with restated FY2002–03) and December 2007. The latest quarter supplies the value scored. Lower gaps are better. XBULL is the best change, BULL the median, BASE the worst, and BEAR extends the worst by its distance from the median. Bands round to whole points and 10 basis points.

| Signal | Weight | BEAR | BASE | BULL | XBULL |
|---|---:|---:|---:|---:|---:|
| Net revenue growth, % | 20% | −49 | −14 | 21 | 99 |
| Gross margin change, bp | 20% | −3,110 | −1,410 | 300 | 770 |
| Marketing growth gap, pp | 15% | 63 | 33 | 3 | −29 |
| Research growth gap, pp | 15% | 298 | 152 | 5 | −107 |
| Operating margin change, bp | 15% | −4,320 | −2,120 | 80 | 920 |
| Theme score, held at 2 | 15% | 1 | 2 | 3 | 4 |

For the outlook, method r3 (2026-12-21) divides the full-year range by the latest full year on the same measure on 936 of the 989 weeks. Where no such year precedes the guided year, as at the calendar change, the FY2013 non-GAAP outlooks and the Max Payne 3 notice (53 weeks), it falls back to r2 and divides the next-quarter dollar range by the prior comparable quarter. Method r4 keeps that rule; of its 748 weeks, 718 use the full-year range and 30 fall back. The figures in the rest of this paragraph count weeks with a usable guide, over all 989. GAAP guidance is used in 770 weeks. The other 196 weeks with a usable guide use 15 deferral-adjusted (non-GAAP) revenue outlooks starting in October 2012, against prior adjusted revenue where it was already published; the first three use prior reported revenue. The issuer dropped that presentation in August 2016. From then on the reports show bookings or the separately labelled operating metric next to the GAAP figures. The recurrent-spending share follows the issuer's definition at each date, including advertising after Zynga. Topic 606 took effect on April 1, 2018 on a modified retrospective basis.

| Effective change | Treatment |
|---|---|
| 2009-07-14 | BioShock 2 moved. Q3 revised to $120–130m and FY2009 to $960–1,000m. |
| 2009-12-04 | Preliminary Q4 of $325–350m and FY2009 of $950–975m are used until full results. |
| 2009-12-22 | The sale of the distribution business removes it from the guidance: Q1 FY2010 $90–140m and FY2010 $710–910m without distribution. The year-ago quarter includes distribution, so BASE keeps the December 17 range on the same perimeter ($210–260m and $1.0–1.2B), which the same table reprints. Both ranges appear in the report. |
| 2012-01-17 | Max Payne 3 moved to May 2012. The company expects a $210–230m cut to FY2012 revenue and gave no new full-year range. The report quotes the cut; no new range is derived. The quarter guide is unchanged. |

The May 2022 guide was for Take-Two alone. The Zynga close entered through a filing effective May 26. The [first combined print](https://www.sec.gov/Archives/edgar/data/946581/000162828022021573/ttwo1q23earningsrelease.htm) on August 9 includes only 39 days of Zynga and changes the annual GAAP EPS guide from $1.90–2.15 to a $2.50–2.75 loss. Year-on-year comparisons stay distorted for a year. No pro forma earnings enter earlier periods. A deal that was not completed, such as EA's $26 offer (reduced to $25.74) in 2008 or Codemasters in 2020, stays out of the standalone scenarios.

Launch notices enter the narrative as filed. The [November 2026 sell-through disclosure](https://www.sec.gov/Archives/edgar/data/946581/000162828026075217/exhibit9918k.htm) enters on November 20. A retail sell-through figure does not replace the publisher's revenue guidance. The bridge splits the full-year midpoint by the latest quarter's geography; early releases give rounded geographic percentages. The bridge EPS check keeps the last full-year GAAP net margin, including losses. The issuer does not guide operating margin, so the main margin step is zero.

## Interpreting the weekly checks

The release comparison divides the quarter's midpoint by the full-year midpoint on the same revenue basis. The remaining three quarters include any results already reported. Annual growth uses consecutive fiscal years of GAAP revenue and skips the distribution sale and the calendar break. A deal can still make year-on-year growth misleading. The gap between quarterly and annual growth shows the risk of carrying one launch quarter into both forecast years. When a notice cuts the year without a new range (Max Payne 3), the quarter's share of the plan is not computed.

Recurrent revenue is approximate because the issuer rounds the percentage: multiply the quarter's GAAP revenue by that share. If Grand Theft Auto is a share `s` of annual sales, a 1% drop in its sales needs growth of `s / (1 − s)` percent elsewhere to offset it. This uses the mix in the latest annual filing. No share is made up for the two filings that give only narrative evidence.

When earnings roll forward from an earlier profitable year, multiply that EPS by the current diluted share count and divide by midpoint sales to see the net margin it needs. A negative BULL bridge gets the same test with BULL EPS, projected shares and BULL revenue. Both are rough, especially on deferral-adjusted sales. Adding back goodwill impairment alone shows the operating loss that remains before interest and tax; the reported net margin and the P/E history are left as they are.

If BASE falls below BEAR, the report also measures downside to the lower price against the original BULL upside, with the usual tier cutoffs. A BASE rounded to zero leaves no usable add level. These display checks do not change r2 scores, classes or scenario prices.

The separate [recognition test](recognition.py) checks, in hindsight, whether bookings, revenue or management's outlook better anticipated the next release. It reads outcome files and was not run in the Claude review. Run `python3 -I retro/generators/ttwo/recognition.py --check` from the repository root to check the [published results](../../../staging/retrospective/TTWO/FINDINGS.md#did-bookings-anticipate-next-quarters-revenue); add `--details` to print each pair. The builder never imports it.

## P/E, durability and checks

The April 2005 3-for-2 split comes before every report, and restated figures and Yahoo history share its basis. FY2001 was a loss, so the first positive EPS here is FY2002. The 2008 [rights redemption](https://www.sec.gov/Archives/edgar/data/946581/000110465908059700/a08-23903_18k.htm) paid $0.0001 per right; the vendor shows $0.001. Take-Two pays no regular dividend, so none enters valuation, and the reports say so. A vendor cash event in a separate total-return calculation can therefore differ from the contractual amount.

P/E uses positive GAAP diluted EPS from continuing operations where stated separately. FY2006–07, FY2009–10, FY2012–13, FY2015–16 and FY2023–26 are left out when they fall in the rolling history; their revenue and shares stay. Positive endpoints can still define a two-year run across a loss. The company's adjusted earnings remove recurring share compensation and can shift the timing of revenue, so they cannot isolate unusual charges. For example, FY2016 had $71.285m of reorganization charges. The FY2018 transition tax of $18.1m and the FY2019 $107.1m valuation allowance benefit do not meet the r2 exclusion tests. FY2024 and FY2025 include goodwill impairments of $2,342.1m and $3,545.2m.

For the guided year and any gap before the full-year release, the anchor is the positive GAAP guide midpoint if there is one, otherwise the last positive actual. This leaves FY2005 at $0.50 in the opening weeks and FY2022 at $3.58 for a long time after the acquisition. From May 22, 2026 a $0.55–0.75 FY2027 guide replaces that anchor. A small anchor can inflate the multiple. Carrying one quarter's launch schedule forward for two years can also push BASE below BEAR or far above historical annual growth (see the list below).

The [FY2007 10-K](https://www.sec.gov/Archives/edgar/data/946581/000104746907010213/a2181758z10-k.htm) describes an industry cycle and dependence on hit titles. Following the AMD convention for industry language, Take-Two is DURABLE with risk 2: it can reuse its franchises, though the business is volatile. Grand Theft Auto rises from 13.1% of sales in FY2007 to 68.9% in FY2014 and falls to 12.4% in [FY2026](https://www.sec.gov/Archives/edgar/data/946581/000162828026037434/ttwo-20260331.htm). Each annual filing supplies a new concentration quote and cash figure. The franchise and liquidity scores stay at +0.4 and +0.3 by house convention; they cannot measure a new title's quality or net debt after a deal. The balance row shows cash only, because the ledger does not record debt.

No theme is on watch. From the FY2024 10-K the profile note quotes the company's AI risk factor, but GENAI stays off watch: its taxonomy scope covers software seats, IT services and BPO hours, professional information, search, education content and mobility, not game publishing. AVGO set the same precedent. The builder stops if any other theme becomes live for TTWO without a review.

The [sensitivity helper](sensitivity.py) changes one numerical assumption at a time for the shared review. A five-year P/E and a last-positive-actual anchor each recompute the P/E distribution, the current percentile and the annual lows. Two tests replace the quarter guide: one repeats the latest reported growth, the other uses matching full-year revenue growth. The full-year test skips the distribution sale, the calendar break, missing adjusted comparatives and a notice that cuts the year without a new range. The last test infers a margin from midpoint costs and expenses only if both it and the prior operating margin are positive. Range endpoints need not occur together. Each test keeps the descriptive record fixed.

## Judgement calls that could carry hindsight

The builder follows r2 and its precedents, but the choices below were made by people who knew Take-Two's later history. None was tuned on outcomes in the Claude review; each could still carry hindsight. Counts are for the current 989 reports unless noted.

1. **BASE from the next-quarter guide.** r2 makes the next-quarter dollar guide the primary growth input (the AAPL reading) and uses the full-year guide only when no quarter guide exists. For a publisher whose quarters swing on launch dates, one quarter's year-on-year change is noisy. BASE EPS growth is beyond ±50% a year on 261 dates, above +25% on 271 and below −10% on 381. The BASE price is below BEAR on 78 dates and rounds to zero on 12 (from 2014-08-07). The growth factor is at its ±0.5 limit on 892 dates. Example: on 2020-06-05 the Q1 FY2021 guide gives +44.9% a year, while the same release guides FY2021 revenue 13.2% lower. **Owner proposal (new method version, full re-run):** "When the same release guides full-year revenue on the same basis as the latest annual revenue, BASE growth and the growth factor use the full-year midpoint divided by last fiscal-year revenue, less one. The next-quarter guide applies only when no such full-year guide exists." This promotes r2's own fallback and needs no per-date judgement. In the phase-1 audit (before the Rule T fix) it moved 144 price states and 153 tiers, cut BASE beyond ±50% from 271 to 128 dates, BASE below BEAR from 78 to 40 and infinite Ratio B from 176 to 157. The shared sensitivity "Full-year revenue growth" now moves 159 states and 153 tiers. **Implemented as [method r3](../../README.md#method-r3-frozen-2026-12-21-the-full-year-revenue-guide-for-base) on 2026-12-21.** The owner approved it, and every date was rebuilt. Against r2 it changes the metrics on 936 dates, with 159 price states and 153 tiers. BASE below BEAR falls from 78 to 40, and no BASE rounds to zero. The figures above describe the r2 series. The one difference from the proposal is the 2010 outlooks. They are compared with FY2009 as published, as r2 compares the quarter, and from March 2010 a note says that the outlook excludes distribution. The sensitivity is now "Quarter revenue guide (r2)".
2. **Old or small EPS anchors.** Five of the last eight fiscal years are GAAP losses, so the last positive year carries forward. The anchor is a past year on 645 dates (up to four years old): FY2005 $0.50, FY2008, FY2011 $0.62, FY2014 $3.20 and FY2022 $3.58. Small GAAP guides also serve as anchors (FY2018 $0.675, FY2027 $0.65). FY2014, the Grand Theft Auto V year, puts the 2013–14 P/E lows at 4.4x and 5.2x, so the BEAR multiple (10th percentile) is 5–6x on 476 dates and BEAR downside exceeds 70% on 716. Ratio B is infinite on 176 dates. This is faithful r2 (latest-year rule, loss exclusion, ten-year own P/E window, as in AVGO, XOM and AAPL loss years). Owner options: show the anchor's age in the headline; cap the anchor's age (for example two years) with no valuation call beyond it; or give no valuation class when the anchor is below a quarter of the ten-year median EPS. Any cap should apply to all tickers. The sensitivities "Last positive actual EPS" (165 states) and "Five-year P/E" (203 states) show how much the classes depend on these choices.
3. **Non-GAAP revenue guides.** 196 dates use deferral-adjusted guides against bases on the same adjusted basis (the AAPL reading of a guide on another recognition basis). Using reported GAAP growth instead moved 52 states and 52 tiers in the phase-1 audit without making BASE less extreme.
4. **2010 guides on a continuing perimeter.** From 2010-03-05 to 2010-12-10 (41 dates) the FY2010 guides exclude the sold distribution business, while the year-ago quarters in the releases still include it. The ledger keeps the consolidated year-ago base, as the notes say. A continuing-operations base would need segment figures from the 10-Qs; the owner should decide whether to add them or fall back to reported growth.
5. **Preliminary Q4 FY2009 as a guide.** The 2009-12-04 preliminary estimate for a completed quarter is treated as an outlook for 2 dates (2009-12-04 and 2009-12-11).
6. **Signals and weights.** The five signals and their weights (20/20/15/15/15, theme 15), and the structural factor weights (franchise 20%, multiple 25%, growth 20%, balance 15%) and fixed scores (+0.4 and +0.3), apply to the whole series and were chosen with knowledge of the issuer.
7. **10-Q overrides.** Where a 10-Q corrects a release (Q1 FY2021 marketing; diluted common shares), the 10-Q wins from its own acceptance time. This rests on the filings, but the choice of which lines to reconcile was made later.
8. **Display text added after scoring.** Inputs froze at commit 2df74345f6 before the outcomes were scored at ff505b1f. Later commits (ba30c36a58, 5bc688e358, 130ed64f53) changed no facts and no classification but added display text to all 989 reports: the release-timing section, the P/E carry text, the lowest-price Ratio B check when BASE is below BEAR, and "No ADD level". The earlier README says this second review came after returns were seen. Each addition is a neutral display, but the owner may prefer to keep only those a pre-outcome rule justifies.
9. **The theme score is held at 2** on every date, and GENAI is kept off watch by its taxonomy scope (above).

## Changes in the Claude review (2026-12-21)

The six Codex-built tickers were reviewed against the Claude references (XOM, MSFT, AAPL, AVGO). Every change below rests on r2, the filings or a Claude precedent and was decided without outcomes. The reviewer did not open outcome files, FINDINGS, DIAGNOSTICS or the hindsight sections of the shared checks, and computed no returns. Disclosure: during the first audit pass the reviewer opened `staging/retrospective/TTWO/SERIES.md` and saw its first seven rows (January–February 2008), which include return columns, before being told the file is off limits. Nothing here uses them. All class and tier counts below compare the 989 reports with those before the review.

- **Rule T from one filing per change.** Several changes mixed vintages: FY1999 and FY2000 came from the FY2001 10-K, FY2001 from the FY2003 10-K, and FY2002 set a restated operating income against an unrestated FY2001. Each change now comes from the latest filing that reports both years (the AAPL and LOW rule). Two 10-Ks were added to the ledger (January 2001 and December 2002), with verbatim evidence. Thresholds that moved: sales BULL 22 → 21; marketing XBULL −16 → −29; R&D BEAR 292 → 298 and BULL 13 → 5; operating margin XBULL 700 → 920. Effect: 16 price states and classes change, no tiers. 2016-02-05 moves CHEAP → FAIR; 2016-02-12 to 2016-03-24 and 2016-04-08 to 2016-05-13 (13 dates) move CHEAP → RICH; 2016-04-01 and 2025-09-12 move FAIR → RICH. The proxy and adjusted composites change on 254 dates.
- **December 2009 perimeter.** The base for 2009-12-24 to 2010-02-26 (10 dates) includes distribution, so BASE now uses the December 17 range on the same perimeter ($210–260m, $1.0–1.2B) instead of the updated range without distribution. BASE growth on those dates moves from −58.8% to −12.1% a year. No class or tier changes.
- **Max Payne 3.** The derived $770–890m full-year range is gone; the record keeps the published $1,000–1,100m range and the stated $210–230m cut, and the report quotes the cut (AAPL: no figure derived from a published amount). Display only; the full-year sensitivity now skips this notice.
- **GENAI off watch.** GENAI was on watch from 2024-05-24 (134 dates) because of the 10-K's AI risk factor. Its taxonomy scope does not cover game publishers (AVGO precedent), so it is now off watch and the profile note says why. The sentence about competing titles made at lower cost is gone, and with no theme on watch the report shows no theme factor pair. No class or tier changes.
- **Report text.** Documents are named ("FY2020 10-K of 2020-05-26") instead of internal source IDs, which appeared on every report. The constant theme sentence is gone. The fiscal-transition note now appears only while the P/E window contains the transition (485 dates, to 2020-03-27) instead of to the end. The key trigger, the first catalyst and the franchise and capital rows now use each date's facts: the latest quarter's operating margin and spending gaps, the next release and its guide, the Grand Theft Auto share, full-year revenue, the recurrent share, diluted shares and cash. The balance row says it shows cash only. Dividend lines say the company has never paid one. A constant line about launch timing is gone. Money ranges read "$1.30–1.35B", losses read "net loss", and the quality note no longer ends in "..". A replay with the old Rule T confirmed these text changes alter no metric.
- **Not changed.** BASE, the EPS anchor, the non-GAAP basis and the 2010 base (items 1–4 above) are owner decisions. Debt is still not in the ledger. The existing second-review stress and sensitivity lines in the reports were left as they were.

## Method r4 (2026-12-21)

The owner capped the age of the EPS anchor at two fiscal years ([rule](../../README.md#method-r4-frozen-2026-12-21-a-two-year-cap-on-the-eps-anchors-age)). `build_ttwo.py` raises `anchor_cap.StaleAnchor` and writes nothing for a week whose anchor is older. The 241 dropped weeks are:

- 50 on FY2005's EPS, 2008-01-04 to 2008-12-12;
- 23 on FY2008's, at the calendar change, 2010-12-17 to 2011-05-20;
- 52 on FY2011's, 2013-05-15 to 2014-05-09;
- 11 on FY2014's, 2016-05-20 to 2016-07-29;
- 105 on FY2022's, 2024-05-17 to 2026-05-15.

The other 748 weeks keep every number. [verify.py](verify.py) now checks the r3 input against the ledger, checks that every staged anchor is within the cap, and expects 748 models. Before this change it still expected r2's quarter input and failed on the r3 series. `extended_review.py TTWO replay` rebuilds each dropped week from point-in-time facts and requires the cap to reject it.

Validation and the sentences above that count over 989 weeks predate r4. The current totals are in [extended_checks.md](../../extended_checks.md).

