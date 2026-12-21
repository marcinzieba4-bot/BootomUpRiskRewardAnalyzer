#!/usr/bin/env python3
"""Hindsight only. Compare the archived calls with alternative assumptions.

Run extended_review.py T sensitivity --cache retro/.cache --details > /tmp/T.json
then extended_scorecard.py T /tmp/T.json [--check]. Never imported by builders.
"""
import argparse
from collections import Counter
import json
from math import sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.check_financial_vintages import require
from tools.extended_labels import held
from tools.extended_review import ARCHIVE, RANGES, TICKERS
from tools.financial_sensitivity import summarize
from retro_tool import price_state

NAMES = {
    'signals_bear': 'BEAR cutoffs', 'signals_xbull': 'XBULL cutoffs',
    'strict_bear': 'Five operating scores at BEAR', 'flat_shares': 'Flat shares',
    'no_dividend': 'Zero forecast dividend', 'pe_5y': 'Five-year P/E',
    'gaap_positive': 'All positive GAAP years', 'last_usable_eps': 'Last usable EPS',
    'reported_growth': 'Reported revenue growth', 'no_margin_guide': 'No margin guide',
    'reported_eps': 'Reported earnings', 'chart_pe': 'Vendor P/E basis',
    'no_guide': 'Remove guidance', 'exclude_amortization': 'Exclude amortization',
}


def ranks(values):
    """Average one-based ranks, including a tie group for infinite ratios."""
    counts = Counter(values)
    rank, offset = {}, 0
    for value, n in sorted(counts.items()):
        rank[value] = offset + (n + 1) / 2
        offset += n
    return [rank[x] for x in values]


def spearman(x, y):
    require(len(x) == len(y), 'Unmatched samples')
    mean = (len(x) + 1) / 2
    a, b = ([r - mean for r in ranks(values)] for values in (x, y))
    divisor = sqrt(sum(i*i for i in a) * sum(i*i for i in b))
    return sum(i*j for i, j in zip(a, b)) / divisor if divisor else None


def read_archive(ticker):
    root = ARCHIVE / ticker
    result = {}
    last = None
    for path in sorted(root.glob('????-??-??/analysis.json')):
        day = path.parent.name
        a = json.loads(path.read_bytes())
        state = a['classification']['price_state']
        require((a['ticker'], a['as_of']) == (ticker, day), f'Wrong archive at {day}')
        label = path.parent / 'outcome.json'
        if (ticker, day) == ('EA', '2026-08-04'):
            require(not label.exists(), 'EA final close has no return path')
            outcome = {'horizons': {}}
        else:
            outcome = json.loads(label.read_bytes())
            require((outcome['ticker'], outcome['as_of']) == (ticker, day), f'Wrong label at {day}')
        horizon = outcome['horizons'].get('2y')
        require(bool(horizon) == bool(outcome.get('call_check_2y')), f'Incomplete label at {day}')
        m = a['metrics']
        r = dict(day=day, state=state, first=state != last, price=a['price'], metrics=m,
                 tier=a['legacy_signal_short'], proxy=m['proxy_composite'], ratio=float(m['ratio_b']),
                 conservative=m['cons_return_2yr'], prices={k: v['price'] for k, v in m['scenarios'].items()})
        if horizon:
            r.update(tr=horizon['total_return_pct'], excess=horizon['excess_pct'],
                     hit=outcome['call_check_2y']['hit'])
            require(horizon['hurdle_pct'] == 32.2 and held(state, r['tr'], r['excess']) == r['hit'],
                    f'Cannot reproduce baseline call on {day}')
        result[day] = r
        last = state
    require(result, f'No staged dates for {ticker}')
    return result


def variants(archive, replay):
    require(set(replay['details']) == set(replay['variants']) and replay['details'], 'Missing variants')
    for key, rows in replay['details'].items():
        require([r['day'] for r in rows] == list(archive), f'Date coverage differs for {key}')
        require(summarize(rows) == replay['variants'][key]['total'], f'Stale totals for {key}')
        states = {}
        for r in rows:
            a = archive[r['day']]
            base = r['base']
            require(all(base[k] == a[k] for k in ('prices', 'tier', 'state', 'proxy'))
                    and base['epp'] == a['metrics']['epp'] and base['gap'] == a['metrics']['adj_gap'],
                    f"Cannot reproduce {key} baseline on {a['day']}")
            states[a['day']] = r['test']['state']
        yield NAMES.get(key, key), states


