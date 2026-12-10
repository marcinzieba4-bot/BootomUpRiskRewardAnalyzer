# BlackRock October 2026 earnings-release bridge

This reduced-data tranche contains October 15, 23 and 30, 2026. BlackRock's Q3 Exhibit 99.1 was accepted before the October 14 market open at 06:39:21 ET. The first snapshot follows the existing next-trading-session schedule. November 4's 10-Q vintage remains distinct.

Two archived transcriptions cite the October 14 issuer release. One pins the original accession and note 3, with 164.5 million diluted weighted-average shares including Subco, and the precise GAAP revenue, operating income and fees. The other quotes the original end-of-period AUM of $15,488,263 million, GAAP EPS of $10.57 and individual GAAP expense components totaling $5,424 million. The Q3 2025 comparison retains the prior issuer release as published. The archives' October 18 and 28 filenames identify when they recorded the October 14 rows. The model's specific date lint allowance applies to those citation filenames. [Shares and fee transcription](https://github.com/chenyan159/investment/blob/0ad92728e0c41713b1e919d9a6f5c95d0c7b2a4b/分析报告/公司情景投资决策/备份/BLK_2026-10-28T09_46_24-07_00-72d7c89d25/BLK_经营情景市场状态投资决策_2026-10-28.md) [AUM and GAAP transcription](https://github.com/shaoxyz/financial-reports-for-kids/blob/10137eddf28f87253f9cc84a2b39bb4271d75829/outputs/financial-reports/2026-10-18-BlackRock.html) [Accession timing ledger](https://github.com/alexhubenthal/sec-8k-product-extraction/blob/e6d710e1174d0abe34531a95f791c9e1511ba82c/output/filings_processed.csv)

Save those pinned archive files as `Q3-2026-chen-corroboration.md`, `Q3-2026-shao-corroboration.html` and `Q3-2026-release-clock.csv` in scratch. The generator verifies each file's hash and reads the cited rows directly.

```bash
git show ce1c81fc5:retro/facts/BLK.json > "$scratch/BLK-base.json"
python retro/generators/blk/gen_blk_october_2026.py "$scratch" --base-facts "$scratch/BLK-base.json" --out "$scratch/BLK-draft.json"
cmp "$scratch/BLK-draft.json" retro/facts/BLK.json
python retro/build_blk.py --facts "$scratch/BLK-draft.json" --out "$scratch/models" --weekly 2026-10-14 2026-10-30
```

All three models passed the point-in-time and price validator and reproduced after removal of later financial and price data. All 681 earlier models also rebuilt byte-for-byte.
