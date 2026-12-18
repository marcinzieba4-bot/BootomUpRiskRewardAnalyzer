# BlackRock predecessor 2024 Q1 and Q2

Twenty weekly observations use the original consolidated values from the final two BlackRock predecessor 10-Qs. The issuer in each filing is CIK `0001364742`. The comparable columns refer to the prior-year quarter as reported in each of these filings. [Pinned original income statements and MD&A](https://github.com/shreya-b7/earnings-nlp/blob/566861047ea17d9d4f743fb60695b5bb606d5937/mda_texts.csv)

| Source quarter | Accession | Acceptance ET | Eligible from | Weekly observations |
| --- | --- | --- | --- | --- |
| Q1 2024 | `0000950170-24-054148` | May 7, 2024 at 12:07:25 | May 8 | May 10 to July 12, 2024 |
| Q2 2024 | `0000950170-24-091706` | August 6, 2024 at 15:57:51 | August 7 | August 9 to October 10, 2024 |

The windows begin the first trading day after filing. The July 15 and October 11 release dates stop the windows. The October 11 Form 8-K is under successor CIK `0002012383`. October 10 represents the final pre-release close in that ISO week. The April release to May filing, July release to August filing, and October release to November filing intervals lack verified earnings supplements. [Predecessor filing dates](https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/data/release_v1/identity/source_submissions_new/CIK0001364742.json) [Successor filing catalog](https://github.com/changshoufeng0609-cmd/nocap/blob/4ec265664eaaac0a74efcb1d5f8e6407878260e0/data/snapshot/facts.sqlite)

The exact fee measure sums reported investment advisory, administration fees and securities lending revenue with reported investment advisory performance fees. Accession-specific XBRL confirms consolidated revenue, operating income, diluted EPS, weighted-average diluted shares, pretax income and income tax expense in both quarter columns. Operating expense equals revenue less operating income. Q4 2023 and Q4 2022 revenue anchor the first sequential comparison. Each is the corresponding full-year figure minus nine-month revenue from the two filings public by February 23, 2024. [Pinned exact XBRL facts](https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/data/iterations/fundamentals_20261117/predecessor_raw/CIK0001364742.json)

The builder scopes the recovered original quarter tables to the two new windows. All 681 earlier snapshots reproduce byte-for-byte, including the independent exact comparative anchor for the November 2024 tranche. All 20 snapshots pass point-in-time and price checks with zero warnings and reproduce after removal of later inputs.

## Reproduction

Use the three pinned source files as `mda_texts.csv`, `companyfacts.json` and `submissions.json`. The source generator checks each file hash before reading the records.

```bash
git show ce1c81fc5:retro/facts/BLK.json > "$scratch/BLK-prior.json"
python3 retro/generators/blk/gen_blk_2024_predecessor.py \
  "$scratch/mda_texts.csv" "$scratch/companyfacts.json" "$scratch/submissions.json" \
  --base-facts "$scratch/BLK-prior.json" --out "$scratch/BLK-2024.json"
cmp "$scratch/BLK-2024.json" retro/facts/BLK.json
python3 retro/build_blk.py --facts "$scratch/BLK-2024.json" --out "$scratch/models" --weekly 2024-05-08 2024-07-12
python3 retro/build_blk.py --facts "$scratch/BLK-2024.json" --out "$scratch/models" --weekly 2024-08-07 2024-10-10
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
