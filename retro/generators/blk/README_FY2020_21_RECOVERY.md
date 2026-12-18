# BlackRock FY2020 and FY2021 archive recovery

Filing-gated coverage includes February 26 through April 14, 2021 and March 4 through April 12, 2022. Each window begins with the next trading session after the corresponding 10-K filing and ends before the next quarterly earnings call. The weekly schedule records eight and seven observations respectively. [April 2021 call](https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/blob/92bede825857fd49d78f740b00241d301004a8b1/article/4419244-blackrock-inc-blk-ceo-laurence-fink-on-q1-2021-results-earnings-call-transcript.txt) [April 2022 call](https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/blob/92bede825857fd49d78f740b00241d301004a8b1/article/4501204-blackrock-inc-blk-ceo-laurence-fink-on-q1-2022-results-earnings-call-transcript.txt)

The fourth-quarter figures use consistently scoped GAAP operating flows. The original November and February filing accessions supply nine-month and annual figures in the pinned XBRL archive. Subtracting the nine-month observations gives Q4 revenue, operating expenses and operating income. The current-year figures all reconcile to the original annual reports. The same calculation for each comparative year agrees with the preceding Q4 model inputs. The annual MD&A gives both years’ December 31 firmwide assets under management. [Pinned XBRL facts](https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/data/iterations/fundamentals_20261117/predecessor_raw/CIK0001364742.json) [FY2020 annual MD&A](https://github.com/ansa1019/paper/blob/723e59540339800c1db1eb37acc9dc902fa29d94/old/paper_17/report/2020/BLK.txt#L243) [FY2021 annual MD&A](https://github.com/ansa1019/paper/blob/723e59540339800c1db1eb37acc9dc902fa29d94/old/paper_17/report/2021/BLK.txt#L258)

| Current-quarter measure | Q4 2020 | Q4 2021 |
| --- | ---: | ---: |
| Revenue, $m | 4,478 | 5,106 |
| Expenses, $m | 2,630 | 3,067 |
| Operating income, $m | 1,848 | 2,039 |
| Ending AUM, $m | 8,676,680 | 10,010,143 |
| Advisory, administration, lending and performance fees, $m | 3,812 | 4,297 |
| GAAP diluted EPS | $10.02 | $10.63 |
| Quarterly dividend | $4.13 | $4.88 |

The archived earnings releases provide reported Q4 diluted EPS and explicit dollar changes in the two fee categories. Applying each release's changes to the rounded-to-millions original FY2019 Q4 baseline yields the tabled fee amounts. The FY2021 earnings release records the $4.88 dividend declaration. The BlackRock financial statements in the PNC FY2020 exhibit record the $4.13 declaration and were accepted at 13:29:49 Eastern on February 26, 2021. [FY2020 release](https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2021/003/BLK_0001364742_EX991_20210114_EX-99_excerpt.txt) [FY2021 release](https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2022/003/BLK_0001364742_EX991_20220114_EX-99_excerpt.txt) [PNC exhibit and acceptance metadata](https://github.com/aaronH45/Finance2_Final_Project/tree/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/10k_data/10k_2020/004)

The contemporary quarterly share counts remain unavailable in these archives. The affected reports mark the operating EPS presentation check `n/r`. The scenarios, rules, proxy score and valuation use the same inputs as the standard calculation, including reported annual diluted-share history for buybacks. The verification compared every calculated result against a run with the display arithmetic enabled.

## Reproduction

Save the two release excerpts and neighboring metadata as `BLK-release-20210114.txt`, `BLK-release-20210114-metadata.json`, `BLK-release-20220114.txt` and `BLK-release-20220114-metadata.json`. Save the PNC exhibit and neighboring metadata as `PNC-BLK-FY2020-exhibit.txt` and `PNC-BLK-FY2020-metadata.json`. The generator verifies each pinned file's SHA-256 digest.

```bash
git show 2310982c7:retro/facts/BLK.json > "$scratch/BLK-prior.json"
python3 retro/generators/blk/gen_blk_fy2020_21_recovery.py \
  "$scratch" "$scratch/CIK0001364742.json" \
  --base-facts "$scratch/BLK-prior.json" --out "$scratch/BLK-FY2020-21.json"
cmp "$scratch/BLK-FY2020-21.json" retro/facts/BLK.json
python3 retro/build_blk.py --out "$scratch/models" --weekly 2021-02-26 2021-04-14
python3 retro/build_blk.py --out "$scratch/models" --weekly 2022-02-28 2022-04-12
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
