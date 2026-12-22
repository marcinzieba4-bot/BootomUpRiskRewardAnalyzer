# BlackRock FY2019 archive recovery

Seven observations run from March 6 through April 15, 2020. The fourth-quarter data and dividend are eligible from the March 2 session, following the original February 28 filings. The April 16 earnings call is the upper boundary. The last observation is the April 15 pre-release close. [Original Q1 2020 call date](https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/blob/92bede825857fd49d78f740b00241d301004a8b1/article/4338041-blackrock-inc-blk-ceo-larry-fink-on-q1-2020-results-earnings-call-transcript.txt)

The PNC FY2019 exhibit reproduces BlackRock’s underlying audited financial statements and unaudited selected quarterly data. Direct fourth-quarter revenue, operating income, EPS and diluted shares agree with the available accession-specific XBRL. Both quarters’ total expenses are their revenue less operating income. Q3 2019 and Q3 2018 revenue come from their original consolidated comparative columns and establish the sequential comparison. BlackRock’s FY2019 original MD&A and FY2018 original Form 10-K establish end-of-period AUM of $7,429,633 million and $5,975,818 million. The PNC exhibit also records BlackRock's $3.63 dividend approved January 29. [Original quarterly table](https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/10k_data/10k_2022/004/PNC_0000713676_EX991_20191231_EX-99_excerpt.txt#L87) [Asset-management table](https://github.com/ansa1019/paper/blob/723e59540339800c1db1eb37acc9dc902fa29d94/old/paper_17/report/2019/BLK.txt#L250) [Pinned XBRL facts](https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/data/iterations/fundamentals_20261117/predecessor_raw/CIK0001364742.json)

The originally published Q4 2019 earnings release discloses a $310 million increase in base and securities lending fees and a $139 million increase in performance fees from Q4 2018. FY2018 less first-nine-month consolidated data establishes the prior base of $2,779 million and prior performance fees of $100 million. Applying the issuer’s exact changes gives Q4 2019 base and performance fees of $3,089 million and $239 million, totaling $3,328 million. The original source documents are pinned in the fact sheet. [Exact original fee changes](https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2020/003/BLK_0001364742_EX991_20200115_EX-99_excerpt.txt#L165)

All 701 preceding frozen models reproduce byte-for-byte. The seven new observations pass point-in-time and price checks with zero warnings and reproduce after removal of all later input vintages.

## Reproduction

Save the three pinned sources as `release.txt`, `financials.txt` and `companyfacts.json` using the links above. The generator verifies their SHA-256 digests.

```bash
git show d8f2276ba:retro/facts/BLK.json > "$scratch/BLK-prior.json"
python3 retro/generators/blk/gen_blk_fy2019_recovery.py \
  "$scratch/release.txt" "$scratch/financials.txt" "$scratch/companyfacts.json" \
  --base-facts "$scratch/BLK-prior.json" --out "$scratch/BLK-FY2019.json"
cmp "$scratch/BLK-FY2019.json" retro/facts/BLK.json
python3 retro/build_blk.py --facts "$scratch/BLK-FY2019.json" --out "$scratch/models" --weekly 2020-03-02 2020-04-15
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
