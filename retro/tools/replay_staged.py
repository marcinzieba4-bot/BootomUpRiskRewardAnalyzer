#!/usr/bin/env python3
"""Replay each MS, MRSH or BRK.B snapshot without subsequent facts or quotes.

Run from the root with the original Yahoo price caches. Each rebuild goes to
a temporary directory. The test never reads outcomes or updates the archive.
"""
import argparse
from contextlib import redirect_stdout
import copy
from functools import lru_cache
import importlib
import io
import json
from pathlib import Path
import sys
import tempfile

RETRO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RETRO))
import retro_tool
from build_acn import load_series, weekly_dates

RANGES = (
    ('2008-01-01', '2009-12-31'),
    ('2010-01-04', '2013-12-31'),
    ('2014-01-06', '2017-12-29'),
    ('2018-01-01', '2021-12-31'),
    ('2022-01-03', '2026-12-11'),
)


def visible(value, date):
    return not isinstance(value, dict) or value.get('published', '') <= date


def truncate(value, date):
    """Prune dated list entries and dictionary members, including source IDs."""
    if isinstance(value, list):
        return [truncate(item, date) for item in value if visible(item, date)]
    if isinstance(value, dict):
        return {key: truncate(item, date) for key, item in value.items() if visible(item, date)}
    return value


def check(ticker):
    builder = importlib.import_module('build_' + ticker.replace('.', '').lower())
    retro_tool.chart = lru_cache(maxsize=None)(retro_tool.chart)
    facts = json.loads(Path(builder.FACTS).read_text(encoding='utf-8'))
    engine = Path(builder.ENGINE).read_text(encoding='utf-8')
    prices = load_series(ticker.replace('.', '-'))
    spx = load_series('^GSPC')
    series = RETRO.parent / 'staging' / 'retrospective' / ticker
    dates = [d for start, end in RANGES
             for d in weekly_dates(start, end, sorted(prices), facts['prints'])]
    actual = sorted(p.parent.name for p in series.glob('????-??-??/model.py'))
    if len(dates) != 989 or dates != actual:
        raise ValueError(f'{ticker} calendar differs: {sorted(set(dates) ^ set(actual))[:12]}')

    controls = set()
    with tempfile.TemporaryDirectory() as work:
        for date in dates:
            expected = (series / date / 'model.py').read_bytes()
            limited = truncate(facts, date)
            stock = {d: q for d, q in prices.items() if d <= date}
            market = {d: q for d, q in spx.items() if d <= date}

            def rebuild(data):
                with redirect_stdout(io.StringIO()):
                    builder.build(date, data, stock, market, engine, Path(work))
                f = Path(work) / date / 'model.py'
                output = f.read_bytes()
                f.unlink()
                return output

            if rebuild(limited) != expected:
                raise ValueError(f'{ticker} {date} changed when future records were removed')
            latest = max(limited['prints'], key=lambda p: p['published'])
            key = latest['published']
            if key not in controls:
                # A newly available quarter must affect its first eligible snapshot.
                changed = copy.deepcopy(limited)
                current = changed['prints'][-1]
                row = current['current'] if ticker == 'MRSH' else current['actual']
                field = 'net_revenue_m' if ticker == 'MS' else 'revenue'
                row[field] += 1
                if rebuild(changed) == expected:
                    raise ValueError(f'{ticker} {date} missed the {key} revenue control')
                controls.add(key)
    print(f'{ticker}: {len(dates)} byte-identical models, {len(controls)} active revenue controls')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ticker', choices=['MS', 'MRSH', 'BRK.B'])
    check(parser.parse_args().ticker)