def downside(archive):
    """Use the lowest price solely for the numerator of Ratio B. Keep all other inputs fixed."""
    states = {}
    moved = []
    count = 0

    def tier(ratio):
        return 'BUY' if ratio < .75 else 'ACCUMULATE' if ratio < 1.10 else 'WATCHLIST' if ratio < 1.75 else 'AVOID'

    for day, a in archive.items():
        p, sc, m = a['price'], a['prices'], a['metrics']
        states[day] = a['state']
        if min(sc.values()) >= sc['BEAR']:
            continue
        count += 1
        up = (sc['BULL'] - p) / p

        def evaluate(low):
            rb = round(((p - low) / p) / up, 2) if up > 0 else float('inf')
            st = price_state(rb, m['epp_gap_pct'], m['adj_gap'], m['cons_return_2yr'], m['valuation'])
            return st, tier(rb), rb

        old = evaluate(sc['BEAR'])
        require(old == (a['state'], a['tier'], a['ratio']), f'Downside check failed on {day}')
        alt = evaluate(min(sc.values()))
        states[day] = alt[0]
        if old[:2] != alt[:2]:
            moved.append([f'[{day}]({day}/report.txt)', f'{old[2]:.2f}', f'{alt[2]:.2f}',
                          old[1], alt[1], old[0], alt[0]])
    return count, states, moved


def table(header, rows):
    return '\n'.join('| ' + ' | '.join(map(str, r)) + ' |'
                     for r in [header, ['---'] + ['---:'] * (len(header) - 1), *rows])


def rank_row(name, sample):
    values = []
    for field in ('price', 'proxy', 'ratio', 'conservative'):
        rho = spearman([r[field] for r in sample], [r['tr'] for r in sample])
        values.append(f'{rho:+.3f}' if rho is not None else '—')
    return [name, len(sample), *values]


def compare(name, sample, states):
    gain = loss = changed = hits = 0
    for r in sample:
        alt = states[r['day']]
        y = held(alt, r['tr'], r['excess'])
        hits += r['hit']
        changed += alt != r['state']
        gain += y and not r['hit']
        loss += r['hit'] and not y
    net = gain - loss
    return [name, len(sample), hits, hits + net, changed, gain, loss, f'{net:+d}' if net else '0']


def unconditional(name, sample):
    totals = [sum(held(state, r['tr'], r['excess']) for r in sample) for state in ('CHEAP', 'FAIR', 'RICH')]
    return [name, len(sample), sum(r['hit'] for r in sample), *totals]


