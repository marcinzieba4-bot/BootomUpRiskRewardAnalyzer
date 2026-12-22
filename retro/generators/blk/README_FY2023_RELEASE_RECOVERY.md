# BlackRock Q4 FY2023 release recovery

This reduced-data tranche contains 13 observations from January 19 through April 11, 2024. The January 12 earnings release establishes the Q4 figures. The preceding Q3 cohort uses January 11 for that ISO week, so this tranche starts in the following week. April 11 is the last close before the April 12 earnings call. [Original January release excerpt](https://github.com/dholdaway/AI-Web-Scraper/blob/9d4bfeff24174d1776d2dafe28e134f316fef3a3/ollama_crawler/cve_results/CVE-2024-51304/secondary_content/blk_secondary.txt#L462) [January call archive](https://github.com/Ngafney/garda-spring26/blob/c207d258165d9626cf027b34e41d6ebb62761430/amir/transcripts/blackrock/2023/Q4/BLK_2024-01-12_Q4.txt) [April call archive](https://github.com/Ngafney/garda-spring26/blob/c207d258165d9626cf027b34e41d6ebb62761430/amir/transcripts/blackrock/2024/Q1/BLK_2024-04-12_Q1.txt)

The original GAAP table gives Q4 revenues of $4,631 million and $4,337 million, operating income of $1,585 million and $1,427 million, diluted EPS of $9.15 and $8.29, diluted weighted-average shares of 150.2 million and 151.8 million, and ending firmwide AUM of $10,008,995 million and $8,594,485 million. The release also gives the $5.10 declared quarterly dividend. Current and year-ago quarterly expenses use reported revenue minus operating income. The preceding Q3 comparison uses the original Q3 FY2023 filing accession `0000950170-23-059279`. [GAAP table](https://github.com/dholdaway/AI-Web-Scraper/blob/9d4bfeff24174d1776d2dafe28e134f316fef3a3/ollama_crawler/cve_results/CVE-2024-51304/secondary_content/blk_secondary.txt#L694) [Comparative Q3 tagged data](https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/data/iterations/fundamentals_20261117/predecessor_raw/CIK0001364742.json)

The release reports FY2023 GAAP revenue, operating income, diluted EPS and the rounded 150.7 million annual diluted shares. These reported figures extend the prior filed history. The builder uses the later 10-K vintage starting February 26. The report shows a consolidated revenue bridge and marks the operating EPS display check `n/r` before then, when the fiscal fee breakdown and tax rate are unavailable. [Annual disclosure archive](https://github.com/ansa1019/paper/blob/723e59540339800c1db1eb37acc9dc902fa29d94/old/paper_17/report/2023/BLK.txt)

The quarterly fee-growth comparator is `n/r` and uses the established Rule T BASE score at its regular 15% weight. Earnings, valuation, AUM and other signals use their independently verified values. The chronology guard selects the controlling annual and quarterly records for each observation.

## Reproduction

Save the pinned release as `BLK-release-20240112.txt` and the tagged data as `CIK0001364742.json`. The generator verifies their SHA-256 digests.

```bash
git show b9d8263a4:retro/facts/BLK.json > "$scratch/BLK-prior.json"
python3 retro/generators/blk/gen_blk_fy2023_release_recovery.py \
  "$scratch/BLK-release-20240112.txt" "$scratch/CIK0001364742.json" \
  --base-facts "$scratch/BLK-prior.json" --out "$scratch/BLK-FY2023-release.json"
cmp "$scratch/BLK-FY2023-release.json" retro/facts/BLK.json
python3 retro/build_blk.py --out "$scratch/models" --weekly 2024-01-16 2024-04-11
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
