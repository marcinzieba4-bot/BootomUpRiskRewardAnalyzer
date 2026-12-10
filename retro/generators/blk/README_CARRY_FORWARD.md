# BlackRock filing-lag cohorts

These 79 snapshots cover the closed weeks where an earnings event is dated and its operating tables are unavailable at the applicable close. The report names the newer earnings event and identifies the last verified operating quarter, its availability date, and its age. The dashboard and quarterly revenue proxy use that dated quarter. The market statistics use the applicable close, the full-year anchor uses the latest eligible annual filing, and the dividend uses the latest separately observed amount. Where an original release or same-day article distinguishes GAAP headline EPS, it appears as a separate observation outside the inputs to the valuation and operating score.

The candidate inputs were drawn from the frozen original and enhanced BLK source branches. The source ledger records the selected quarter and dated reference model for every week, the eligible full-year anchor, the newer event, and the dated dividend. Pinned source receipts are bundled in the fact sheet. The seven February–April 2023 weeks with reconstructed Q4 2022 operating rows are in the separate FY2022 cohort. April 21, April 28, and May 5 carry that verified Q4 2022 vintage and say when it became available. [Original accession-tagged observations](https://github.com/BolgovAlex/vkr-portfolio-research/blob/a43f2ffb4b5dbd0b58579d40caa5de26c2abc0b9/data/iterations/fundamentals_20261117/predecessor_raw/CIK0001364742.json) [Annual narrative archive](https://github.com/ansa1019/paper/tree/723e59540339800c1db1eb37acc9dc902fa29d94/old/paper_17/report)

These are reduced-data, filing-lag analyses. A dated earlier operating proxy can differ from a fresh earnings dashboard. Unavailable AUM and advisory fee signals retain the house BASE treatment, weighted 35% together or 15% for fees alone. The three April–May 2023 models use the verified Q4 2022 AUM and operating rows. The unavailable diluted shares and quarterly EPS displays remain `n/r` unless a separately sourced headline is available.

## Rebuild

`retro/facts/BLK.json` contains the exact runtime inputs. Use only the dates in the versioned selection ledger for this cohort and write the generated files to a separate directory.

```bash
python3 - "$scratch" <<'PY'
import json
from pathlib import Path
import subprocess
import sys

scratch = Path(sys.argv[1])
ledger = Path('retro/generators/blk/BLK_carry_forward_sources.json')
dates = [row['as_of'] for row in json.loads(ledger.read_text())['snapshots']]
subprocess.run([
    sys.executable, 'retro/build_blk.py', '--facts', 'retro/facts/BLK.json',
    '--out', str(scratch / 'models'), *dates,
], check=True)
PY
for date in "$scratch/models"/*/; do
  python3 retro/retro_tool.py --archive "$scratch/validation-index" run "$date" || exit
done
```
