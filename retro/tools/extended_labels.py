#!/usr/bin/env python3
"""HINDSIGHT only. Reconcile returns to daily closes and ex-date cash.

    python3 retro/tools/extended_labels.py VZ --cache retro/.cache

Verify the published house convention with independent bisect lookups. Also
calculate how often an exact calendar anniversary would change a completed
two-year verdict. This diagnostic never changes the stored labels.
"""
import argparse
from bisect import bisect_right
from calendar import monthrange
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import retro_tool as rt
from tools.check_financial_vintages import require
from tools.extended_findings import ff, TICKERS
from tools.replay_staged import use_cache, cache_digests

HORIZONS = {'6m': 6, '1y': 12, '2y': 24, '3y': 36}


def end_date(day, months, calendar=False):
    year, month, d = map(int, day.split('-'))
    extra, rem = divmod(month - 1 + months, 12)
    year, month = year + extra, rem + 1
    cap = monthrange(year, month)[1] if calendar else (28 if month == 2 else 30)
    return f'{year:04d}-{month:02d}-{min(d, cap):02d}'


def history(symbol, through):
    close, cash = rt.fetch_prices(symbol)
    if symbol in ('T', 'VZ', 'EA', 'TMUS'):
        start = '2016-02-18' if symbol == 'TMUS' else '2008-01-01'
        public = json.loads((Path(rt.ROOT) / 'retro' / 'facts' / (symbol + '.json')).read_bytes())
        declarations = sorted(public['dividends'], key=lambda x: x['published'])
        dates = [entry['published'] for entry in declarations]
        chart = rt.chart(symbol)
        for i, (day, amount) in enumerate(cash):
            if not start <= day <= through:
                continue
            j = bisect_right(dates, day) - 1
            require(j >= 0, f'{symbol} missing dividend declaration on {day}')
            row = declarations[j]
            declared = row.get('quarterly', row.get('quarterly_dividend'))
            if symbol == 'T':
                # Independent check of the one 1324:1000 separation in scope.
                scale = 1.324 if day < '2022-04-11' else 1
                require(min(abs(amount - declared), abs(amount * scale - declared)) <= .00051,
                        f'T cash differs on {day}')
                cash[i] = (day, declared / scale)
            else:
                require(abs(amount * rt.split_factor(chart, day) - declared) <= .00051,
                        f'{symbol} cash differs on {day}')
    days = sorted(d for d in close if d <= through)
    require(days[-1] == through, f'{symbol} missing cutoff {through}')

    def horizon(start, end):
        when = days[bisect_right(days, end) - 1]
        dividends = sum(x for d, x in cash if start < d <= when)
        return when, close[when], dividends, (close[when] + dividends) / close[start] - 1

    return close, days, horizon


def held(state, tr, excess):
    return {'CHEAP': tr >= 32.2 or excess > 0,
            'FAIR': abs(excess) <= 15,
            'RICH': tr < 32.2 and excess < 0}[state]


def check(ticker, cache):
    if cache:
        use_cache(cache)
    through = '2026-08-04' if ticker == 'EA' else '2026-12-18'
    close, days, stock = history(ticker, through)
    _, sessions, spy = history('SPY', through)
    chart = rt.chart(ticker)
    base = ff.ARCHIVE / ticker
    dates = sorted(p.parent.name for p in base.glob('20??-??-??/analysis.json'))
    require(dates, f'no starts in {base}')
    require([d for d in days if d >= dates[0]] == [d for d in sessions if d >= dates[0]],
            f'{ticker} check trading calendar')
    counts, moved, changed = Counter(), [], []
    for day in dates:
        folder = base / day
        a = json.loads((folder / 'analysis.json').read_bytes())
        factor = rt.split_factor(chart, day)
        require(abs(a['price'] - close[day] * factor) <= .00501, f'{folder} basis mismatch')
        label = folder / 'outcome.json'
        if day == through:
            require(not label.exists(), f'{folder} unexpected post-delisting data')
            continue
        out = json.loads(label.read_bytes())
        require((day, ticker) == (out['as_of'], out['ticker']), f'{folder} label mismatch')
        expected = {}
        for k, months in HORIZONS.items():
            end = end_date(day, months)
            if end > through:
                continue
            d, price, dividends, tr = stock(day, end)
            btr = spy(day, end)[-1]
            expected[k] = dict(date=d, price=round(price * factor, 2), dividends=round(dividends * factor, 2),
                               total_return_pct=round(100 * tr, 1),
                               benchmark_total_return_pct=round(100 * btr, 1),
                               excess_pct=round(100 * (tr - btr), 1),
                               hurdle_pct=round(100 * (1.15 ** (months / 12) - 1), 1))
            counts[k] += 1
        require(out['horizons'] == expected, f'{folder} mismatched horizon')
        i = bisect_right(days, day)
        j = bisect_right(days, end_date(day, 24))
        k = bisect_right(days, end_date(day, 12))
        late = [close[d] * factor for d in days[k:j]]
        avg = round((sum(late) / len(late) / a['price'] - 1) * 100, 1) if late else None
        peak, dd = a['price'], 0
        for d in days[i:j]:
            price = close[d] * factor
            peak = max(peak, price)
            dd = min(dd, price / peak - 1)
        path = out['within_2y']
        require(path['max_drawdown_pct'] == round(dd * 100, 1)
                and path['return_to_avg_price_m12_m24_pct'] == avg, f'{folder} path mismatch')
        for field, fn in [('low', min), ('high', max)]:
            d = fn(days[i:j], key=close.get)
            require(path[field] == dict(date=d, price=round(close[d] * factor, 2)), f'{folder} bad {field}')
        require(('call_check_2y' in out) == ('2y' in expected), f'{folder} maturity mismatch')
        if '2y' not in expected:
            continue
        h = expected['2y']
        state = a['classification']['price_state']
        hit = held(state, h['total_return_pct'], h['excess_pct'])
        require(hit == out['call_check_2y']['hit'], f'{folder} call mismatch')
        exact = end_date(day, 24, calendar=True)
        if exact <= through:
            d, _, _, tr = stock(day, exact)
            if d != h['date']:
                moved.append(day)
                excess = tr - spy(day, exact)[-1]
                if hit != held(state, round(100 * tr, 1), round(100 * excess, 1)):
                    changed.append(day)
    return dict(ticker=ticker, starts=len(dates), outcomes=len(dates) - int(through in dates),
                horizons=counts, changed_end_dates=len(moved), changed_verdicts=changed,
                sha256=cache_digests(cache or rt.CACHE, (ticker, 'SPY')))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('ticker', choices=TICKERS)
    ap.add_argument('--cache', type=Path)
    args = ap.parse_args()
    print(json.dumps(check(args.ticker, args.cache), indent=2))
