# Bank of America provisional early-2019 bridge

This tranche adds 16 unique weekly dates from January 11 through April 26, 2019. The 2018 tranche already covers the first ISO week of 2019. The builder stops at April 26 because the next complete quarterly table is unavailable. The SEC acceptance archive records the 2019 Q1 10-Q at 16:06:36 Eastern on April 26, so the first session eligible to use that filing would have been April 29. Its financial data do not enter the bridge. [Pinned filing and acceptance index](https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0000070858/filings.tsv)

The original January 16 earnings excerpt supplies Q4 FY2018 diluted EPS of $0.70 and full-year diluted EPS of $2.61. It also reproduces selected Q4 financial details, including exact nonperforming loans, leases and foreclosed properties of $5,244 million and exact average loans and leases of $934,721 million. Until the full comparison bundle is available, the provisional builder retains the last complete Q3 operating table. The original FY2018 10-K covers the statement, exact credit provision, nonperforming assets, average loan denominator and Tier 1 capital together. Its SEC acceptance at 16:38:01 Eastern on February 26 puts that full Q4 bundle into use on February 27. The annual vintage enters on the same date. [Pinned FY2018 exhibit](https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2019/004/BAC_0000070858_EX991_20190116_EX-99_excerpt.txt) and [original FY2018 10-K copy](https://github.com/mrafayaleem/equity-portfolio-prediction/blob/99c174c9aa57664f99d25ab067eeb605cf04dc76/data/scraped_10k/0000070858/0000070858_2019-02-26.html)

The April 16 earnings call is direct contemporaneous evidence of Q1 FY2019 diluted EPS of $0.70. It enters as a dated earnings observation. Models after the call explicitly identify the retained Q4 FY2018 operating table. The earlier archival limitations on interim releases, full SEC event review, business classification, and one-off EPS treatment continue to apply. This provisional tranche does not complete the 2019 retrospective. [Pinned April 16 call transcript](https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/blob/92bede825857fd49d78f740b00241d301004a8b1/article/4254779-bank-of-america-corporation-bac-ceo-brian-moynihan-on-q1-2019-results-earnings-call-transcript.txt)

The quarterly CompanyFacts archive gives GAAP income statement figures but lacks the exact observed nonperforming-asset and average loan measures in the established model. The narrower nonaccrual loans tag and period-end loan balance do not reproduce the two known 2018 source rows. Do not replace these missing operating fields with rounded call commentary, an alternate denominator, an annual comparative released later, or a zero.

## Reproduction

Use `filings_2019_bridge.csv` to fetch the pinned FY2018 report, verify its hash and convert its HTML with `retro/tools/html2rows.py`. Place the parsed file and the matching mirror log in `$scratch/mirror/10-K`, and an empty log in `$scratch/mirror/10-Q`. Save the pinned FY2018 exhibit as `$scratch/BAC-FY2018-EX99.1.txt` and save the April 16 transcript as `$scratch/2019-04-16.txt`.

```bash
python3 retro/generators/bac/extract_financial_rows.py "$scratch/mirror" "$scratch/financial_rows.json" \
  --start 2019-01-01 --end 2019-04-26
git show 82c28c291:retro/facts/BAC.json > "$scratch/BAC-through-2018.json"
python3 retro/generators/bac/gen_bac_2019_bridge.py --base-facts "$scratch/BAC-through-2018.json" \
  --financial-rows "$scratch/financial_rows.json" --filing-manifest retro/generators/bac/filings_2019_bridge.csv \
  --acceptance-index retro/generators/bac/acceptance_2019_bridge.tsv --call-calendar retro/generators/bac/calls_2019_bridge.csv \
  --call "$scratch/2019-04-16.txt" --exhibit "$scratch/BAC-FY2018-EX99.1.txt" --output "$scratch/BAC-extended.json"
cmp "$scratch/BAC-extended.json" retro/facts/BAC.json
python3 retro/build_bac.py --provisional --out "$scratch/models" --weekly 2019-01-07 2019-04-26
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
