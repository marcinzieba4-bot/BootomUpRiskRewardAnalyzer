#!/usr/bin/env python3
"""Check the October 2019 Deutsche Telekom ADR quotes against two archived price pages.

Pass the unmodified Yahoo JSON cache and the saved DTEGY Macrotrends HTML
as positional files. Optionally add --dt with the Dynatrace HTML capture.
The HTML pages have a rolling history. No web access or outcomes needed.
"""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import retro_tool


def prices(page):
    items = re.findall(r'\{"d":"\d{4}-\d{2}-\d{2}","o":[^}]+\}', page.read_text(encoding='utf-8'))
    series = {}
    for row in map(json.loads, items):
        d = row['d']
        series[d] = dict(open=row['o'], high=row['h'], low=row['l'], close=row['c'],
                         volume=round(row['v'] * 1_000_000))
    if not series:
        raise ValueError(f'No daily bars in {page}')
    return series


def bars(chart):
    quotes = chart['indicators']['quote'][0]
    offset = chart['meta']['gmtoffset']
    return {datetime.fromtimestamp(t + offset, timezone.utc).date().isoformat():
            {k: quotes[k][i] for k in ('open', 'high', 'low', 'close', 'volume')}
            for i, t in enumerate(chart['timestamp'])}


def verify(cache, page, dt=None):
    original = json.loads(cache.read_bytes())['chart']['result'][0]
    if original['meta']['symbol'] != 'DTEGY':
        raise ValueError('Expected DTEGY market data')
    before = bars(original)
    after = bars(retro_tool.correct_adr_quotes('DTEGY', original))
    actual = prices(page)
    other = prices(dt) if dt else None
    with open(HERE / 'adr_october_2019.csv', encoding='utf-8', newline='') as f:
        dates = {row['date'] for row in csv.DictReader(f)}
    if not dates <= actual.keys() or len(dates) != 12:
        raise ValueError('The reference page must include all 12 affected sessions')
    for day in dates:
        if actual[day] != after[day]:
            raise ValueError(f'{day} DTEGY bar mismatch')
        if other and any(abs(before[day][k] - other[day][k]) > .00501
                         for k in ('open', 'high', 'low', 'close')):
            raise ValueError(f'{day} original feed differs from DT, check for a provider correction')
    for d in before.keys() - dates:
        if before[d] != after[d]:
            raise ValueError(f'Unexpected edit on {d}')
    shared = after.keys() & actual.keys()
    for d in shared:
        if abs(after[d]['close'] - actual[d]['close']) > .00501:
            raise ValueError(f'Check DTEGY close on {d}')
    print(f'{len(dates)} corrected bars and {len(shared)} overlapping daily closes verified')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cache', type=Path)
    ap.add_argument('page', type=Path)
    ap.add_argument('--dt', type=Path)
    verify(**vars(ap.parse_args()))
