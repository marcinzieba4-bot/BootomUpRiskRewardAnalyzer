# Deutsche Telekom AG · DTEGY

The [ledger](../../facts/DTEGY.json) feeds the [ADR builder](../../build_dtegy.py) and [r4 engine](../../templates/dtegy_engine.py.tmpl). All 989 weekly valuations from January 4, 2008 through December 11, 2026 are eligible, and 781 are staged. [Method r4](../../README.md#method-r4-frozen-2026-12-21-a-two-year-cap-on-the-eps-anchors-age) (2026-12-21) drops the 208 whose EPS anchor is over two fiscal years old. The first uses FY2006 and Q3 2007, the last FY2025 and Q3 2026. **Excluded earnings years still have weekly valuations.** The builder carries the last usable diluted EPS estimate forward, up to two fiscal years under r4. Before r4 the estimate could be several years old: FY2006's from 2009-02-27 to 2011-02-18 and FY2010's from 2013-03-01 to 2015-02-20. Those 208 weeks are no longer built.

## Reproduce the ledger

Run from the repository root with Python 3 and assertions enabled. [gen_dtegy.py](gen_dtegy.py) writes to `retro/facts/DTEGY.json` relative to its own location. These commands keep the rebuild in a temporary directory. The CSV files, source manifest and Python standard library suffice for the offline pass.

```sh
D=$(mktemp -d)
G=retro/generators/dtegy
mkdir -p "$D/$G" "$D/retro/facts"
cp "$G/gen_dtegy.py" "$G/annual.csv" "$G/eurusd.csv" "$G/sources.json" "$D/$G/"
python3 "$D/$G/gen_dtegy.py"
cmp "$D/retro/facts/DTEGY.json" retro/facts/DTEGY.json
python3 "$G/verify_sources.py"
```

[verify_sources.py](verify_sources.py) checks exact regeneration, reference dates and the split of annual EPS into usable and omitted years. To check the source documents, install curl and Poppler's `pdftotext` and continue in the same shell. The first command downloads missing files. The second runs entirely from that cache. Add `--profiles` to check only the 20 annual reports that supply the profile quotes.

```sh
python3 "$G/verify_sources.py" --cache "$D/sources" --download
python3 "$G/verify_sources.py" --cache "$D/sources"
```

The original pass matched **97 PDF SHA-256 digests, 887 page and field checks and 5,619 ECB fixings**. The Claude review added **100 quote fragments** from the 20 annual reports. Each must appear on its cited PDF page in the `pdftotext` text, ignoring spaces, hyphens and line breaks. The `--profiles` pass on those 20 reports gives 455 page and field checks and 100 verbatim quotes. [sources.json](sources.json) lists the document URL, release date, digest, physical PDF page and normalized lines for each excerpt. Page numbers count from the first PDF page. Some checks use the same line for several fields. Poppler version, reissued files and changed download links can affect the result. Inspect the document if a digest changes. Matching lines establishes where figures came from. Selection of columns, descriptions of management guidance and judgments about recurring costs still require review. The extra SEC and issuer HTML sources below are outside the PDF test.

## Reproduce the weekly models

Use the original Yahoo chart responses in `retro/.cache/DTEGY.json` and `retro/.cache/_GSPC.json`. [The shared chart client](../../retro_tool.py) can populate a missing cache with `python3 retro/build_dtegy.py --out "$D/example" 2026-12-11`. That client normally refreshes files older than a day. A fresh download can differ from the original history. To preserve existing responses, go directly to the following offline build. It reads the five [house periods](../../tools/replay_staged.py), writes only under the temporary directory and compares each generated model with its staged counterpart.

```sh
python3 - "$D/models" <<'PY'
import json
from pathlib import Path
import sys
sys.path.insert(0, 'retro')
import build_dtegy as dt
from tools.replay_staged import RANGES, use_cache

use_cache(Path('retro/.cache'))
prices = dt.load_series('DTEGY')
spx = dt.load_series('^GSPC')
facts = json.loads(dt.FACTS.read_text(encoding='utf-8'))
engine = dt.ENGINE.read_text(encoding='utf-8')
out = Path(sys.argv[1])
counts = []
for start, end in RANGES:
    days = dt.weekly_dates(start, end, sorted(prices), facts['prints'])
    counts.append(len(days))
    for day in days:
        dt.build(day, facts, prices, spx, engine, out)
        model = Path(day) / 'model.py'
        assert (out / model).read_bytes() == (dt.OUT / model).read_bytes(), day
assert counts == [105, 209, 208, 209, 258]
print(sum(counts), 'matching models')
PY
python3 retro/tools/extended_review.py DTEGY replay --cache retro/.cache
```

The last command independently removes later observations before each rebuild and tests changes to active inputs. US trading dates determine the weekly schedule. Each ISO week takes its final session except when there is a later session in the same week after a results release. In that case the first such session is used. A release on the last session enters that day's snapshot.

## Evidence and timing

The [issuer archive](https://www.telekom.com/en/investor-relations/publications/financial-results) supplies annual and interim reports, presentations and one investor appendix, including several German originals. The [2005 annual report](https://www.annualreports.com/HostedData/AnnualReportArchive/d/NYSE_DT_2005.pdf) dated March 2, 2006 is the issuer's report hosted by AnnualReports. It gives the FY2003 IFRS comparatives. The [FY2006 report](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:918e499e-c91a-4972-b406-96ac426d434d/original/as/DL_2006-fy-pdf-download.data.pdf?attachment=true) released March 1, 2007 supplies FY2004–06.

The ledger has 20 annual vintages and dividend proposals, 79 quarters from Q1 2007 through [Q3 2026](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:cff71d58-8d5c-4942-a016-fbb493d25172/original/as/dt-26q3-interim-report.pdf?attachment=true) on November 5, 2026, and 55 dated updates. Source IDs beginning with `R` indicate reports, `P` presentations and `B` an appendix. Interim release dates use the date on each report. Annual dates use issuer financial calendars and dated results material, including the FY2008 appendix dated February 27, 2009. The model assumes German releases are public by the US close on those dates. The archive can contain replacement PDFs. These dates identify the underlying disclosures and cannot establish the exact file or intraday publication time available to an investor.

| Public record | Treatment |
|---|---|
| [April 21, 2009 Form 6-K](https://www.sec.gov/Archives/edgar/data/946770/000094677009000021/dtagadhoc.htm) | Preliminary revenue growth of about 6% including OTE and forecast adjusted EBITDA decline of 2–4%. The full Q1 figures enter May 7. |
| [June 11, 2010 Form 25](https://www.sec.gov/Archives/edgar/data/946770/000094677010000030/form25.htm) | Notice of withdrawal from the NYSE. The ADR changes venue on June 21. |
| [April 30, 2018 T-Mobile US 8-K](https://www.sec.gov/Archives/edgar/data/1283699/000110465918028086/a18-12444_18k.htm) | Sprint agreement. No assumed synergies enter the estimates. |
| [April 1, 2020 T-Mobile US 8-K](https://www.sec.gov/Archives/edgar/data/1283699/000119312520093622/d886127d8k.htm) | Sprint closing. The first consolidated quarter enters on August 13, 2020. |

Coverage of ad hoc announcements is selective. Partial updates leave the last full five-signal report in force. Some events first appear in the ledger when the next filed report discusses them.

## ADR, FX and cash

The [November 8, 2007 interim report](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:f385de72-5b0f-4f6a-bd98-6ff646a0fb40/original/as/DL_071108-q3-pdf.data.pdf?attachment=true) on PDF page 2 states that one ADS represents one ordinary share. [Deutsche Telekom's ADR history](https://www.telekom.com/en/investor-relations/share/adr-program) confirms the ratio and the June 21, 2010 start of OTCQX trading. The ledger dates this public trading event independently of the current webpage. The continuous [USD price archive](https://finance.yahoo.com/quote/DTEGY/history) spans NYSE DT through June 18, 2010 and OTCQX DTEGY thereafter. No split scaling is applied. OTC liquidity and spreads can make a closing price harder to realize.

* [eurusd.csv](eurusd.csv) contains the USD column from the [ECB historical reference rates](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip), January 3, 2005 through December 11, 2026. Each reference rate is assumed available by the regular US close. The last published fixing carries through ECB holidays, with a six-calendar-day maximum gap. A single historical extract cannot rule out past revisions.
* Historical P/E divides the day's USD close by the applicable euro EPS times that day's USD per EUR rate. Price observations are limited to ten trailing years and the available earnings history. Historical earnings use the vintage public on the **valuation date**. Daily multiples within that window can change at the next annual report. The latest fixing translates estimated EPS and dividends and stays constant in the scenarios. Growth remains in euros. Volatility and beta use USD returns and the S&P 500.
* The annual cash input is the most recently reported full-year gross proposal, including cash equivalents of optional scrip, before fees and withholding. The [FY2025 report](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:61d5ecdd-8be5-4026-aef7-780027d2d83f/original/as/DT%2025%20Annual%20Report.data.pdf?attachment=true) on February 26, 2026 gives €1.00. The [November 5 presentation](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:71b77ad0-2aa5-4e59-8f01-8dc85b17ce07/original/as/2026%20Q3_final.pdf?attachment=true) on page 4 proposes €1.10 for the unfinished FY2026. That remains context.

## Annual earnings and guidance

[annual.csv](annual.csv) transcribes consolidated amounts in € millions, weighted diluted shares in millions, dividends and EPS in euros and international mix in percent. Tax expense is positive and a benefit negative. Staff measures recur in Deutsche Telekom's special factors, for example on PDF page 115 of the [FY2014 report](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:65b2b810-03ec-492b-a4f3-b871bad81958/original/as/DL_150226-q4-14-pdf-si.pdf.data.pdf?attachment=true). The baseline retains IFRS diluted EPS. It uses profit adjusted for special factors as a screen for exceptional net charges or gains. This is an imperfect proxy because it includes recurring costs and can net offsetting effects.

A loss, IFRS parent profit below half adjusted profit or IFRS profit above twice adjusted profit removes that year's EPS and P/E observations once the report is public. Sales and shares remain available across later gaps.

| Fiscal year | Evidence and consequence |
|---|---|
| 2004 | €1,594m reported vs €3,680m adjusted. The usable history starts in FY2005. |
| 2007–09 | All three fail the charge test. FY2006 EPS of €0.74 anchors estimates until the FY2010 release. |
| 2010 | €1,695m vs €3,364m clears the threshold by €13m of profit. The [February 25, 2011 report](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:2c547cb1-21f1-4881-9e9a-1c2bd27b91bc/original/as/DL_110225-annual%20report%202010-pdf.data.pdf?attachment=true) supplies €0.39 EPS on page 66 and profits on pages 94 and 96. |
| 2011–13 | Two charge exclusions and the FY2012 loss leave €0.39 in place until February 26, 2015, when FY2014 EPS of €0.65 enters. |
| 2018 | €2,166m vs €4,545m excludes €0.46. FY2017 EPS of €0.74 carries until the FY2019 release. |
| 2023 | €17,788m vs €7,940m excludes €3.57 in the year of the towers sale. FY2022 EPS of €1.61 carries until the FY2024 release on February 26, 2025. |

Up to ten reported years roll forward with each annual result. BEAR uses changes between consecutive eligible years. BULL uses the span between eligible endpoints. XBULL requires endpoints exactly two years apart. Short samples can bind the house growth limits. The latest eligible EPS anchors the current fiscal year until another result is public, including the interval after December year end.

The captured outlooks give no comparable single-year IFRS EPS midpoint, consolidated sales growth midpoint or operating margin step. BASE uses the latest reported quarter's revenue growth plus annualized net share shrinkage. Adjusted EBITDA after leases, free cash flow, directional forecasts and multi-year revenue growth targets of 1–2% or about 4% have different definitions or horizons.

| Disclosure | Adjusted EPS evidence | Use in sensitivity |
|---|---|---|
| [March 6, 2014 annual report](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:a32506a3-294b-44b5-a7c0-fe7f3746dd7c/original/as/DL_140306-q4-13-pdf.data.pdf?attachment=true), table 043, PDF page 155 | FY2014 about €0.60, FY2015 about €0.80 | Use FY2014 only, the next fiscal year. |
| [February 23, 2023](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:6c095f08-7cbd-4340-87d9-1bf34042dbb2/original/as/DL_Q4-Presentation.data.pdf?attachment=true), page 46 and [February 23, 2024](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:f296b896-53d7-4076-9863-e2c15a4fbaba/original/as/DT%2023Q4%20Presentation.data.pdf?attachment=true), page 37 | FY2023 above €1.60, FY2024 above €1.75 | One-sided floors have no midpoint. |
| [February 26, 2025](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:ef0bc0be-abf8-4787-b001-6c932d31d892/original/as/DT%2024Q4%20Presentation.data.pdf?attachment=true), page 38 and [February 26, 2026](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:7ab73bcf-b3a7-49f3-9e62-099013efb007/original/as/DT%2025Q4%20Presentation.data.pdf?attachment=true), page 44 | FY2025 about €2.00, FY2026 about €2.20 | Use each point from its disclosure date. |

## Comparative figures and signals

The interim summary supplies current and comparative quarters, with the three-month columns first through FY2021 and cumulative columns first thereafter. The generator checks percentage changes where published. Q4 subtracts nine months from the full year separately for current and comparative figures. Rounding and revisions can produce small differences against a stand-alone Q4 table. The combined group view includes discontinued activities where the issuer summary does. OTE consolidation, UK equity accounting, MetroPCS, Sprint, the towers sale and UScellular all affect comparability. IFRS 15 changes revenue recognition in 2018 and IFRS 16 affects EBITDA and operating cash from 2019.

The generator's `CHANGES` table applies identified comparative revisions only at the subsequent disclosure. These include cash reclassification in FY2007, profit changes in FY2008 and IAS 19 revisions in FY2013, including FY2012 EPS from −€1.22 to −€1.24. Q3 2022 flags the change in gross versus net revenue recognition. The FY2022 report revises annual FY2020 and FY2021 revenue from €100,999m and €108,794m to €100,139m and €107,811m. The FY2025 report changes FY2024 international mix from 76.3% to 77.3%. The illustrative Germany and international bridge uses rounded percentages. Its pretax check includes minority interests and has no valuation weight.

Rule T freezes the three FY2004–06 annual changes using FY2003–06 IFRS. FY2003 EBITDA is €8,349m EBIT plus €10,305m depreciation, amortization and impairment. BASE, BULL and XBULL are the worst, median and best changes. BEAR extends the gap from median to worst once more. Round to whole percentage points or ten basis points. All five signals score higher for improvement. Quarterly growth uses the absolute prior amount in the denominator.

| Quarterly signal, year over year | BEAR | BASE | BULL | XBULL |
|---|---:|---:|---:|---:|
| Net revenue growth, % | 3 | 3 | 3 | 4 |
| EBITDA growth, % | −42 | −19 | 4 | 4 |
| EBIT margin change, bp | −420 | −420 | −410 | 190 |
| Operating cash margin change, bp | −600 | −400 | −200 | 210 |
| Parent profit growth, % | −64 | −43 | −23 | 251 |

Ties leave no BASE band for sales and no BULL band for EBITDA. The small calibration sample and correlation across profit and margin signals limit interpretation.

### Profile and report text

Each annual report supplies the profile in force until the next one. The profile quotes, word for word, one sentence on competition from that report. It supports a DURABLE profile at risk 2: competition and regulation, not obsolescence. A disruption theme goes on watch only when it is live in the taxonomy on the date **and** the same report has a sentence that matches it:

| Theme | Business it touches | Reports with a matching sentence |
|---|---|---|
| OFFSHORE | Price pressure in IT services | FY2006–FY2011 and FY2015–FY2025 |
| CLOUD | Cloud and IT outsourcing | FY2011–FY2025, from the theme's live date |
| STREAMING | Pay TV | FY2014–FY2025, from the theme's live date |
| GENAI | IT services | none, so never on watch |

Where a report also describes Deutsche Telekom's own offer in the area, the structural factors carry a theme pair: +0.20 × 10% for the offer and −0.20 × 10% for the competitive risk, each with its quote. The pair nets to exactly zero, so the SCA, the composite and the class do not move. CLOUD has the pair from the FY2013 report on and OFFSHORE in the FY2007 and FY2009 reports. The FY2006, FY2008 and FY2010–FY2012 reports have none. The German editions (FY2015–FY2018 and FY2023) are quoted in German with our English translation. Evidence of exposure alone does not show that the market is pricing displacement of the networks, so the sixth signal stays at 2/4.

The report text uses only ledger facts: the next release and its date a year earlier, the latest outlook update, network economics, operating cash, currency mix, and the dividend proposal with any planned dividend. KEY TRIGGER names the latest revenue move, the bear case's EPS fall and multiple, and the quarter's EBITDA and EBIT margin. When the latest quarter's growth includes Sprint (52 weekly dates, 2020-08-14 to 2021-08-06, +29.3% to +37.5%), the report says so.

### Interpreting the weekly downside tests

The original BEAR column contains reference observations. The [engine](../../templates/dtegy_engine.py.tmpl) checks the highest qualifying band first. Sales growth of 3% therefore scores 3 and a change of −420 bp in EBIT margin scores 2. Their combined contribution exceeds two BEAR scores by 0.20 × (3 − 1) + 0.15 × (2 − 1) = **0.55**. All other operating signals score 1 at their reference values.

| Operating observations | Theme | Weighted score | What this tests |
|---|---:|---:|---|
| Five reference values | 1 | 1.55 | Original weekly downside illustration |
| Five reference values | 2 | 1.70 | Original sensitivity with adjacent services held neutral |
| Sales growth 2%, EBIT margin change −430 bp, other fields at reference | 2 | 1.15 | All five operations in BEAR with the same neutral theme |
| Same strict operating assumptions | 1 | 1.00 | All six indicators at their lowest score |

The [strict operating test](../../tools/financial_sensitivity.py) moves the two ties one calibration step below their BASE cutoffs. The weekly report shows the weighted price of the four original scenarios at each score. Below 1.25, lowering the score shifts its distance to every scenario midpoint equally, so normalized weights and weighted prices stay constant. The BEAR price itself comes from EPS and the tenth percentile multiple. These illustrations never enter the original classification.

### Reading through to the ADR

The weekly operating comparison uses the latest annual revenue and geographic percentages for both years. It estimates the international contribution from the difference in revenue times international share, then assigns the residual to Germany. Rounded shares can swamp a small domestic change. Quarterly differences in EBITDA, EBIT, operating cash and parent profit use the same release's prior-year column. Operating cash precedes investment in the network.

After Q1, the report also shows how much the BASE price would move if sales growth over the year to date replaced the quarter. At Q4 that comparison uses annual growth. Both calculations keep the diluted share trend, operating margin assumption, exchange rate and multiple fixed. For the per-ADR comparison, group income after tax equals pretax income less signed tax expense. Replacing the consolidated margin with profit attributable to the parent divided by revenue illustrates how much of the group result reaches the parent. Neither margin check changes the EPS used for P/E.

**Calendar scan.** Under r4 the scan is clear: every warning date below is among the weeks r4 drops. Before r4, all 52 warnings from February 27, 2009 through February 19, 2010 (reports removed with those weeks; they remain in commit 85e267a991) refer to `GROUP_AFTER_TAX_M = 2024`. This is a euro amount in millions. The [FY2008 annual report](https://corporate-media.telekom.com/adobe/assets/urn:aaid:aem:1dd99ede-989b-4793-85e7-db80d120e33e/original/as/DL_090227-2008-pdf.data.pdf?attachment=true) supplied €3,452m of pretax income on PDF page 114 and €1,428m of tax expense on page 70. Their difference was €2,024m, of which €1,483m was attributable to the parent (page 115).

[sensitivity.py](sensitivity.py) tests a five-year multiple window, today's exchange rate applied across historical P/E, issuer-adjusted earnings with and without point guidance, and cumulative revenue growth in place of the latest quarter for the forward assumption only. The adjusted history fills excluded years with adjusted profit divided by diluted shares through FY2011 and issuer-adjusted EPS thereafter. The incremental guidance comparison is between those two adjusted histories. Each multiple test recalculates both percentiles and calendar lows.

## October 2019 quote correction

The original DTEGY feed matches the prices **and volumes of Dynatrace (DT)** on every US trading day from October 16 through October 31, 2019. The 12 open, high, low and close values match the independent [DT history](https://www.macrotrends.net/stocks/charts/DT/dynatrace/stock-price-history) within rounding as well. The two weekly entry closes were $17.74 on October 18 and $17.62 on October 25. On October 31 the ADR closed at $17.59, corroborated by the unadjusted October price on [Digrin](https://www.digrin.com/stocks/detail/DTEGY/price). The other security closed at $20.23.

[The 12 dated records](adr_october_2019.csv) come from the split-only daily series on [Macrotrends for DTEGY](https://www.macrotrends.net/stocks/charts/DTEGY/deutsche-telekom/stock-price-history). The volume column is rounded to thousands, expressed in millions. The aggregator supplies as-traded OHLC bars for this interval. All 2,499 other common closes in the captures agreed within half a cent plus float tolerance. The exception applies in memory on both the live and offline read paths. The original Yahoo cache remains intact. The optional vendor-adjusted total-return field is cleared on those dates. The model uses the close and the outcome calculation includes separate ex-date cash.

The correction affects the quoted entry price, subsequent rolling price statistics, and earlier price paths that pass through those sessions. Only data through the as-of date enter each rebuild. No earnings inputs, decision thresholds or scenario rules changed. The previous mixed quotes are excluded from the final archive.

Save the two linked daily price pages as HTML, with the 2019 observations still present, to repeat the verification. The optional DT check expects the original mixed feed. Omit that argument if the data provider has corrected the history.

```sh
python3 -I retro/generators/dtegy/verify_quotes.py retro/.cache/DTEGY.json "$D/dtegy.html" --dt "$D/dt.html"
```

## Judgement calls that could carry hindsight

None of these changes a metric in this review. Counts are over the 989 weeks staged before r4.

1. **Rule T on three annual changes.** The bands come from the FY2004–06 IFRS changes only, so ties and odd bands follow. Net revenue growth scores BEAR on 502 weeks, BASE on 0, BULL on 15 and XBULL on 472. Growth of 2–3% scores BEAR on 47 weeks. The EBIT margin never scores BASE, and EBITDA never scores BULL. XOM and LOW calibrate on ten years (FY1997–2006) and keep accounting seams as published. *Owner proposal:* recalibrate on ten years with the HGB figures in Deutsche Telekom's 20-F filings for FY2002 (accession 0000950123-03-004374, filed 2003-04-17), FY2003 (0000950136-04-000944, 2004-03-30) and FY2004 (0001047469-05-006579, 2005-03-15). The revenue bands would be about [−2, 1, 4, 18]. Swapping in that revenue band alone changes the revenue score on 534 weeks and the price state on 26 (RICH to FAIR 9, FAIR to RICH 14, CHEAP to FAIR 2, RICH to CHEAP 1). *Open question:* the 2002 write-downs swing the HGB EBIT margin by −4,510 bp and then +4,910 bp, which would make the EBIT and profit bands very wide. Keep that seam as published, as XOM and LOW do, or start at FY2003? Either choice needs a new method version and a full re-run.
2. **Stale EPS anchor.** Method r2 carries the latest usable EPS forward with no age limit. The anchor is older than the latest accounts on 418 weeks: one year on 210, two on 105 and three on 103. FY2006 €0.74 is carried on 156 weeks. FY2010 €0.39 is carried on 157 weeks (2012-02-24 to 2015-02-20), all RICH, with Ratio B infinite on 151. No Claude ticker has had this many years in a row fail the screen. The report now states the anchor's age on all 418 weeks. *Owner options:* cap the anchor's age in a new method version, for example no valid anchor after two failed years, or keep r2 and flag the stale weeks in the report header.
3. **The EPS screen counts recurring staff costs.** The screen compares IFRS profit with profit before special factors, and those factors include recurring staff restructuring: €1,451m before tax in FY2013, €1,159m in FY2018 and about €2.45bn of staff and restructuring costs in FY2007. The Claude rule (the AAPL FY2002 test and its AVGO mirror) removes genuine one-offs only. A rough re-test that treats staff costs as recurring, with an assumed 30% tax shield, puts FY2013 at about 0.54 and FY2018 at about 0.58, so both would pass. FY2007 (about 0.47), FY2008, FY2009, FY2011 and FY2012 would stay out. FY2010 passes today at 0.504, by €13m. The screen is kept: it is documented and conservative. The owner should confirm it.
4. **Short P/E history.** The window starts at FY2005, the first year of the earliest IFRS vintage (the ACN FY02 rule). It is under ten years on 360 weeks (2008–2014), and it has five or fewer calendar-year P/E lows on 522 weeks (2008–2017). BEAR falls more than 30% a year on 425 weeks (2008-01-04 to 2016-02-19), driven by the 43.5% EPS fall from FY2005 to FY2006. BULL equals BASE on 581 weeks, and XBULL equals BULL on 725. Admitting HGB-era EPS would raise the same seam question as item 1.
5. **Release timing.** German releases are treated as public by the US close on the release date. Seven weekly dates fall on a release day: 2009-02-27, 2011-02-25, 2011-05-06, 2021-02-26, 2021-11-12, 2022-05-13 and 2024-02-23. Deutsche Telekom publishes before the Frankfurt open. No source in the ledger gives a release time, so none is recorded. The 20-F copies were filed later than the German releases they repeat.
6. **Acquired growth.** On the 52 weeks from 2020-08-14 to 2021-08-06, BASE growth of +29.3% to +37.5% includes Sprint. Method r2 keeps acquired revenue in growth, as PEP and AVGO do, and takes the latest quarter, as UNP and XOM do. The report now says when the growth includes Sprint.
7. **Quotes and watch themes.** The sentence chosen from each annual report for competition, for each watch theme and for the theme pair is a reading of that report alone. The English for the German editions is ours. A live theme without a matching sentence stays off watch. That removed GENAI from 211 weeks and OFFSHORE from 156 weeks (the FY2012–FY2014 reports), and it added no theme to any week. CLOUD takes the pair wherever the report supports it; otherwise OFFSHORE does.
8. **Other inputs.** Coverage of ad hoc announcements is selective (text only; a partial update leaves the last full quarter in force). The dividend uses the current ECB rate. The outlook text summarizes management targets that have a different basis from IFRS EPS.

## Changes in the Claude review (2026-12-21)

There are no F1 or F3 fixes. Every metric, price state, class and tier is identical to the pre-review build on all 989 weeks: AVOID 483, BUY 317, ACCUMULATE 102 and WATCHLIST 87. The robustness rows and warnings are also identical. The changes are text only.

* **Profile.** The quality note now quotes the dated annual report word for word, as in XOM and PEP. Source IDs no longer appear in prose. The list of unrelated live themes is gone. The doubled full stop was fixed in shared code.
* **Watch lines.** Each watch line quotes the sentence in the same report that matches its theme. A theme with no such sentence is dropped. The theme pair (+0.20 × 10% and −0.20 × 10%) appears where quotes exist: CLOUD on 667 weeks and OFFSHORE on 104. The engine sums the pair separately, so the SCA stays the same.
* **Report.** KEY TRIGGER is back. It is specific to the business and the date. The five catalysts name the next release, with its date a year earlier and the latest outlook. They also cover network economics, operating cash with figures, the currency mix and the dividend, including any planned dividend. The balance-sheet row shows net debt, operating cash flow and the dividend proposal. Catalyst indentation is fixed. Ratio B keeps the house "infx" format on its 158 infinite weeks (the archive-wide convention in retro/README.md); the report line below it explains that the Bull price offers no upside. A tax credit prints as a credit (60 weeks). The EPS bridge is labelled illustrative. The EPP line states the anchor's age. On the 52 weeks whose growth includes Sprint, the guide text, the growth row and the summary say so. The 52-week line reads "above its lowest close".
* **Ledger.** In `sources.json` the profile fields `risk`, `it` and `tv` were replaced by verbatim `quotes`, with page numbers, which `verify_sources.py` checks. Twenty-seven terse outlook notes and two other event notes were reworded without changing their content. No figure, date or source changed.
* **Kept as they were.** The stress table and the "Three annual changes" lines are kept for the owner to decide.
* **Earlier text changes (A3).** The October 2019 price repair (commits 4c49ce68 and 121b6996) followed the scoring commit ff505b1f by minutes. Metrics and classes are the same between 121b6996 and the pre-review head on every week. The later Codex second-review commits changed report text only. They removed KEY TRIGGER and the "Bear composite" lines. They added the stress table, the tie lines, the parent-margin EPS line, the sales-mix and cash lines, the year-to-date substitution and the FX factor in the EPS checks. Those commits came after returns had been reviewed. They hold no outcome content and change no metric.

These changes were decided without consulting outcomes. No `outcome.json`, `SERIES.md`, `FINDINGS.md` or `DIAGNOSTICS.md` was opened, and no return was computed. One subsection of the hindsight part of `retro/extended_checks.md` was printed by mistake: "Dividend units and rounding", on AT&T, VZ and TTWO dividends and the pass definitions. It says nothing about DTEGY. The allowed validation section notes that the 2019-10-25 entry moves from FAIR to CHEAP and misses its test. Neither shaped any change.
