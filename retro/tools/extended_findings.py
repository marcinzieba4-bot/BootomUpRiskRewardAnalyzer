#!/usr/bin/env python3
"""HINDSIGHT only. Generate or verify six companies' post-freeze findings.

    python3 retro/tools/extended_findings.py T --check
    python3 retro/tools/extended_findings.py EA --rows

The first 16 tables follow the MS / BRK.B / MRSH study. The last two give
each first observed quarter and each change of price state a single start.
These diagnostics still overlap. Only the two-year chains are disjoint within
a chain. The last available EA close has no path and no outcome file.
"""
import argparse
from itertools import groupby
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import financial_findings as ff
from tools.check_financial_vintages import constants, require

TICKERS = ('TTWO', 'TMUS', 'VZ', 'T', 'DTEGY', 'EA')


def read_row(folder):
    ticker, day = folder.parent.name, folder.name
    a = json.loads((folder / 'analysis.json').read_bytes())
    inputs = constants((folder / 'model.py').read_text(encoding='utf-8'))
    require(day == a['as_of'] == inputs['AS_OF'] and ticker == a['ticker'] == inputs['TICKER'],
            f'{folder} mismatched input')
    path = folder / 'outcome.json'
    if (ticker, day) == ('EA', '2026-08-04'):
        require(not path.exists(), f'{folder} no post-entry close')
        o = dict(horizons={})
    else:
        o = json.loads(path.read_bytes())
        require(o['as_of'] == day and o['ticker'] == ticker, f'{folder} mismatched outcome')
    quarter = inputs['LATEST']['quarter']
    if ticker == 'DTEGY':
        # The ECB rate changes daily. Show the euro EPS being translated so
        # a new vintage can be distinguished from a currency move.
        eps = inputs['EPS_NORM']
        anchor = f"FY{max(eps)} €{eps[max(eps)]:.2f}"
    else:
        fy = re.search(r'FY\d{4}E?', inputs.get('EPS_LABEL', ''))
        year = fy.group() if fy else 'FY' + str(max(inputs['EPS_NORM']))
        anchor = f"{year} ${inputs['EPP_TODAY_EPS']:.2f}"
    return ff.observation(day, a, o, quarter, anchor)


def tables(rows):
    yield from ff.tables(rows)
    for name, key in [('First start per print', 'quarter'), ('First start per state run', 'state')]:
        fresh = [next(group) for _, group in groupby(rows, key=lambda r: r[key])]
        groups = [(state, [r for r in fresh if r['state'] == state]) for state in ff.STATES]
        yield ff.summary_table(name, [*groups, ('All', fresh)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ticker', choices=TICKERS)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true', help='compare all Markdown tables in order')
    mode.add_argument('--rows', action='store_true', help='dump the derived observations as JSON')
    args = parser.parse_args()
    base = ff.ARCHIVE / args.ticker
    rows = [read_row(d) for d in sorted(base.glob('20??-??-??'))]
    require(rows, f'no observations in {base}')
    if args.rows:
        print(json.dumps(rows, indent=2))
        return
    blocks = list(tables(rows))
    if args.check:
        saved = (base / 'FINDINGS.md').read_text(encoding='utf-8')
        require([line for line in saved.splitlines() if line.startswith('|')] == '\n'.join(blocks).splitlines(),
                f'{args.ticker} FINDINGS.md differs from the computed tables')
        print(f'{args.ticker}: {len(rows)} starts, {len(blocks)} tables match')
    else:
        print('\n\n'.join(blocks))


if __name__ == '__main__':
    main()
