# Bank of America 2008–2009 provisional retrospective

This evidence-limited draft covers 53 weekly dates in 2008 and 52 in 2009. The model builder requires an explicit scratch output directory outside this checkout. `retro/facts/BAC.json` carries the provisional inputs, and the repository contains no generated BAC models or outcomes from this batch.

## Sources and limits

The five annual vintages and 11 quarterly tables come from copies of original SEC Form 10-K and 10-Q documents. The row extractor checks revenue, pretax income, and net income against their printed components before accepting a table. Exact acceptance times for the annual and quarterly copies are unresolved, so their data become available at the first trading session after the reported filing date. [Original filing copies and logs](https://github.com/mrafayaleem/equity-portfolio-prediction/tree/99c174c9aa57664f99d25ab067eeb605cf04dc76/data)

Quarterly EPS, the Q4 full-year EPS announcements, the published Tier 1 figures selected by the extractor, and the three documented common dividends come from dated 8-K text. The corpus preserves acceptance metadata and the issuer's prose but omits many of the tables and the accession headers. Same-day announcements apply by the close when the corpus recorded them before 16:00 Eastern. After-close filings apply the next session. The builder keeps the previous complete operating table until the later Form 10-Q or 10-K supplies a replacement. [Pinned 8-K corpus](https://github.com/bloopton/8k-Topic-Modelling/blob/06509efe16a16ff6d03868ddff6e8679a60c0695/Data/BAC)

The builder uses reported GAAP diluted EPS without a completed review of one-off adjustments. Rule T uses the pre-2008 comparable rows through FY2006, starting with FY2000 for most signals and FY2002 for the nonperforming-assets comparison. This is shorter than the full calibration decade. Loan comparisons use the average balance reported in the selected financial data, and the provisional business classification requires a filing-text review. None of these choices is certified for the archive.

Before promotion, reconcile the complete 8-K inventory and original exhibits against EDGAR. Confirm acceptance times, early calibration years, accounting and corporate-event revisions, normalization, and filing evidence for the business classification. Keep operating data at their own verified availability dates. Freeze a point-in-time build before generating any outcomes.

## Reproduction

Use a scratch directory with the pinned mirror's `scraped_10k/0000070858` and `scraped_10q/0000070858` contents under `mirror/10-K` and `mirror/10-Q`, including their `log.txt` files. Run `retro/tools/html2rows.py` against the original HTML documents filed between 2005 and 2009. Save the pinned 8-K corpus as `BAC-8k-corpus.txt` in the same scratch directory. The starter generator filters the source tables to this date range and reads only the referenced 8-K records.

```bash
python3 retro/generators/bac/extract_financial_rows.py "$scratch/mirror" "$scratch/financial_rows.json"
python3 retro/generators/bac/gen_bac_0809.py --financial-rows "$scratch/financial_rows.json" \
  --corpus "$scratch/BAC-8k-corpus.txt" --output "$scratch/BAC.json"
git show 5e3098cb3:retro/facts/BAC.json | cmp "$scratch/BAC.json" -
python3 retro/build_bac.py --provisional --out "$scratch/models" --weekly 2008-01-01 2008-12-31
python3 retro/build_bac.py --provisional --out "$scratch/models" --weekly 2009-01-05 2009-12-31
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
