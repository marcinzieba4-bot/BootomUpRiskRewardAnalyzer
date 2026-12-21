#!/usr/bin/env python3
"""Check staged telecom and games inputs independently of investment outcomes.

    python3 retro/tools/extended_review.py EA audit
    python3 retro/tools/extended_review.py T replay --cache retro/.cache
    python3 retro/tools/extended_review.py TMUS sensitivity --cache retro/.cache --details

Audit uses no network. Replay builds in a temporary directory, pruning later
observations before each build. Sensitivity reclassifies the original report
and each single intervention independently. Output is JSON on stdout.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import copy
from datetime import date
import importlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile

RETRO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RETRO))
import retro_tool as rt
from build_acn import load_series, weekly_dates
from tools.check_financial_vintages import constants, require
from tools.financial_sensitivity import classify, summarize
from tools.replay_staged import RANGES, cache_digests, truncate, use_cache

TICKERS = ('TTWO', 'TMUS', 'VZ', 'T', 'DTEGY', 'EA')
ARCHIVE = RETRO.parent / 'staging' / 'retrospective'
ISO = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def prune(facts, day):
    limited = truncate(facts, day)
    # Some series have a dated dictionary (including currency observations).
    for name, value in limited.items():
        if isinstance(value, dict) and any(ISO.fullmatch(k) for k in value):
            limited[name] = {k: v for k, v in value.items() if not ISO.fullmatch(k) or k <= day}
    return limited


def current_statement(facts, day, env):
    """Match the literal sales and EPS inputs to the last public results."""
    current = max((p for p in facts['prints'] if p['published'] <= day), key=lambda p: p['published'])
    latest = env['LATEST']
    require((latest['release'], latest['quarter']) == (current['published'], current['quarter']),
            f'{day} stale quarter')
    row = current
    for revision in current.get('restated', []):
        if revision['published'] <= day:
            row = revision
    actual = row.get('actual', row.get('current'))
    sales = actual.get('revenue_m', actual.get('revenue'))
    require(abs(latest['sales_b'] * 1000 - sales) < .001, f'{day} quarter sales mismatch')
    vintage = max((v for v in facts['history_vintages'] if v['published'] <= day),
                  key=lambda v: v['published'])
    if 'eps_normalized' in vintage:
        expected = {int(y): eps for y, eps in vintage['eps_normalized'].items()}
        require(env['EPS_NORM'] == expected, f'{day} earnings vintage mismatch')
    if env['TICKER'] == 'DTEGY':
        fixing = max((x for x in facts['fx'] if x['published'] <= day), key=lambda x: x['published'])
        require(env['USD_PER_EUR'] == fixing['usd_per_eur'] and env['FX_DATE'] == fixing['published'],
                f'{day} exchange rate mismatch')
    require(env['CONS_DIVIDEND'] == env['VOL_DIVIDEND'], f'{day} inconsistent cash rates')
    bands = env['PE_PCTL']
    pe = [bands[k] for k in ('p10', 'median', 'p75', 'p90')]
    require(pe == sorted(pe) and pe[0] > 0, f'{day} invalid multiple distribution')
    return current['published']


def audit(ticker, models, source):
    facts = json.loads((RETRO / 'facts' / (ticker + '.json')).read_bytes())
    sources, weeks, states, tiers = set(), set(), Counter(), Counter()
    releases = Counter()
    for model in models:
        day = model.parent.name
        text = model.read_text(encoding='utf-8')
        require(text.endswith(source), f'{model} engine mismatch')
        env = constants(text)
        week = date.fromisoformat(day).isocalendar()[:2]
        require(week not in weeks, f'duplicate week at {day}')
        weeks.add(week)
        require(env['AS_OF'] == env['PRICE_DATE'] == day and env['TICKER'] == ticker,
                f'{model} date or symbol mismatch')
        require(env['SOURCES'] and all(s['published'] <= day for s in env['SOURCES']),
                f'{model} check source dates')
        sources.update(s['id'] for s in env['SOURCES'])
        releases[current_statement(facts, day, env)] += 1
        require(env['EPS_NORM'] and min(env['EPS_NORM'].values()) > 0, f'{model} review EPS basis')
        record = json.loads((model.parent / 'analysis.json').read_bytes())
        require(record['as_of'] == record['price_date'] == day and record['ticker'] == ticker
                and record['price'] == env['CURRENT_PRICE'] and record['sources'] == env['SOURCES']
                and record['pit_profile'] == env['PIT_PROFILE'], f'{model} stale analysis')
        states[record['classification']['price_state']] += 1
        tiers[record['legacy_signal_short']] += 1
    return dict(sources=len(sources), prints=len(releases), states=states, tiers=tiers)


def controls(limited):
    """One change per available statement. Preserve all dates and source IDs."""
    q = limited['prints'][-1]
    row = q['actual'] if 'actual' in q else q['current']
    for key in ('revenue', 'revenue_m'):
        if key in row:
            yield 'quarter', q['published'], row, key, 1
            break
    vintages = limited.get('history_vintages') or limited.get('annual')
    if vintages:
        vintage = vintages[-1]
        if 'eps_normalized' in vintage:
            items = vintage['eps_normalized']
            yield 'annual', vintage['published'], items, max(items), .01
        else:
            years = vintage['fiscal_years']
            row = years[max(years)]
            key = next(k for k in ('shares', 'diluted_shares_m', 'adjusted_eps', 'diluted_eps')
                       if row.get(k) is not None)
            yield 'annual', vintage['published'], row, key, .01
    if limited.get('dividends'):
        row = limited['dividends'][-1]
        key = next(k for k in ('quarterly', 'quarterly_dividend', 'annual') if k in row)
        yield 'dividend', row['published'], row, key, .01


def replay(builder, limited, prices, spx, source, model, work, tests):
    day = model.parent.name
    original = model.read_bytes()

    def rebuild():
        with redirect_stdout(io.StringIO()):
            builder.build(day, limited, prices, spx, source, work)
        out = work / day / 'model.py'
        result = out.read_bytes()
        out.unlink()
        return result

    require(rebuild() == original, f'{model} changed after removing later quotes or facts')
    for kind, known, row, field, delta in controls(limited):
        if (kind, known) in tests:
            continue
        value = row[field]
        try:
            row[field] = value + delta
            tests[kind, known] = rebuild() != original
        finally:
            row[field] = value


def stresses(builder, limited, inputs, prices, spx):
    for name in ('signals_bear', 'signals_xbull'):
        yield name, {}
    if inputs['TICKER'] == 'DTEGY':
        yield 'strict_bear', {}
    shares = inputs['SHARES_HIST']
    yield 'flat_shares', dict(SHARES_HIST=dict.fromkeys(shares, shares[max(shares)]))
    if inputs['TICKER'] != 'TTWO':
        yield 'no_dividend', dict(VOL_DIVIDEND=0., CONS_DIVIDEND=0.)
    helpers = importlib.import_module('generators.' + inputs['TICKER'].lower() + '.sensitivity')
    yield from helpers.variants(builder, limited, copy.deepcopy(inputs), prices, spx)


def sensitivity(builder, limited, prices, spx, engine, tax, model, tests):
    inputs = constants(model.read_text(encoding='utf-8'))
    base, report = classify(engine, tax, inputs, 'staged')
    old = json.loads((model.parent / 'analysis.json').read_bytes())
    require(report == (model.parent / 'report.txt').read_text(encoding='utf-8')
            and base['state'] == old['classification']['price_state']
            and base['tier'] == old['legacy_signal_short'], f'{model} baseline replay differs')
    for case, changes in stresses(builder, limited, inputs, prices, spx):
        require(changes.keys() <= inputs.keys(), f'{model} unknown overrides for {case}')
        result, _ = classify(engine, tax, dict(inputs, **changes), case)
        tests.setdefault(case, []).append(dict(day=inputs['AS_OF'], base=base, test=result))


def run(ticker, mode, cache, details):
    if cache:
        use_cache(cache)
    builder = importlib.import_module('build_' + ticker.lower())
    source = Path(builder.ENGINE).read_text(encoding='utf-8')
    models = sorted((ARCHIVE / ticker).glob('????-??-??/model.py'))
    days = [model.parent.name for model in models]
    require(days, f'{ticker} no snapshots')
    periods = {a[:4] + '-' + b[2:4]: [d for d in days if a <= d <= b] for a, b in RANGES}
    require(sum(periods.values(), []) == days, f'{ticker} outside the five start periods')
    output = dict(ticker=ticker, n=len(days), start=days[0], end=days[-1],
                  periods={name: len(dates) for name, dates in periods.items()})
    if mode == 'audit':
        return dict(output, **audit(ticker, models, source))
    facts = json.loads(Path(builder.FACTS).read_bytes())
    prices, spx = load_series(ticker), load_series('^GSPC')
    output['sha256'] = cache_digests(cache or rt.CACHE, (ticker, '^GSPC'))
    # Method r4 builders skip weeks whose EPS anchor exceeds the age cap; replay proves each skipped week is stale.
    capped = hasattr(builder, 'anchor_cap')
    eligible = [d for a, b in RANGES for d in weekly_dates(a, b, sorted(prices), facts['prints'])
                if (capped or days[0] <= d) and d <= days[-1]]
    skipped = [d for d in eligible if d not in set(days)] if capped else []
    require([d for d in eligible if d not in skipped] == days,
            f'{ticker} calendar differs at {sorted(set(eligible) ^ set(days))[:10]}')
    if capped:
        output['capped'] = len(skipped)
    tests = {}
    if mode == 'sensitivity':
        cut = source.index('\nCONS_SIGNALS =')
        engine = [compile(s, str(builder.ENGINE), 'exec') for s in (source[:cut], source[cut:])]
        tax = rt.load_taxonomy()
    with tempfile.TemporaryDirectory() as work:
        for day in skipped if mode == 'replay' else []:
            try:
                with redirect_stdout(io.StringIO()):
                    builder.build(day, prune(facts, day), {d: v for d, v in prices.items() if d <= day},
                                  {d: v for d, v in spx.items() if d <= day}, source, Path(work))
            except builder.anchor_cap.StaleAnchor:
                continue
            require(False, f'{ticker} {day} is missing, but its EPS anchor is within the cap')
        for day, model in zip(days, models):
            limited = prune(facts, day)
            stock = {d: v for d, v in prices.items() if d <= day}
            index = {d: v for d, v in spx.items() if d <= day}
            if mode == 'replay':
                replay(builder, limited, stock, index, source, model, Path(work), tests)
            else:
                sensitivity(builder, limited, stock, index, engine, tax, model, tests)
    if mode == 'replay':
        output['changed'] = Counter(kind for (kind, _), changed in tests.items() if changed)
        output['unchanged'] = [key for key, changed in tests.items() if not changed]
        require(output['changed']['quarter'] and output['changed']['annual'], 'missing active controls')
    else:
        output['variants'] = {}
        for case, rows in tests.items():
            require([r['day'] for r in rows] == days, f'partial sensitivity {case}')
            by_day = {r['day']: r for r in rows}
            result = {name: summarize([by_day[d] for d in dates]) for name, dates in periods.items()}
            output['variants'][case] = dict(result, total=summarize(rows))
        if details:
            output['details'] = tests
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ticker', choices=TICKERS)
    parser.add_argument('mode', choices=['audit', 'replay', 'sensitivity'])
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--details', action='store_true', help='include dated sensitivity results')
    args = parser.parse_args()
    print(json.dumps(run(args.ticker, args.mode, args.cache, args.details), indent=2))
