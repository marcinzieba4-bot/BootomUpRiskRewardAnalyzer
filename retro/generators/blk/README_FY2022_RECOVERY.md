# BlackRock FY2022 filing-gated recovery

Seven observations run from March 3 to April 13, 2023. The filing gate is February 27, the first exchange session after the February 24 annual filing. April 13 is the last close before the April 14 Q1 earnings call. [Archived April earnings call](https://github.com/Pzlipzli/Conference_Call_Analysis/blob/8af140503edfd1e2f6facaf726a1bf724c8a8900/bloomberg_dataset/BLK/BLK_23_04_14_1930.txt)

Original GAAP annual and nine-month tags in accessions `0000950170-23-004343` and `0000950170-22-022155` give $4,337 million in Q4 revenue, $2,910 million in expenses and $1,427 million in operating income by subtraction. The Q4 comparative flows independently reconcile with the prior tranche. The original annual report provides $8,594,485 million in ending AUM and full-year diluted EPS of $33.97. The reported quarterly dividend basis moves from $4.88 to $5.00 at the independently observed March 6 ex-dividend date. [Archived tagged statements](https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/data/iterations/fundamentals_20261117/predecessor_raw/CIK0001364742.json) [Annual MD&A archive](https://github.com/ansa1019/paper/blob/723e59540339800c1db1eb37acc9dc902fa29d94/old/paper_17/report/2022/BLK.txt) [Market dividend data](https://query1.finance.yahoo.com/v8/finance/chart/BLK)

Quarterly fee growth is `n/r` and receives the established BASE score at its regular 15% weight. The current Q4 diluted EPS and share count are `n/r` as display fields. Annual reported EPS and share history drive the valuation and buyback inputs. Testing confirmed the exported valuation results are identical with the optional EPS display on and off.

## Reproduction

Supply the pinned CompanyFacts file and a Yahoo BLK chart cache containing the March 6, 2023 dividend event. The generator verifies the CompanyFacts checksum and the dividend event.

```bash
git show 09cb0f2ad:retro/facts/BLK.json > "$scratch/BLK-prior.json"
python3 retro/generators/blk/gen_blk_fy2022_recovery.py \
  "$scratch/CIK0001364742.json" "$scratch/BLK.json" \
  --base-facts "$scratch/BLK-prior.json" --out "$scratch/BLK-FY2022.json"
cmp "$scratch/BLK-FY2022.json" retro/facts/BLK.json
python3 retro/build_blk.py --out "$scratch/models" --weekly 2023-02-27 2023-04-13
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
