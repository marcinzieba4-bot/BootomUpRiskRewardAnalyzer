# Verizon Communications, NYSE VZ

The [dated ledger](../../facts/VZ.json) feeds the [builder](../../build_vz.py) and [r2 engine](../../templates/vz_engine.py.tmpl). All 991 eligible weekly snapshots run from January 4, 2008 through December 24, 2026. The five house windows contain 105, 209, 208, 209 and 260 dates. December is the fiscal year end. The ledger uses USD millions and millions of weighted diluted shares, with dollars per share for earnings and cash. Models convert revenues and current diluted shares to billions.

## Rebuild the source ledger

Use Python 3 with lxml. Run from the repository root with a working directory outside the checkout. The Yahoo VZ trading calendar supplies the next session for late filings. The EDGAR index, complete submissions and issuer dividend page stay outside version control. The SEC helper uses the project's plain client name.

```sh
scratch=$(mktemp -d)
python3 retro/tools/edgar.py --sleep 1 index 732712 "$scratch"
python3 - "$scratch" <<'PY'
import csv, hashlib, sys
from pathlib import Path
sys.path.insert(0, 'retro/tools')
import edgar
scratch = Path(sys.argv[1])
with open('retro/generators/vz/submissions.csv') as manifest:
    for row in csv.DictReader(manifest):
        folder = scratch / edgar.sub(row['form'])
        folder.mkdir(exist_ok=True)
        path = folder / (row['accession'] + '.txt')
        data = path.read_bytes() if path.exists() else edgar.get(row['url'], edgar.UA, 1)
        if hashlib.sha256(data).hexdigest() != row['sha256']:
            raise ValueError(f'Check original filing {path.name} before proceeding')
        if not path.exists():
            path.write_bytes(data)
PY
curl --fail --location https://www.verizon.com/about/investors/dividend-history --output "$scratch/div.html"
python3 retro/generators/vz/gen_vz.py "$scratch" "$scratch/VZ.json"
cmp "$scratch/VZ.json" retro/facts/VZ.json
python3 -I retro/tools/verbatim.py "$scratch/checklist.json"
python3 retro/tools/forward_refs.py VZ
```

[The manifest](submissions.csv) fixes 490 accession numbers, forms, filing dates, UTC acceptance times, event items, complete submission URLs and SHA-256 digests. It covers the 380 8-Ks, 16 amendments, 60 quarterly reports and 20 annual reports filed from 2007 through the cutoff, plus 14 earlier filings. The 282 rows marked `screen` record the rest of the 8-K review population. They supply no model observations. The generator verifies all hashes, reads the selected filings afresh and compares the embedded acceptance header to the index where present. It applies the [house clock](../../tools/edgar.py) in New York time. An acceptance at or after 4 p.m. moves to the next session. Date-only records precede the opening. The 80 earnings releases all preceded the open. Of those, 78 form the quarterly panel starting in Q2 FY2007, the sequential comparison for the first active report, Q3 FY2007.

