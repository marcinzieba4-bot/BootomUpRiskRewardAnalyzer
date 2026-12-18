# BAC archival XBRL with an unavailable credit comparison

This reduced-data batch adds 69 weekly drafts from original tagged 10-Q accessions. Each window starts at the first trading session after the archived after-close acceptance of its filing. A window ends before the next earnings report or the week already represented by a frozen snapshot. The current and comparable quarter use the same accession throughout. The original source tables are preserved in an independent archive. [Archived filing inventory](https://github.com/SkeieDK/finance-archive/blob/5c9bc147e8b4538ac3f62c8e4b1f9b4c3971849f/obs/sec/0000070858/filings.tsv)

| Quarter | Accession | First weekly model | Last weekly model | Weeks |
|---|---|---|---|---:|
| Q1 2019 | `0000070858-19-000026` | 2019-05-03 | 2019-07-16 | 12 |
| Q2 2019 | `0000070858-19-000042` | 2019-08-02 | 2019-10-15 | 12 |
| Q3 2019 | `0000070858-19-000057` | 2019-11-01 | 2020-01-10 | 11 |
| Q1 2020 | `0000070858-20-000023` | 2020-05-08 | 2020-07-15 | 11 |
| Q2 2020 | `0000070858-20-000040` | 2020-07-31 | 2020-10-13 | 12 |
| Q3 2020 | `0000070858-20-000071` | 2020-11-06 | 2021-01-15 | 11 |

The statements reconcile consolidated net revenue to net interest income plus noninterest income. The 2019 provision tags reconcile exactly to revenue less noninterest expense and pretax income. The same identity supplies the 2020 provision from the three available same-accession GAAP rows. Diluted EPS and weighted-average diluted shares come from the tagged quarters. The previous-quarter revenue comes from the earlier eligible quarterly source. Capital return uses the latest eligible dividend declaration in the tagged filing.

The original consolidated nonperforming-assets and average-loan series are unavailable in these tags. The comparison remains at its existing 15% weight, displays `n/r`, and receives the engine's BASE score of 2 for an unavailable signal. The preperiod Rule T thresholds retain their original inputs. The capital ratio is also `n/r` and display only. Each model and analysis carries the reduced-data label. The reports disclose the missing credit comparison alongside the available provision-for-credit-losses signal.

The seven unsupported ISO weeks begin July 22 and October 21, 2019 and April 20, April 27, July 20, October 19 and October 26, 2020. These weeks fall between an earnings release and the eligible 10-Q. They need a separate source treatment. Price histories and all modeled facts remain bounded by the snapshot date.

## Reproduce the drafts

Place `filings.tsv` and the six accession-keyed `.tsv.gz` blobs from the pinned archive in the scratch source directory. Use the `2019/` and `2020/` subdirectories of `obs/sec/0000070858` in the archive for the relevant years. The generator verifies each file by SHA-256. Run it from the repository root with this branch's frozen `retro/facts/BAC.json`.

```bash
python3 retro/generators/bac/gen_bac_reduced_credit.py \
  --base-facts retro/facts/BAC.json --sources "$scratch/sources" \
  --output "$scratch/BAC-reduced.json"
for range in '2019-04-29 2019-07-16' '2019-07-30 2019-10-15' '2019-10-29 2020-01-10' \
             '2020-05-04 2020-07-15' '2020-07-31 2020-10-13' '2020-11-02 2021-01-15'; do
  read -r start end <<< "$range"
  python3 retro/build_bac.py --provisional --facts "$scratch/BAC-reduced.json" --out "$scratch/models" --weekly "$start" "$end"
done
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```

All 69 drafts pass the standard validator, including the as-traded close check. All 69 rebuild byte for byte with later financial and market data removed. The extended builder reproduces all 812 previously frozen models through 2024 byte for byte. All 912 existing model files retain their frozen hashes.
