# BlackRock reduced-data filing cohorts for 2019–2023

These draft inputs cover 155 previously uncovered weeks across the 15 Q1–Q3 filing windows from 2019 through 2023. Each window begins on the first trading session after the original filing date and ends on the last trading session before the next earnings release. The evidence ledger records the 15 filing accessions, the exact source rows and the earnings date used to stop each window. [Pinned original accession-tagged observations](https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/data/iterations/fundamentals_20261117/predecessor_raw/CIK0001364742.json)

Current and year-ago quarterly revenue, operating expenses, operating income, diluted EPS and diluted shares use the same original filing accession. The preceding-quarter revenue comparison uses the preceding original filing. For Q1 the preceding Q4 comparison uses both years' original annual less nine-month revenue, except that Q4 2018 uses the already frozen original row. Annual valuation anchors use the established original annual records. The cash dividend uses the documented historical ex-date and the rate available at the start of the corresponding filing window. [Pinned annual MD&A archive](https://github.com/ansa1019/paper/tree/723e59540339800c1db1eb37acc9dc902fa29d94/old/paper_17/report) [BlackRock historical dividends](https://finance.yahoo.com/quote/BLK/history/)

Quarterly AUM and advisory fees are marked `n/r` where they remain unavailable. Those signals retain their existing thresholds and weights and receive the existing BASE score for an unavailable observation. They represent 35% of the proxy score in 14 of the 15 quarterly cohorts. The Q3 2023 original filing image supplies exact firmwide AUM for both comparison periods. Its unavailable fee signal represents 15%. Forecast classification and scenario probabilities can be sensitive to these scores. The individual price scenarios and Ratio B still use the standard GAAP and price inputs. Each model and report carries the applicable coverage limitation. [Archived 2023 Q3 original table image and transcription](https://github.com/ai92-github/ParseExtract/blob/54f6e09a66d66a6981c3dcb3da30d7775e06123b/output_examples.md#L407)

## Rebuild

The evidence ledger preserves values in the original document's units. Monetary XBRL values are in dollars and weighted-average shares are raw shares. The builder converts monetary fields to millions with its usual rules.

```bash
git show 2310982c7:retro/facts/BLK.json > "$scratch/BLK-prior.json"
python3 retro/generators/blk/gen_blk_gaap_alternative.py \
  --base-facts "$scratch/BLK-prior.json" --out "$scratch/BLK-gaap.json"
cmp "$scratch/BLK-gaap.json" retro/facts/BLK.json
python3 - "$scratch" <<'PY'
import json
from pathlib import Path
import subprocess
import sys

scratch = Path(sys.argv[1])
ledger = Path('retro/generators/blk/BLK_gaap_quarter_sources.json')
dates = [date for row in json.loads(ledger.read_text())['tranches']
         for date in row['eligible_friday_or_exchange_week_end']]
subprocess.run([
    sys.executable, 'retro/build_blk.py', '--facts', str(scratch / 'BLK-gaap.json'),
    '--out', str(scratch / 'models'), *dates,
], check=True)
PY
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