[filings.py](filings.py) reads text, tables and exhibits. [statements.py](statements.py) extracts the quarterly and annual columns, checks operating income against sales less expenses where subtotals exist and matches duplicate selected data. The six fields are revenue, operating income, depreciation and amortization, interest expense, diluted EPS and diluted shares. For both periods in each of 59 subsequent 10-Qs, **all 708 cells agree** with the corresponding release. The later filing becomes a source only once it is available. The [issuer's dividend history](https://www.verizon.com/about/investors/dividend-history) supplies 77 declaration dates and amounts. The first is $0.43 on December 6, 2007. The last is $0.7075 on December 3, 2026. Annualized cash is four times the latest declaration. The issuer page gives dates without announcement times. As served on December 28, 2026 it omitted the December 3 row, which [Verizon's release](https://www.verizon.com/about/news/verizon-declares-quarterly-dividend-december-3-2026) confirms. Restore that row in the saved page before a rebuild, or the generator stops at 76 of 77.

The generator matches [management outlooks, transaction evidence and annual risks](evidence.py) in their own filings. The verbatim pass found 4,225 of 4,225 strings in normalized rows, including statement rows and declaration pairs. This measures transcription consistency. Selection of the applicable measures and guidance remains a judgment. The forward-reference scan covered 669 dated facts with zero hits. The separate self-text scan used 201 dated submissions with converted text. Its 13 flags comprised the source identifier MERGER, editorial words and adjoining capitalized fragments such as “EPS. Service” and “The Frontier”. Neither figures nor dates were flagged.

## Accounting and guidance

The 62 historical releases, annual filings and recasts replace only the fields they republish. Annual prices use the fiscal year's earnings known as of the valuation, with the current anchor for later calendar dates. The issuer's separate EPS before special items survives updates to reported figures. FY1997 has only the selected EPS and condensed merger-era data. FY1998 through FY2009 use the company's eligible adjustments, including changes to earlier comparatives. The January 21, 2011 pension presentation changes FY2009 reported EPS from $1.29 to $1.72 and Q3 FY2010 from $0.31 to $0.23. The adjusted FY2009 figure stays $2.40.

FY2010 starts at reported $0.90 on January 25, 2011. The $2.08 reconciliation and FY2011 forecast enter on January 28 under the filing rule, even though the presentation dates to January 25. This affects the January 26 snapshot. FY2011–15 use issuer reconciliations, including pension remeasurement. FY2016 uses reported $3.21 until Verizon publishes comparative $3.87 on January 23, 2018. FY2017–21 again use adjusted EPS, including removal of the FY2017 tax benefit. Beginning in FY2022, management excludes recurring acquisition amortization as well as special items. The historical series therefore keeps reported EPS. That choice retains the FY2023 Business goodwill impairment. A numerical management forecast continues on its stated basis. The resulting difference between forecast EPS and historical EPS is material.

Of 36 outlook observations, some only document why a partial target or qualitative comment cannot fill a model field. Use the midpoint of a numerical full-year EPS guide or apply its stated growth to the specified comparable EPS. Without one, carry forward the last completed fiscal year. The sales fallback is the latest quarter's reported annual growth rounded to one decimal. There is no numerical operating-margin step. Wireless service, service and other, mobility and broadband, adjusted EBITDA and an acquisition's incremental accretion all have narrower or different definitions.

| Fiscal year | Forward treatment |
|---|---|
| 2008–10 | FY2009 preliminary $2.39–2.41 from January 8, 2010. The FY2010 second-half outlook covers only six months. |
| 2011–12 | FY2011 EPS growth 5–8% on $2.08 and comparable sales growth 4–8% on $104.426 billion. FY2012 EPS $2.40–2.61. |
| 2013–19 | No numerical full-year EPS estimate in use. Sales growth target 4% from February 24, 2014. FY2015 minimum 4%, then 3% excluding AOL from July 21. Use the minimum as a point estimate. |
| 2020 | EPS growth on $4.81 starts at 2–4%, falls to −2% through +2% in April, then rises to 0–2% in October. |
| 2021–22 | FY2021 $5.00–5.15, then $5.25–5.35 and $5.35–5.40. FY2022 $5.40–5.55 stays through April's low-end comment and falls to $5.10–5.25 on July 22. |
| 2023–25 | FY2023 $4.55–4.85. FY2024 $4.50–4.70. FY2025 growth 0–3%, then 1–3% on adjusted $4.59. |
| 2026 | $4.90–4.95, $4.95–4.99, $4.99–5.04 and $5.04–5.06. The outlook includes Frontier from closing. |

## Ownership and valuation inputs

Verizon consolidated wireless sales while Vodafone held a 45% interest. The February 21, 2014 closing issued 1,274,764,121 shares. Use the reported diluted weighted average as it changes, including 3.430 billion in Q1 FY2014. The display check approximates attributable net margin as normalized diluted EPS times diluted shares divided by reported sales. It can lag a change of ownership and includes the effect of dilution in the long-run share trend. Annual group weights include the residual for corporate activities and eliminations. The group recasts of 2010 and 2016 and the change to Consumer and Business on June 19, 2019 enter at publication.

Yahoo represents three noncash distributions as price factors. The builder first restores the downloaded series to the valuation date's units, then reverses earlier distribution factors on dates preceding each event. Verizon's share count and EPS units survive these distributions. The older two-for-one split stays reflected in historical prices and the merger-era comparatives.

| Distribution | Trading date | Yahoo factor |
|---|---|---|
| Idearc | 2006-11-20 | 100000 / 96334 |
| FairPoint | 2008-04-01 | 100000 / 99537 |
| Frontier | 2010-07-02 | 1000000 / 937889 |

The April 2016 landline sale and January 2026 acquisition of Frontier changed operations. Neither generates another VZ price factor. Reported growth can include a change in the business perimeter. The 2011 comparable outlook and 2015 AOL exclusion are explicit exceptions in the sales forecast.

## Rule T and evidence

Thresholds use the latest comparable pair for each signal available before the first valuation, across FY1997–06. There are nine annual changes except for D&A, which starts with FY1998 and has eight. Rule T rounds percentage changes to whole points and spreads to tens of basis points. From BASE to XBULL the values are the historical worst, median and best. BEAR extends the gap from median to worst once more.

| Quarterly signal, year over year | BEAR | BASE | BULL | XBULL |
|---|---:|---:|---:|---:|
| Sales growth, % | −4 | 1 | 6 | 27 |
| D&A share of sales, bp change | 410 | 200 | −20 | −310 |
| Interest share of sales, bp change | 220 | 90 | −40 | −80 |
| Diluted share growth, % | 8 | 4 | 1 | −1 |
| Operating margin, bp change | −660 | −340 | −10 | 680 |

The quarterly margin uses the issuer's separate operating figures before special items through Q4 FY2009 and the adjusted operating income reconciliation in Q4 FY2013. Other quarters use reported operating income. D&A and interest always use reported sales. The weekly wireless comparison below uses the operating excerpts in the original releases.

The latest annual Item 1A supplies the risk excerpt and question to monitor. The connection franchise is DURABLE, risk 2. Streaming enters the watch when the taxonomy opens in August 2015. The initial risk to bundled video is inferred from delivery disclosures. The February 2018 filing explicitly describes movement away from linear video. No independent market evidence establishes repricing of Verizon as a whole.

## How to read the weekly operating and valuation comparisons

The weekly multiple shows the fiscal year and earnings basis in the denominator. Without a numerical forecast it names the actual fiscal year carried forward. The earnings power floor and the scenario ladder retain the original r2 calculations. Two additional checks run the same engine and classification thresholds on contemporaneous inputs. Each weekly display gives the P/E, earnings power floor (EPP), BASE price, price state and legacy tier for both cases.

* **Comparable annual EPS.** The [January 25, 2022 release](https://www.sec.gov/Archives/edgar/data/732712/000073271222000004/0000732712-22-000004.txt) states that adjusted EPS will exclude amortization of acquisition-related intangible assets beginning in 2022. After that disclosure, compare numerical adjusted guidance with the last eligible annual EPS that retains this expense. Keep all historical earnings and sales assumptions fixed. Recompute the P/E distribution, percentile and calendar lows with the alternative denominator for years beyond the historical series. The alternative also carries forward other items in the annual base, including any impairment. This prevents a clean attribution of differences to amortization alone.
* **Quarter growth for sales floors.** Only a consolidated guide explicitly phrased as “at least” triggers the second calculation. Use the latest reported quarter's year-on-year growth on the previous fiscal year's sales and leave EPS alone. The FY2014 point target and FY2011 two-sided range stay unchanged. In the second half of FY2015 the minimum excluded AOL while consolidated quarterly growth could include AOL.

Each release's selected wireless operating excerpt has one of four scopes. Retail postpaid churn, phone-only churn, Consumer wireless retail postpaid churn and postpaid phone net additions are separate. Compare each with the preceding quarter and the same quarter a year earlier only when the cited excerpts measure the same population. Churn changes use basis points and net additions use counts of lines. Original excerpts remain tied to their releases when a later comparative financial statement changes. Scope and reporting changes preclude a continuous historical calibration, so these measures give context to the fixed franchise factor and have no scoring weight.

## Offline verification

```sh
python3 -I retro/generators/vz/check_vz.py
python3 retro/tools/extended_review.py VZ replay --cache retro/.cache
```

The first command reads staged header literals, independently reconstructs the annual series, quarterly signals, guide, segments, ownership and cash, and tests specific disclosure boundaries, wireless scope and the basis used for P/E. The second requires the same Yahoo cache. It reproduced 991 models byte for byte with later facts and quotes removed. The last two dates needed its final date range extended in memory, because `replay_staged.py` ends it at 2026-12-11. Changing one active input moved the output in all 77 quarterly, 48 annual and 77 dividend controls.

[sensitivity.py](sensitivity.py) supplies one-change tests for a five-year multiple window, positive reported historical EPS while keeping numerical forward guidance, dropping numerical sales and earnings forecasts, using historical chart quotes with past distributions still adjusted, using the later issuer EPS definition that excludes acquisition amortization and the two weekly comparisons above. Each valuation test recomputes the multiple percentiles and calendar lows while holding the valuation date's quote fixed.
