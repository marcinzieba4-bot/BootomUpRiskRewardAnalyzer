# BlackRock July 2026 release recovery

This reduced-data tranche covers July 16, 24 and 31, 2026. BlackRock's archived Q2 release rows establish GAAP revenue, operating expenses, operating income, diluted EPS and the two fee categories for both comparison periods. The release acceptance was July 15 at 06:33:30 Eastern. The contemporaneous Zacks article was published July 15 at 10:30 Eastern. The weekly sample begins at the next trading close. [Archived release rows](https://github.com/changshoufeng0609-cmd/nocap/blob/4ec265664eaaac0a74efcb1d5f8e6407878260e0/data/snapshot/pr_facts/BLK/0001193125-26-304013.jsonl) [Zacks article preserved in the weekly news archive](https://github.com/Webhose/financial-news-dataset/blob/12bc98283df6fd5edc9751e079ebdec2121b4cf7/Datasets/Financial%20and%20Economic%20News_positive_20260719072616.zip)

Current AUM uses the article's $15,344.62 billion, retaining its $0.01 billion reporting precision. The prior-year AUM uses $12,527.590 billion as published in the July 15, 2025 release. Testing the current value at both endpoints of its $5 million rounding range produced identical Rule T signals, valuation and rendered reports. GAAP quarterly diluted EPS is $12.19 versus $10.19. The operating-EPS cross-check is marked n/r because the July archive lacks the quarterly diluted-share denominator. That cross-check is a display calculation outside the scoring and valuation. [Original Q2 2025 release copy](https://github.com/EtharaLabs/kang-samples/blob/904ed14cb1bd04edc8b9a41f144d7a80a1afa9e7/09364735-0529-5109-a5c5-805270e95aa7/environment/data/press_releases/blk_2025-07-15_8-k.txt)

The three models pass the normal price, point-in-time, classifier and sequential-comparison checks. Truncating financial and market data before the August 6 filing reproduced all new model bytes. The 690 earlier models in this input lineage build byte-for-byte, and all 717 previously frozen input sets match the existing publication manifest.

Download the archived release rows and news archive to an input folder as `BLK-2026-07-15-release.jsonl` and `Webhose-20260719.zip`. Run the following in a checkout with the builder. The generators verify the archival file hashes.

```bash
git show 02f1d86e0:retro/facts/BLK.json > "$scratch/BLK-prior.json"
python3 retro/generators/blk/gen_blk_july_2026.py "$scratch" \
  --base-facts "$scratch/BLK-prior.json" --out "$scratch/BLK-July.json"
cmp "$scratch/BLK-July.json" retro/facts/BLK.json
python3 retro/build_blk.py --facts "$scratch/BLK-July.json" \
  --out "$scratch/models" --weekly 2026-07-15 2026-07-31
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
