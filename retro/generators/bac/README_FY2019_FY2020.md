# Bank of America provisional FY2019 and FY2020 windows

The FY2019 window adds 14 weekly observations from January 16 through April 14, 2020. The original FY2019 Exhibit 99.1 was accepted at 06:46:08 Eastern on January 15. It supplies the complete consolidated GAAP operating table, average loans and leases, nonperforming loans, leases and foreclosed properties, the standardized CET1 ratio, and the annual results used in this window. The next Q1 earnings event was April 15 at 08:30 Eastern. The operating table for that quarter remains unverified. [Original FY2019 exhibit](https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2020/004/BAC_0000070858_EX991_20200115_EX-99_excerpt.txt) and [Q1 2020 call cutoff](https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/blob/92bede825857fd49d78f740b00241d301004a8b1/article/4337821-bank-of-america-corporations-bac-ceo-brian-moynihan-on-q1-2020-results-earnings-call.txt)

The FY2020 window adds 12 weekly observations from January 20 through April 9, 2021. The original FY2020 Exhibit 99.1 was accepted at 06:45:43 Eastern on January 19. The builder retains the previously frozen January 20 effective date for that complete operating and annual table. April 12–14 can use that table for an explicit daily build. The April 16 snapshot already represents the same ISO week and uses the Q1 release of April 15. [FY2020 acceptance metadata](https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2021/004/BAC_0000070858_EX991_20210119_EX-99_metadata.json), [original FY2020 exhibit](https://github.com/nssy2000/ARP_Citibank_NS/blob/b611fee18b1bb35bd87d164abf1d731df36f4ff6/docs/bank_of_america/CY2020-Q4/bac-4q20-press-release.html) and [Q1 2021 call cutoff](https://github.com/personal-coding/Stock-Earnings-Call-Transcript-Natural-Language-Processing/blob/92bede825857fd49d78f740b00241d301004a8b1/article/4419320-bank-of-america-corporations-bac-ceo-brian-moynihan-on-q1-2021-results-earnings-call.txt)

Each Q4 model uses a separate exact Q3 revenue comparison from its original 10-Q vintage for the preceding period's growth. The generator verifies each exact accession, filed and accepted timestamps, July–September quarter dates and preceding-quarter agreement with the Q4 statement. The two Q3 revenue anchors contribute only their year-over-year comparison. The unbuilt weekly gaps are April 29, 2019 through January 14, 2020, and April 15, 2020 through January 19, 2021. The pinned Finance2 collection has no 2019 or 2020 BAC Q1–Q3 earnings exhibits. [2019 Q3 filing facts](https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0000070858/2019/0000070858-19-000057.tsv.gz) and [2020 Q3 filing facts](https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0000070858/2020/0000070858-20-000071.tsv.gz)

The FY2019 annual vintage keeps the existing convention of excluding FY2010's nonpositive reported diluted EPS from growth and P/E calculations.

## Reproduction

Place the pinned FY2019 exhibit text in `$scratch/sources/BAC-FY2019-excerpt.txt`. Save its metadata and the linked FY2020 acceptance metadata from the same directory as `20200115-metadata.json` and `20210119-metadata.json`, respectively. In the same local directory, save the two pinned transcripts as `2020-04-15-call.txt` and `2021-04-15-call.txt`. Save the two compressed Q3 filing facts under their original names, together with the linked filing index as `filings.tsv`. The generator verifies the original content hashes and relevant exact accession and period fields. [FY2019 acceptance metadata](https://github.com/aaronH45/Finance2_Final_Project/blob/84ef3a2856e0661a297ac843cdbd03f60a61a842/data/8k_2020/004/BAC_0000070858_EX991_20200115_EX-99_metadata.json) and [filing index](https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0000070858/filings.tsv)

```bash
git show 1ce8ea69e:retro/facts/BAC.json > "$scratch/BAC-through-2021-2024.json"
python3 retro/generators/bac/gen_bac_fy2019_fy2020.py \
  --base-facts "$scratch/BAC-through-2021-2024.json" \
  --sources "$scratch/sources" --output "$scratch/BAC-extended.json"
cmp "$scratch/BAC-extended.json" retro/facts/BAC.json
python3 retro/build_bac.py --provisional --out "$scratch/models" --weekly 2020-01-15 2020-04-14
python3 retro/build_bac.py --provisional --out "$scratch/models" 2021-01-20 --weekly 2021-01-25 2021-04-09
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
