# BlackRock February to April 2025 bridge

This reduced-data tranche contains six weeks from February 28 through April 4, 2025. The latest complete quarter is Q4 2024. The fiscal 2024 10-K was accepted at 15:59:36 ET on February 25. The first frozen observation is at the February 28 close. The next week keeps its existing April 11 Q1 print. [Filing clocks](https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0002012383/filings.tsv)

For 2024 and the 2023 comparison, quarterly GAAP revenue, expenses and operating income and the two fee figures are full-year figures less nine-month figures. The February filing reports exact AUM for both year-end dates. The contemporary January 15 issuer excerpt gives the quarterly GAAP diluted EPS pair. [Original 10-K](https://github.com/EtharaLabs/kang-samples/blob/904ed14cb1bd04edc8b9a41f144d7a80a1afa9e7/09364735-0529-5109-a5c5-805270e95aa7/environment/data/sec_filings/10-k/blk_2024_10-k.txt) [Original 10-Q](https://github.com/EtharaLabs/kang-samples/blob/904ed14cb1bd04edc8b9a41f144d7a80a1afa9e7/09364735-0529-5109-a5c5-805270e95aa7/environment/data/sec_filings/10-q/blk_2024q3_10-q.txt) [Original EPS excerpt](https://github.com/ssadh123/timmermann_lab/blob/dbe7c77454de078ec61253f4c85e163b407b49b9/bloomberg-logic/snippets/0000950170-25-005629.txt)

The fourth quarter diluted share average assumes calendar-day weighting. Subtract the first nine months' share-days from the full year's share-days and divide by 92. The 2024 calculation gives 157.032920 million, which rounds to the printed 157.0 million. All reconstructed Q4 2024 figures were compared with the subsequent April release. Models use the already-published February and earlier inputs. [Annual share tags](https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0002012383/2025/0000950170-25-026584.tsv.gz) [Nine-month share tags](https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0002012383/2024/0000950170-24-122256.tsv.gz) [Later verification release](https://github.com/EtharaLabs/kang-samples/blob/904ed14cb1bd04edc8b9a41f144d7a80a1afa9e7/09364735-0529-5109-a5c5-805270e95aa7/environment/data/press_releases/blk_2025-04-11_8-k.txt)

Save the linked inputs as `FY2024-10-K.txt`, `Q3-2024-10-Q.txt`, `Q4-2024-release-excerpt.txt`, `FY2024-tagged.tsv`, `Q3-2024-tagged.tsv`, `Q1-2025-release-cross-check-only.txt` and `filings.tsv` in scratch. Decompress the share tag files. The generator verifies each exact archive hash.

```bash
git show 2ef42d162:retro/facts/BLK.json > "$scratch/BLK-base.json"
python retro/generators/blk/gen_blk_february_2025.py "$scratch" --base-facts "$scratch/BLK-base.json" --out "$scratch/BLK-draft.json"
cmp "$scratch/BLK-draft.json" retro/facts/BLK.json
python retro/build_blk.py --facts "$scratch/BLK-draft.json" --out "$scratch/models" --weekly 2025-02-25 2025-04-04
```

All six models passed point-in-time and price validation and reproduced after removal of later financial and price data. All 684 earlier frozen models rebuilt byte-for-byte.
