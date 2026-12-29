#!/usr/bin/env python3
"""Replay each MS, MRSH or BRK.B snapshot without subsequent facts or quotes.

Run from the root with the original Yahoo price caches. Each rebuild goes to
a temporary directory. The test never reads outcomes or updates the archive.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import copy
from functools import lru_cache
import hashlib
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


def chart_path(folder, symbol):
    return Path(folder) / (symbol.replace('^', '_') + '.json')


def cache_digests(folder, symbols):
    """SHA-256 of the original Yahoo responses, including metadata."""
    return {s: hashlib.sha256(chart_path(folder, s).read_bytes()).hexdigest() for s in symbols}


def use_cache(folder):
    """Use only the supplied Yahoo JSON files for this process, regardless of age."""
    @lru_cache(maxsize=None)
    def offline_chart(symbol):
        path = chart_path(folder, symbol)
        chart = json.loads(path.read_bytes())['chart']['result'][0]
        if chart['meta']['symbol'] != symbol:
            raise ValueError(f'{path} does not contain prices for {symbol}')
        return retro_tool.correct_adr_quotes(symbol, chart)

    retro_tool.chart = offline_chart


RANGES = (
    ('2008-01-01', '2009-12-31'),
    ('2010-01-04', '2013-12-31'),
    ('2014-01-06', '2017-12-29'),
    ('2018-01-01', '2021-12-31'),
    ('2022-01-03', '2026-12-31'),  # open end: each check stops at the series' own last date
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


def perturb(data, ticker, kind):
    """Change one active datum in a private copy. Keep the date and source fixed."""
    if kind == 'quarter':
        current = data['prints'][-1]
        row = current['current'] if ticker == 'MRSH' else current['actual']
        field = 'net_revenue_m' if ticker == 'MS' else 'revenue'
        row[field] += 1
    elif kind == 'annual':
        annual = data['history_vintages'][-1]
        if ticker == 'MRSH':
            eps = annual['eps_normalized']
            eps[max(eps)] += .01
        else:
            rows = annual['fiscal_years']
            row = rows[max(rows)]
            if ticker == 'BRK.B':
                # Shares survive even when the year's EPS is excluded.
                row['shares'] += 1
            elif 'diluted_shares_m' in row:
                # A later MS 10-K can confirm GAAP while an issuer adjustment
                # from the release remains the EPS used for valuation.
                row['diluted_shares_m'] += 1
            else:
                row['diluted_eps'] += .01
    elif kind == 'dividend':
        data['dividends'][-1]['quarterly'] += .01
    else:
        raise ValueError(f'unknown control {kind}')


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
    dates = [d for d in dates if d <= actual[-1]]
    if len(dates) < 989 or dates != actual:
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
            # Run once per newly visible input. Compare against the actual staged
            # model rather than against another output of the same builder.
            inputs = {'quarter': 'prints', 'annual': 'history_vintages'}
            if ticker == 'MRSH':
                inputs['dividend'] = 'dividends'
            for kind, field in inputs.items():
                key = (kind, limited[field][-1]['published'])
                if key in controls:
                    continue
                changed = copy.deepcopy(limited)
                perturb(changed, ticker, kind)
                if rebuild(changed) == expected:
                    raise ValueError(f'{ticker} {date} missed the {key} control')
                controls.add(key)
    counts = Counter(kind for kind, _ in controls)
    print(f'{ticker}: {len(dates)} byte-identical models, active controls {dict(counts)}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ticker', choices=['MS', 'MRSH', 'BRK.B'])
    parser.add_argument('--cache', type=Path, help='Use saved Yahoo responses without refreshing them')
    args = parser.parse_args()
    if args.cache:
        use_cache(args.cache)
        print(cache_digests(args.cache, (args.ticker.replace('.', '-'), '^GSPC')))
    check(args.ticker)
