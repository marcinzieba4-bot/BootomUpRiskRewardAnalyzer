# Morgan Stanley source ledger

The [MS builder](../../build_ms.py) uses the [dated fact sheet](../../facts/MS.json), the frozen [investment bank engine](../../templates/ms_engine.py.tmpl), the [theme calendar](../../taxonomy_eras.json) and market prices. This directory holds the inputs used to regenerate the fact sheet. The model builder needs no SEC access once the ledger exists.

## Rebuild the ledger

Save each EDGAR complete submission from [sources.csv](sources.csv) as `YYYY-MM-DD.8K.txt` in a scratch directory, using the `filed` column. Keep the original bytes. The release parser requires Python 3 and `lxml`. From the repository root, set `scratch` to that directory and run

```sh
python3 retro/generators/ms/gen_ms.py "$scratch" "$scratch/MS.json"
cmp "$scratch/MS.json" retro/facts/MS.json
```

The parser checks SHA-256, the filing's Eastern acceptance header, the comparison periods, pre-tax income against net revenue less expenses and separately presented credit provisions, and the sum of the segment revenues including eliminations. It reads current and comparative quarters from the same statement. The ordering of the prior-year and sequential columns changed in the supplement in April 2010 and in the release in July 2010. The September 2008 8-K was accepted after the close. The July 2019 earnings release was indexed under Item 2.01.

The following files contain the transcribed and accession-matched inputs that supplement those earnings releases.