def render(ticker, replay):
    rows = read_archive(ticker)
    require(replay['ticker'] == ticker and replay['n'] == len(rows), 'Wrong sensitivity file')
    cases = dict(variants(rows, replay))
    require(len(cases) == len(replay['details']), 'Duplicate sensitivity names')
    count, lower, moved = downside(rows)
    if count:
        cases['Lowest scenario for downside'] = lower
    sample = [r for r in rows.values() if 'hit' in r]
    require(sample, 'No completed starts')
    first = [r for r in sample if r['first']]
    periods = [(start[:4] + '–' + end[2:4], [r for r in sample if start <= r['day'] <= end])
               for start, end in RANGES]
    require(sum(len(part) for _, part in periods) == len(sample), 'Unassigned start')
    periods = [(name, part) for name, part in periods if part]
    path = f'../../../retro/generators/{ticker.lower()}/sensitivity.py'
    out = [
        f'# {ticker} | Two-year tests of the weekly calls',
        f'**Hindsight only.** [Findings](FINDINGS.md) · [Sensitivity definitions]({path}) · '
        '[Audit](../../../retro/extended_checks.md) · [Calculation](../../../retro/tools/extended_scorecard.py)',
        f"Of {len(rows):,} starts, **{len(sample):,}** from {sample[0]['day']} through {sample[-1]['day']} "
        f"have two-year outcomes. The remaining {len(rows)-len(sample):,} have no verdict. "
        'Every alternative faces the same realized prices, cash payments and SPY returns. '
        'The original forecasts and labels remain fixed.',
        '## Which inputs ranked subsequent returns?',
        'Each number is a Spearman rank correlation with the stock’s two-year total return. '
        'A positive sign means larger readings tended to precede higher returns. Lower entry prices '
        'and lower downside relative to upside (Ratio B) would ordinarily favor a negative sign. '
        'Proxy is the operating score. Conservative is the forecast two-year return including estimated cash. '
        'Ties share ranks, including infinite ratios. A dash means no variation.',
        table(['Starts', 'N', 'Entry price', 'Proxy', 'Ratio B', 'Conservative'],
              [rank_row('All weeks', sample), rank_row('First week of each run', first),
               *[rank_row(name, part) for name, part in periods]]),
        'A run starts when the archived CHEAP, FAIR or RICH label changes, including the first observation. '
        'Each run contributes its first week even if a different rule would move the start. '
        'This limits repetition. Nearby runs can still share much of their return path. '
        'Price levels and business mix drift over time, so inspect the periods alongside the pooled figures.',
        '## How many verdicts changed?',
        'CHEAP passes by clearing the compounded 15% annual hurdle or beating SPY. '
        'RICH must miss the hurdle and lag SPY. FAIR must finish within 15 percentage points of SPY. '
        'The archive uses one-decimal returns and a two-year hurdle of 32.2%. The tests overlap, '
        'so a new state can have the same verdict. A pass measures whether the state met its return test. '
        'It does not establish that the price estimate was accurate.',
        '### Would a constant call have done as well?',
        'Each comparison column shows the number of passes if every entry had received that single state. '
        'These controls reveal periods when market direction alone could explain a high pass count. '
        'The three tests have different thresholds and the counts can overlap.',
        table(['Starts', 'N', 'Original', 'Always CHEAP', 'Always FAIR', 'Always RICH'],
              [unconditional('All weeks', sample), unconditional('First week of each run', first),
               *[unconditional(name, part) for name, part in periods]]),
        '### Reading the alternative tests',
        'Original and Test count passes. Moved counts changed states. Gained and Lost count switches '
        'between failure and success. Net equals Gained minus Lost. Rows include dates when the input '
        'was unavailable or unchanged. Each row compares a separate alternative with the original. Some combine related changes. Never add rows together.',
    ]
    header = ['Alternative', 'N', 'Original', 'Test', 'Moved', 'Gained', 'Lost', 'Net']
    for title, part in [('All completed weeks', sample), ('First weeks of original runs', first)]:
        out.extend([f'### {title}', table(header, [compare(name, part, states) for name, states in cases.items()])])
    if count:
        out.extend(['## When BASE was below BEAR',
                    f'On {count} of {len(rows)} dates the lowest dollar forecast was below the named '
                    'BEAR case. The alternative uses the lowest price solely for downside in Ratio B, '
                    'keeping BULL, the floor, conservative return and valuation gap fixed. '
                    f'On {len(moved)} dates this changes a tier or state.'])
        if moved:
            out.append(table(['Date', 'Ratio B', 'Test ratio', 'Tier', 'Test tier', 'State', 'Test state'], moved))
    out += ['## Did the result persist across entry periods?',
            'Each row groups by the date of the decision. Periods with no completed calls are omitted. '
            'These retrospective comparisons use overlapping entries and many alternatives. '
            'They cannot establish a superior rule for future observations.']
    for name, states in cases.items():
        by_period = [compare(period, part, states) for period, part in periods]
        out.extend([f'### {name}', table(['Period', *header[1:]], by_period)])
    return '\n\n'.join(out) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ticker', choices=TICKERS)
    parser.add_argument('replay', type=Path, help='JSON from extended_review.py sensitivity --details')
    parser.add_argument('--check', action='store_true', help='Verify the staged diagnostic text')
    args = parser.parse_args()
    content = render(args.ticker, json.loads(args.replay.read_bytes()))
    if args.check:
        path = ARCHIVE / args.ticker / 'DIAGNOSTICS.md'
        require(path.read_text(encoding='utf-8') == content, f'{path} differs from calculation')
        print(f'{args.ticker} two-year scorecard matches')
    else:
        print(content, end='')


if __name__ == '__main__':
    main()
