# BAC weekly snapshots between earnings and quarterly filings

Seven snapshots use the dated earnings-call EPS observation and retain the prior publicly available operating comparison. The call EPS appears in the source list and report commentary. The retained operating inputs use the exact prior values from the original release or the archival 10-Q tags. The interim EPS leaves the model's FY estimate, prices, operating signals, and valuation arithmetic at their existing prior-data calculations.

| As-of date | EPS reported | Prior operating comparison |
| --- | ---: | --- |
| 2019-07-26 | Q2 2019 $0.74 | Q1 2019 available from April 29 |
| 2019-10-25 | Q3 2019 $0.56 | Q2 2019 available from July 30 |
| 2020-04-24 and 2020-05-01 | Q1 2020 $0.40 | Q4 2019 available from January 15 |
| 2020-07-24 | Q2 2020 $0.37 | Q1 2020 available from May 4 |
| 2020-10-23 and 2020-10-30 | Q3 2020 $0.51 | Q2 2020 available from July 31 |

For five snapshots the prior comparison is the original 10-Q archival GAAP subset. Its unavailable nonperforming-assets versus average-loans measure retains the existing n/r BASE treatment at 15% weight. The two April and May 2020 snapshots use the original Q4 2019 operating comparison, including the credit rows reported for that quarter. Every snapshot identifies the quarter of its operating comparison. [April 2019 EPS-only precedent](README_2019_BRIDGE.md) · [Archival quarterly methodology](README_REDUCED_CREDIT.md)

The source manifest records the pinned copy of each original 08:30 ET earnings call, its SHA-256, the exact transcript excerpt, and the original results filing's independent before-open acceptance timestamp. The 2019 clocks have minute precision. The five release records are confined to the seven listed dates. [Pinned 2019 filing receipt archive](https://github.com/urbandrei/Earnings_call_project-main/blob/d13978099ed7f452fc5173dbc20e97f583136139/data/coverage/fincall_timing.csv) · [Pinned 2020 filing receipt archive](https://github.com/rajib2k5/earnings-vol-study/blob/033e1c2a8a50897fc9b9062fb978df965cd87ef3/data/derived/events.parquet)

## Reproduce the seven models

Use the reduced-data fact generator documented in `README_REDUCED_CREDIT.md`. Fetch the pinned call copies into your scratch directory under the names `call-2019Q2.txt`, `call-2019Q3.txt`, `call-2020Q1.txt`, `call-2020Q2.txt`, and `call-2020Q3.txt` from `calls_eps_lag.csv`.

```bash
python3 retro/generators/bac/gen_bac_eps_lag.py \
  --base-facts "$scratch/BAC-reduced.json" \
  --transcripts "$scratch" --output "$scratch/BAC-eps-bridge.json"
python3 retro/build_bac.py --provisional --facts "$scratch/BAC-eps-bridge.json" \
  --out "$scratch/lag-models" 2019-07-26 2019-10-25 2020-04-24 2020-05-01 2020-07-24 2020-10-23 2020-10-30
for date in "$scratch/lag-models"/*; do
  python3 retro/retro_tool.py --archive "$scratch/lag-validation" run "$date" || exit
done
```
