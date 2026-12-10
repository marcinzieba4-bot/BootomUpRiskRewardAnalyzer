# Bank of America 2010–2013 provisional extension

The second provisional batch covers 209 dates from January 8, 2010 through December 31, 2013. It builds on the frozen 2008–2009 inputs with four dated annual vintages and 16 complete quarterly comparison tables. The attached manifest identifies the archived original SEC documents, their accession numbers, fiscal periods, and SHA-256 values. The FY2013 annual report was filed in 2014 and supplies no inputs to this batch. [Pinned original filing archive](https://github.com/mrafayaleem/equity-portfolio-prediction/tree/99c174c9aa57664f99d25ab067eeb605cf04dc76/data)

Revenue reconciles to net interest and noninterest income, and pretax income reconciles to revenue, provision, and all reported expense components. Goodwill impairment and merger charges are included when the selected table lists them separately. The later selected tables report share counts in millions, which the extractor converts to the common internal unit from the published headers. The same workbook-style rows give the credit and growth comparisons. Their effective date is the next trading session after the listed filing date, since the archive lacks submission-level acceptance headers.

The prior 8-K corpus supplies 13 issuer earnings announcements during this wave. It preserves publication metadata and exact reported quarterly EPS and Q4 annual EPS where the prose gives them. The 2011 second-quarter release describes a loss of $0.90 per diluted share. The FY2009 and FY2010 reported losses stay out of the P/E history from their releases. The provisional EPS anchor stays with the most recent positive full-year GAAP EPS until the next one becomes available. The FY2011 report later supplies positive EPS of $0.01. This draft uses that reported figure pending a one-off and distortion review. The previous operating table applies until a newer dated table is available, even when the headline EPS has already been published. [Pinned 8-K corpus](https://github.com/bloopton/8k-Topic-Modelling/blob/06509efe16a16ff6d03868ddff6e8679a60c0695/Data/BAC)

Q4 FY2011 and Q2–Q3 FY2013 earnings exhibits are missing from the source corpus. Those dates use the conservative filing boundary and normal week-ending schedule. The annual and quarterly documents have full selected financial data, while the 8-K corpus lacks many of the original release tables. The source set does not establish a complete event and guidance inventory. The initial Rule T calibration and the draft business classification remain as disclosed in the first batch. No outcomes are part of this extension.

## Reproduction

Export each mirrored document identified in `filings_1013.csv` to `$scratch/mirror/10-K` or `$scratch/mirror/10-Q`. Use the original local filename. Verify its SHA-256 using the manifest and run `retro/tools/html2rows.py` on each HTML copy. Supply each directory's public mirror `log.txt`. Use the same pinned `BAC-8k-corpus.txt` as in the first batch.

```bash
python3 retro/generators/bac/extract_financial_rows.py "$scratch/mirror" "$scratch/financial_rows.json" \
  --start 2010-01-01 --end 2013-12-31
git show 5e3098cb3:retro/facts/BAC.json > "$scratch/BAC-0809.json"
python3 retro/generators/bac/gen_bac_1013.py --base-facts "$scratch/BAC-0809.json" \
  --financial-rows "$scratch/financial_rows.json" --corpus "$scratch/BAC-8k-corpus.txt" \
  --filing-manifest retro/generators/bac/filings_1013.csv --output "$scratch/BAC-extended.json"
git show f3479f402:retro/facts/BAC.json | cmp "$scratch/BAC-extended.json" -
python3 retro/build_bac.py --provisional --out "$scratch/models" --weekly 2010-01-04 2013-12-31
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
