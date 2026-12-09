# Bank of America 2014–2017 provisional extension

The third tranche adds 208 unique weekly dates, from January 10, 2014 through December 29, 2017. The December 31, 2013 model already covers the first ISO week of 2014. It preserves the first 314 models. Four annual vintages and 16 complete quarterly comparison tables come from pinned copies of original SEC documents. The filings' revenue, pretax income and income tax identities reconcile to their source rows. The comparison tables report the loan denominator as average loans and leases. Source availability is the first trading session after the listed filing date where the submission-level acceptance time is unavailable. The FY2017 10-K was filed in 2018 and supplies no inputs for this batch. [Pinned original filing archive](https://github.com/mrafayaleem/equity-portfolio-prediction/tree/99c174c9aa57664f99d25ab067eeb605cf04dc76/data)

The 16 in-period calls give explicit public event times and exact issuer-reported quarterly EPS. Where no earlier original release establishes the figure, the earliest observation is the confirmed 08:30 Eastern earnings call. The archived earnings exhibit for Q4 2014 adds $0.36 full-year diluted EPS from its 07:01:30 Eastern acceptance. The Q4 2016 exhibit adds $1.50 full-year diluted EPS from its 06:47:06 Eastern acceptance. The Q4 2015 exhibit record confirms acceptance at 06:51:37 Eastern, and the transcript supplies the exact quarterly figure. The excerpt and verified call passages do not establish its exact full-year diluted EPS, so that figure enters with the later 10-K. The FY2013 annual EPS also waits for its 10-K. Operating comparisons still use the most recent complete dated filing table rather than borrowing later values. [Pinned transcript archive](https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/tree/92bede825857fd49d78f740b00241d301004a8b1/article) and [pinned earnings exhibit archive](https://github.com/aaronH45/Finance2_Final_Project/tree/84ef3a2856e0661a297ac843cdbd03f60a61a842/data)

The quarterly dividend moves from $0.01 to $0.05 as of the October 15, 2014 call, which confirms the increase. The $0.075 and $0.12 rates enter at the conservative availability boundary of the original 10-Qs dated August 1, 2016 and July 31, 2017. Earlier announcement dates for those changes require independently archived declarations. The SEC event inventory, full exhibit tables, guidance changes, settlement and accounting amendments, one-off EPS treatment, and durability evidence remain incomplete. The build remains provisional.

## Reproduction

Use `filings_1417.csv` to fetch the pinned originals, verify hashes, and prepare the 10-K and 10-Q rows as described for 2010–2013. Use `calls_1417.csv` to fetch each exact archived transcript into `$scratch/calls` under its ISO call date. Copy the January 2015, 2016 and 2017 BAC `EX991` excerpt and metadata pairs from the pinned exhibit archive into `$scratch/exhibits`, retaining their original basenames. Exhibits from other years fall outside this batch.

```bash
python3 retro/generators/bac/extract_financial_rows.py "$scratch/mirror" "$scratch/financial_rows.json" \
  --start 2014-01-01 --end 2017-12-31
git show f3479f402:retro/facts/BAC.json > "$scratch/BAC-1013.json"
python3 retro/generators/bac/gen_bac_1417.py --base-facts "$scratch/BAC-1013.json" \
  --financial-rows "$scratch/financial_rows.json" --filing-manifest retro/generators/bac/filings_1417.csv \
  --call-calendar retro/generators/bac/calls_1417.csv --call-dir "$scratch/calls" \
  --exhibit-dir "$scratch/exhibits" --mirror "$scratch/mirror" --output "$scratch/BAC-extended.json"
git show eb82b1542:retro/facts/BAC.json | cmp "$scratch/BAC-extended.json" -
python3 retro/build_bac.py --provisional --out "$scratch/models" --weekly 2014-01-06 2017-12-31
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
