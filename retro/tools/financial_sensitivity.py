#!/usr/bin/env python3
"""One-at-a-time valuation sensitivities for the staged MS, BRK.B and MRSH weeks.

    python3 retro/tools/financial_sensitivity.py MS --cache retro/.cache
    python3 retro/tools/financial_sensitivity.py BRK.B --cache retro/.cache --json
    python3 retro/tools/financial_sensitivity.py MRSH --cache retro/.cache --details

Use --cache to pin the original Yahoo responses. Each week's model supplies
its fixed inputs. Recompute the P/E distribution, low multiples and current
percentile with the issuer's builder. Check the original numbers, report,
price state and legacy tier before running the alternatives through the same
engine and classifier. Outcomes and the index are never read. Results go
only to stdout. Without --cache the normal Yahoo refresh policy applies.

Class moves count CHEAP / FAIR / RICH changes. Tiers count changes in the
legacy Ratio B signal. Proxy, scenarios and EPP count weeks with a change
in the proxy score, any scenario price or the floor, respectively. All
denominators include unaffected dates. Use --details for individual dates.
Tests are separate. The two signal extremes bound the five data signals while
leaving the theme, forward growth, scenario prices and EPP inputs alone.
Holding shares flat removes the historical net buyback contribution to BASE.
EPS tests recalculate P/E, growth and the rollover anchor together. The GAAP
test skips nonpositive EPS years only for EPS and P/E, retaining sales and
shares. For MRSH, positive_gaap keeps adjusted EPS where GAAP is nonpositive.
The expense_base test sets that signal to score 2. The expense_drop test
removes it and scales the remaining weights to sum to one.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import importlib
import io
import json
from pathlib import Path
import statistics
import sys

RETRO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RETRO))
import retro_tool as rt
from build_acn import load_series, minus_years, weekly_dates
from tools.check_financial_vintages import constants
from tools.replay_staged import RANGES, cache_digests, truncate, use_cache


def signal_stress(g, case):
    """Override only the observations or weights used for scoring."""
    signals = g['SIGNALS']
    if len(signals) != 6 or signals[-1][0] != g['THEME_SIGNAL_NAME']:
        raise ValueError('Check the five data signals and theme before stressing them')
    if case in ('signals_bear', 'signals_xbull'):
        column = 2 if case == 'signals_bear' else 5
        for i, row in enumerate(signals[:-1]):
            signals[i] = (*row[:6], row[column], *row[7:])
    elif case == 'strict_bear':
        # Tied Rule T cutoffs can score above BEAR even at the BEAR value.
        # Move only ties beyond BASE, by one calibration step. Leave theme fixed.
        if g['TICKER'] != 'DTEGY':
            raise ValueError('Strict stress uses Deutsche Telekom calibration units')
        for i, row in enumerate(signals[:-1]):
            _, unit, bear, base, _, _, _, higher, _ = row
            value = bear
            if bear == base:
                step = 10 if unit.startswith('bp') else 1
                value = base - step if higher else base + step
            signals[i] = (*row[:6], value, *row[7:])
    elif case in ('expense_base', 'expense_drop', 'margin_base'):
        name = 'Net margin change' if case == 'margin_base' else 'Expense growth less revenue'
        i, = [idx for idx, row in enumerate(signals) if row[0] == name]
        row = signals[i]
        if case == 'expense_drop':
            # Spread the weight over the other five signals in their original proportions.
            weights = g['WEIGHTS']
            g['WEIGHTS'] = [0 if j == i else w / (1 - weights[i]) for j, w in enumerate(weights)]
        else:
            signals[i] = (*row[:6], row[3], *row[7:])  # BASE threshold, score 2


def classify(engine, tax, inputs, case):
    g = inputs.copy()
    report = io.StringIO()
    with redirect_stdout(report):
        exec(engine[0], g)
        signal_stress(g, case)
        exec(engine[1], g)
    if case == 'strict_bear':
        scores = [g['score_signal'](r[6], *r[3:6], r[7]) for r in g['SIGNALS']]
        if scores != [1, 1, 1, 1, 1, 2]:
            raise ValueError(f'Unexpected DTEGY stress scores {scores}')
    result = g['RESULT']
    q = rt.retro_classify(dict(result, report=report.getvalue()), g['PIT_PROFILE'], tax)
    if (q['_rb'], q['_adj'], q['_cons']) != (result['ratio_b'], result['adj_gap'], result['cons_return_2yr']):
        raise ValueError(f"{inputs['AS_OF']} {case} classifier disagrees with engine")
    prices = {k: v['price'] for k, v in result['scenarios'].items()}
    return dict(state=q['price_state'], tier=result['signal_short'], epp=result['epp'],
                proxy=result['proxy_composite'], ratio_b=result['ratio_b_fmt'], gap=result['adj_gap'],
                prices=prices, anchor=g['EPP_TODAY_EPS']), report.getvalue()


def operating_eps(facts, day, years):
    """Convert original annual operating earnings ($m) to as-of Class B EPS."""
    ratio = facts['old_ratio']
    if 'split' in facts and facts['split']['published'] <= day:
        ratio *= facts['split']['factor']
    eps = {}
    for year in years:
        row = facts['operating_earnings'][str(year)]
        if row['published'] > day or any(facts['sources'][s]['published'] > day for s in row['sources']):
            raise ValueError(f'{day} FY{year} operating earnings unavailable')
        eps[year] = row['operating_earnings'] * 1_000_000 / row['shares'] / ratio
    return eps


def variants(builder, facts, inputs, prices, spx, factor):
    day, ticker = inputs['AS_OF'], inputs['TICKER']
    eps = inputs['EPS_NORM']
    years = sorted(set(eps) | set(inputs.get('EPS_EXCLUDED', {})))
    if ticker == 'MS':
        history = builder.annual_history(facts, day)
        ends = [(history[y]['fiscal_end'], y) for y in range(min(years) - 1, max(years) + 1)]
    else:
        vintage = max((v for v in facts['history_vintages'] if v['published'] <= day), key=lambda v: v['published'])

    def valuation(series, window=10):
        """Keep revenue and share histories intact, even when removing an EPS year."""
        if not series or min(series.values()) <= 0 or not series.keys() <= set(years):
            raise ValueError(f'{ticker} {day} invalid earnings history')
        anchor = series[max(series)]
        excluded = set(years) - set(series)
        cutoff = minus_years(day, window)
        quotes = {d: p for d, p in prices.items() if cutoff < d <= day}
        if ticker == 'MS':
            market = builder.price_fields(day, quotes, spx, ends, series, anchor)
        elif ticker == 'BRK.B':
            market = builder.price_fields(day, quotes, spx, series, max(years), excluded, factor)
        else:
            # Exclude loss-year prices only from P/E. Keep the staged 52-week data.
            quotes = {d: p for d, p in quotes.items() if int(d[:4]) not in excluded}
            market = builder.market(day, quotes, spx, series, anchor, max(years) + 1)
        if market['CURRENT_PRICE'] != inputs['CURRENT_PRICE']:
            raise ValueError(f'{ticker} {day} price or share basis differs')
        fields = {k: market[k] for k in ('PE_PCTL', 'PE_NOW_PCTL', 'YEARLY_MIN_PE')}
        return dict(fields, EPS_NORM=series, EPP_TODAY_EPS=anchor)

    if any(inputs[k] != v for k, v in valuation(eps).items()):
        raise ValueError(f'{ticker} {day} P/E replay differs. Check price vintage and share basis.')
    yield 'pe_5y', valuation(eps, 5)
    shares = inputs['SHARES_HIST']
    yield 'flat_shares', dict(SHARES_HIST=dict.fromkeys(shares, shares[max(shares)]))
    yield 'signals_bear', {}
    yield 'signals_xbull', {}
    if ticker == 'MS':
        # FY2012 enters only after the positive continuing EPS is public.
        yield 'omit_fy12', valuation({y: x for y, x in eps.items() if y != 2012 or x != .02})
        # The same 10-K gives EPS excluding the debt valuation adjustment.
        ex_dva = {**eps, 2012: history[2012]['ex_dva_eps']} if eps.get(2012) == .02 else eps
        yield 'ex_dva_fy12', valuation(ex_dva)
        gaap = {y: history[y]['diluted_eps'] for y in years if history[y]['diluted_eps'] > 0}
        yield 'gaap', valuation(gaap)
        changes = {}
        if inputs['LATEST']['net_revenue_m'] < 0:
            # The Q4 FY2007 contraction exceeds 100%. Stress the growth assumption
            # alone with the then-public full-year comparison. Keep the Q4 signals.
            rev = inputs['REVENUE_HIST']
            y = max(rev)
            growth = round(builder.pct(rev[y], rev[y - 1]), 1)
            changes = dict(FWD_GUIDE=(growth, growth), FY_REVENUE_B=rev[y] * (1 + growth / 100))
        yield 'annual_if_negative', changes
    elif ticker == 'BRK.B':
        op = operating_eps(facts, day, years)
        yield 'operating', valuation(op)
        # Keep the original treatment of FY2017 tax reform in the second test.
        yield 'operating_2018', valuation({**eps, **{y: x for y, x in op.items() if y >= 2018}})
        year17 = vintage['fiscal_years'].get('2017')
        if year17:
            ratio = facts['old_ratio'] * facts['split']['factor']
            changes = valuation({**eps, 2017: year17['eps'] / ratio})
        else:
            changes = {}
        yield 'include_fy17', changes
        yield 'margin_base', {}
    else:
        # Continuing GAAP EPS throughout, first excluding loss years, then
        # retaining the issuer-adjusted figure only where GAAP is nonpositive.
        gaap = {int(y): row['eps'] for y, row in vintage['years'].items() if row['eps'] > 0}
        yield 'gaap', valuation(gaap)
        yield 'positive_gaap', valuation({**eps, **gaap})
        yield 'expense_base', {}
        yield 'expense_drop', {}


def summarize(rows):
    changed = [r for r in rows if r['base']['state'] != r['test']['state']]
    moves = Counter(r['base']['state'] + '->' + r['test']['state'] for r in changed)
    return dict(n=len(rows), classes=len(changed), moves=dict(moves),
                first=changed[0]['day'] if changed else None, last=changed[-1]['day'] if changed else None,
                tiers=sum(r['base']['tier'] != r['test']['tier'] for r in rows),
                proxy=sum(r['base']['proxy'] != r['test']['proxy'] for r in rows),
                scenarios=sum(r['base']['prices'] != r['test']['prices'] for r in rows),
                epp=sum(r['base']['epp'] != r['test']['epp'] for r in rows))


def run(ticker, cache=None, details=False):
    if cache is not None:
        use_cache(cache)
    builder = importlib.import_module('build_' + ticker.replace('.', '').lower())
    facts = json.loads(builder.FACTS.read_text(encoding='utf-8'))
    tax = rt.load_taxonomy()
    source = builder.ENGINE.read_text(encoding='utf-8')
    # Pause just after SIGNALS and WEIGHTS have been defined. Each execution
    # creates fresh lists, so a change cannot carry into the next test.
    cut = source.index('\nCONS_SIGNALS =')
    engine = [compile(part, str(builder.ENGINE), 'exec') for part in (source[:cut], source[cut:])]
    symbol = ticker.replace('.', '-')
    prices, spx = load_series(symbol), load_series('^GSPC')
    chart = rt.chart(symbol)
    periods = {start[:4] + '-' + end[2:4]: weekly_dates(start, end, sorted(prices), facts['prints'])
               for start, end in RANGES}
    actual = sorted(p.parent.name for p in builder.OUT.glob('????-??-??/model.py'))
    periods = {name: [d for d in dates if d <= actual[-1]] for name, dates in periods.items()}
    days = [d for dates in periods.values() for d in dates]
    if len(days) < 989 or days != actual:
        raise ValueError(f'{ticker} calendar differs from the staged dates')
    tests = {}
    for day in days:
        folder = builder.OUT / day
        model = (folder / 'model.py').read_text(encoding='utf-8')
        if not model.endswith(source):
            raise ValueError(f'{folder} engine mismatch')
        inputs = constants(model)
        if (inputs['AS_OF'] != day or inputs['TICKER'] != ticker or inputs['PRICE_DATE'] != day
                or any(s['published'] > day for s in inputs['SOURCES'])):
            raise ValueError(f'{folder} point-in-time input mismatch')
        base, report = classify(engine, tax, inputs, 'staged')
        old = json.loads((folder / 'analysis.json').read_text(encoding='utf-8'))
        if (report != (folder / 'report.txt').read_text(encoding='utf-8')
                or base['state'] != old['classification']['price_state'] or base['tier'] != old['legacy_signal_short']):
            raise ValueError(f'{folder} baseline replay differs')
        factor = rt.split_factor(chart, day)
        limited = truncate(facts, day)
        for case, changes in variants(builder, limited, inputs, prices, spx, factor):
            result, _ = classify(engine, tax, dict(inputs, **changes), case)
            tests.setdefault(case, []).append(dict(day=day, base=base, test=result))
    output = dict(ticker=ticker, variants={}, sha256=cache_digests(cache or rt.CACHE, (symbol, '^GSPC')))
    for case, rows in tests.items():
        by_day = {r['day']: r for r in rows}
        output['variants'][case] = {label: summarize([by_day[d] for d in dates]) for label, dates in periods.items()}
        output['variants'][case]['total'] = summarize(rows)
    if ticker == 'MRSH':
        # One unrounded observation per original release, including the two
        # comparative quarters before the first week. Descriptive only.
        values = [builder.compare(p['current'], p['prior']) for p in facts['prints']]
        output['expense_margin'] = dict(n=len(values), correlation=statistics.correlation(
            [x['expense_gap'] for x in values], [x['margin'] for x in values]))
    if details:
        output['details'] = tests
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('ticker', choices=['MS', 'BRK.B', 'MRSH'])
    parser.add_argument('--cache', type=Path, help='read local Yahoo JSON only, without refreshing')
    parser.add_argument('--json', action='store_true', help='emit the summary as JSON')
    parser.add_argument('--details', action='store_true', help='include all dated results in JSON')
    args = parser.parse_args()
    output = run(args.ticker, args.cache, args.details)
    if args.json or args.details:
        print(json.dumps(output, indent=2, allow_nan=False))
    else:
        print(args.ticker, '  variant              period       N  classes  tiers  proxy  scenarios   EPP   class changes')
        for name, periods in output['variants'].items():
            for period, row in periods.items():
                print(f"      {name:20} {period:8} {row['n']:5} {row['classes']:8} {row['tiers']:6} "
                      f"{row['proxy']:6} {row['scenarios']:10} {row['epp']:5}   {row['moves']}")
        if 'expense_margin' in output:
            print('Expense gap vs margin change across original releases', output['expense_margin'])