- [calibration.json](calibration.json) records the ten fiscal years available before the series and the filing URLs supporting both the amounts and share counts. FY1997–98 rely on later historical columns published before 2008. The share counts reflect the January 2000 split. FY2002–06 use the October 2007 Discover recast. The balance sheets retain discontinued assets where the original filing includes them.
- [annual_filings.json](annual_filings.json) supplies FY2007–25 10-K updates, including five years of selected data through FY2015 and subsequent three-year statement comparatives. Later figures use [SEC CompanyFacts](https://data.sec.gov/api/xbrl/companyfacts/CIK0000895421.json) filtered to the original accession and exact fiscal period. Revenue uses the reported net revenue tag, EPS uses continuing diluted EPS when separately given, and shares use diluted weighted-average shares. Share and dollar totals are divided by one million. The annual 10-K replaces the fields it republishes. Recorded issuer adjustments to EPS remain sourced to their separate releases.
- [quarterly_updates.json](quarterly_updates.json) records selected intervening 10-Q differences from the release, checked at the original accession and quarter. Release share counts retain their original precision. These updates do not claim exhaustive coverage of every amendment.
- [revisions.json](revisions.json) supplies the August 2009 MSCI recast, the FHFA and DOJ settlement disclosures, the FY2014 10-K quarterly revision and the November 2026 carried-interest recast. The 2014 loss-quarter share count uses the basic average from its release because loss-quarter dilution is anti-dilutive. The precise values enter only from each filing's first eligible trading session.
- [profiles.json](profiles.json) contains 20 assessments keyed to the FY2006–25 10-Ks. Each gives the relevant filing section, a quotation, an interpretation and an item to monitor. The generator gets publication dates and source URLs from the corresponding annual report records. The latest eligible 10-K replaces the previous wording. The current annual segment breakdown and its own source enter separately. The theme calendar limits which risks may appear. All 27 quoted fragments were checked against whitespace-normalized text from the original filings.

## Reconcile annual periods

Q4 releases extend the history and can revise the comparative year. Take comparable prior-year numbers immediately, preserve the more precise diluted share count and retain separately reported continuing EPS when a later table only gives total EPS. The following Q4 tables changed the prior fiscal year's net revenue before the corresponding 10-K. Amounts are in millions of dollars. The [release manifest](sources.csv) gives the accession, timestamp and digest for each.

| First usable | Prior fiscal year | Before | Revised | Additional effect |
|---|---|---:|---:|---|
| 2008-12-17 | 2007 | 28,026 | 27,979 | Negative Q4 comparison uses the full-year figures for the growth fallback |
| 2011-01-20 | 2009 | 23,358 | 23,434 | Continuing diluted loss changes from $0.93 to $0.82 |
| 2012-01-19 | 2010 | 31,622 | 31,387 | Continuing diluted EPS changes from $2.44 to $2.45 |
| 2013-01-18 | 2011 | 32,403 | 32,236 | Continuing EPS unchanged |
| 2014-01-17 | 2012 | 26,112 | 26,102 | Continuing EPS unchanged |
| 2015-01-20 | 2013 | 32,417 | 32,493 | Continuing EPS unchanged |
| 2022-01-19 | 2020 | 48,198 | 48,757 | Credit provision shown separately |

FY2009 was the first December year-end. Its [Q4 release](https://www.sec.gov/Archives/edgar/data/895421/000115752310000201/0001157523-10-000201.txt) compares the twelve months ended December 2009 with December 2008. Those net revenues were $23,358 million and $18,236 million. The second figure only supports the same-period growth calculation. FY2008 ended in November, with $22,852 million of revenue after the August 2009 MSCI recast. The [FY2009 10-K, p. 37](https://www.sec.gov/Archives/edgar/data/895421/000119312510042763/d10k.htm) places retail asset management in discontinued operations. From 2010-02-26, the FY2008 segments reconcile to $14,738m + $7,019m + $548m − $194m = $22,111m. For FY2009 Asset Management growth the denominator changes from the release's calendar $463m to the filing's fiscal $548m. A revised total without a fresh split retires the old segment weights. The builder checks every available split, including eliminations, before producing a model.

**Loss years and adjustments.** Revenue and diluted shares cover all ten fiscal years. P/E and EPS growth omit nonpositive EPS, and the last positive year supplies the EPS anchor. The latest annual figures supply segment revenue, pre-tax margin and effective tax rate regardless of earnings available to common shareholders. The [January 2018 supplement](https://www.sec.gov/Archives/edgar/data/895421/000115752318000071/0001157523-18-000071.txt) gives FY2016 EPS of $2.88 excluding a $68 million discrete tax benefit. Use that comparison from January 18, 2018, preserving $2.92 before publication. FY2017–19 also use the issuer's discrete-tax adjustments. Integration costs of $231m, $456m and $470m in FY2020–22 enter the annual bridge's pre-tax margin alongside the issuer's corresponding EPS adjustments. The check uses the reported tax rate. Quarterly signals always use reported results. Debt valuation adjustments stay in reported income where recognized under the issuer's accounting. The FY2012 10-K's $1.64 excluding DVA is recorded separately for sensitivity analysis.

**Leverage.** Use total assets divided by shareholders' equity. For Q3 FY2007 through Q1 FY2008 the supplement's headline measure includes junior subordinated debt. The parser takes the separate reconciliation and checks that common and preferred equity sum to the denominator for both quarters. The 10-Q updates include Q3 FY2008 assets of $987,403m from 2008-10-09 and Q1 FY2009 assets of $626,023m and equity of $48,522m from 2009-05-07. The FY2007, 2008, 2009, 2012, 2013, 2014, 2015, 2016 and 2017 annual filings also change one or both balance sheet figures for the fourth quarter. The five Rule T bands stay fixed at the original FY1997–2006 calibration.

## Rebuild the weekly dates

Run the ranges separately to preserve the original ISO week boundaries. Subsequent ranges begin on the first uncovered Monday.

```sh
python3 retro/build_ms.py --out "$scratch/MS" --weekly 2008-01-01 2009-12-31
python3 retro/build_ms.py --out "$scratch/MS" --weekly 2010-01-04 2013-12-31
python3 retro/build_ms.py --out "$scratch/MS" --weekly 2014-01-06 2017-12-29
python3 retro/build_ms.py --out "$scratch/MS" --weekly 2018-01-01 2021-12-31
python3 retro/build_ms.py --out "$scratch/MS" --weekly 2022-01-03 2026-12-11
for folder in "$scratch/MS"/????-??-??; do
    python3 retro/retro_tool.py --archive "$scratch/validation" run "$folder" || exit 1
done
```

Use the same daily price vintages for a byte comparison. The `outcome` stage runs separately after the models have been validated and frozen.
