# Morgan Stanley source ledger

The [MS builder](../../build_ms.py) reads only the [dated fact sheet](../../facts/MS.json), the frozen [investment bank engine](../../templates/ms_engine.py.tmpl) and market prices. This directory holds the inputs used to regenerate the fact sheet. The model builder needs no SEC access once the ledger exists.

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

The five Rule T bands stay on the original calibration even as later filings revise the rolling valuation history. P/E excludes nonpositive EPS years, and the other fiscal years use closing prices on the split basis in force at each snapshot. Integration-related pre-tax costs are the reported amounts of $231 million, $456 million and $470 million in FY2020, FY2021 and FY2022 respectively. Only the annual valuation bridge uses the adjusted margin. Quarterly signals always use the reported statement.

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
