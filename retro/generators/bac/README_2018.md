# Bank of America 2018 provisional extension

The 2018 tranche adds 53 unique weekly dates from January 5 through December 31. The December 31 model covers ISO week 2019-W01. Begin a subsequent 2019 weekly build on Monday, January 7, while admitting source facts from their documented availability dates. The FY2018 Q4 earnings release of January 16, 2019 and the FY2018 annual report of February 26 fall beyond this tranche and supply no inputs.

The original FY2017 10-K and FY2018 Q1–Q3 10-Qs supply the four complete comparison tables. The annual report also extends the historical fiscal-year vintage. The selected GAAP income statement rows reconcile to reported revenue and pretax and net income. Use the first trading session after filing for their precise table inputs because the archived original documents lack independently verified SEC acceptance timestamps. The Q1 filing distinguishes prospective revenue-recognition and hedge-accounting adoptions from retrospective changes in pension and cash-flow presentation. Its printed comparatives enter with the filing rather than on the stated January 1 adoption date. [Pinned original filing archive](https://github.com/mrafayaleem/equity-portfolio-prediction/tree/99c174c9aa57664f99d25ab067eeb605cf04dc76/data)

The original January 17, 2018 earnings exhibit, accepted at 06:55 Eastern, supplies Q4 FY2017 diluted EPS of $0.20 and full-year EPS of $1.56. The model uses the reported EPS pending a qualified review of adjustments, including the Tax Act. The 08:30 Eastern earnings calls supply exact Q1–Q3 diluted EPS of $0.62, $0.63 and $0.66. The previous operating table applies until the next complete filing is available. [Pinned FY2017 exhibit](https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2018/005/BAC_0000070858_EX991_20180117_EX-99_excerpt.txt) and [pinned call archive](https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/tree/92bede825857fd49d78f740b00241d301004a8b1/article)

The archived July 30 10-Q documents the July 26 declaration of a $0.15 quarterly common dividend and the June 28 authorization of approximately $20.6 billion of repurchases following CCAR. Both enter from the conservative filing boundary, July 31. The authorization is disclosure context and does not change the historical share-count rule. Original interim releases, full SEC event and amendment coverage, EPS normalization and durability evidence remain incomplete. The tranche is provisional and includes no outcomes.

## Reproduction

Use `filings_2018.csv` to fetch the pinned originals, verify hashes, and prepare the 10-K and 10-Q row files as for the previous tranche. Save the original FY2017 excerpt as `$scratch/BAC-FY2017-EX99.1.txt`. Use `calls_2018.csv` to fetch the three pinned calls under `$scratch/calls` by ISO call date. Only the files dated within 2018 enter this wave.

```bash
python3 retro/generators/bac/extract_financial_rows.py "$scratch/mirror" "$scratch/financial_rows.json" \
  --start 2018-01-01 --end 2018-12-31
git show eb82b1542:retro/facts/BAC.json > "$scratch/BAC-1417.json"
python3 retro/generators/bac/gen_bac_2018.py --base-facts "$scratch/BAC-1417.json" \
  --financial-rows "$scratch/financial_rows.json" --filing-manifest retro/generators/bac/filings_2018.csv \
  --call-calendar retro/generators/bac/calls_2018.csv --call-dir "$scratch/calls" \
  --exhibit "$scratch/BAC-FY2017-EX99.1.txt" --mirror "$scratch/mirror" --output "$scratch/BAC-extended.json"
git show 82c28c291:retro/facts/BAC.json | cmp "$scratch/BAC-extended.json" -
python3 retro/build_bac.py --provisional --out "$scratch/models" --weekly 2018-01-01 2018-12-31
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
