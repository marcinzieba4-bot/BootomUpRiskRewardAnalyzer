#!/usr/bin/env python3
"""Build a Class B Berkshire Hathaway weekly r2 snapshot from dated filings."""
import argparse
import json
import math
from pprint import pformat
from datetime import date
from functools import lru_cache
from pathlib import Path
from statistics import median

import retro_tool
from build_acn import MONTHS, load_series, minus_years, weekly_dates

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FACTS = HERE / 'facts' / 'BRK.B.json'
ENGINE = HERE / 'templates' / 'brkb_engine.py.tmpl'
OUT = ROOT / 'staging' / 'retrospective' / 'BRK.B'
SYMBOL = 'BRK.B'
YAHOO_SYMBOL = 'BRK-B'
UNITS = {'sales_pct': 1, 'uw_bp': 10, 'ii_pct': 1, 'premium_pct': 1, 'margin_bp': 10}


def pct(now, prior):
    return (now / prior - 1) * 100


def signals(now, prior):
    def margin(r):
        return r['net'] / r['revenue']

    def underwriting(r):
        return r['uw'] / r['premiums']

    return dict(sales_pct=pct(now['revenue'], prior['revenue']),
                premium_pct=pct(now['premiums'], prior['premiums']),
                ii_pct=pct(now['ii'], prior['ii']),
                uw_margin=100 * underwriting(now), margin=100 * margin(now),
                uw_bp=10000 * (underwriting(now) - underwriting(prior)),
                margin_bp=10000 * (margin(now) - margin(prior)))


def rule_t(calibration):
    ordered = [calibration[k] for k in sorted(calibration)]
    assert len(ordered) == 11
    values = [signals(now, prior) for prior, now in zip(ordered, ordered[1:])]
    result = {}
    for key, unit in UNITS.items():
        obs = [row[key] for row in values]
        worst, mid, best = min(obs), median(obs), max(obs)
        result[key] = tuple(math.floor(x / unit + 0.5) * unit for x in (2 * worst - mid, worst, mid, best))
    return result


@lru_cache(maxsize=1)
def chart():
    return retro_tool.chart(YAHOO_SYMBOL)


def price_fields(as_of, raw, spx, eps_hist, last_fy, excluded, factor):
    # Yahoo adjusts old prices for splits. Undo only the post-snapshot splits
    # across the entire lookback so price and EPS use the same Class B units.
    first_day = minus_years(as_of, 10)
    days = sorted(d for d in raw if first_day < d <= as_of)
    yr = [d for d in days if d > minus_years(as_of, 1)]
    common = [d for d in yr if d in spx]
    def returns(px):
        return [math.log(px[now][2] / px[old][2]) for old, now in zip(common, common[1:])]
    ra, rm = returns(raw), returns(spx)
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = math.sqrt(sum((r - ma) ** 2 for r in ra) / len(ra) * 252)
    beta = sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / sum((y - mm) ** 2 for y in rm)
    last_eps = eps_hist[max(eps_hist)]
    window, lows = {}, {}
    for d in days:
        year = int(d[:4])
        if year < min(eps_hist) or year in excluded:
            continue
        eps = eps_hist[year] if year <= last_fy else last_eps
        window[d] = raw[d][2] * factor / eps
        if d[:4] not in lows or window[d] < lows[d[:4]][0]:
            lows[d[:4]] = (window[d], d)
    multiples = sorted(window.values())
    pctls = {'p5': .05, 'p10': .1, 'p25': .25, 'median': .5, 'p75': .75, 'p90': .9, 'max': 1}
    span = (date.fromisoformat(as_of) - date.fromisoformat(next(iter(window)))).days / 365.25
    label = '10-yr' if span > 9.9 else f'{span:.1f}-yr'
    label += ''.join(f' ex-FY{y % 100:02d}' for y in sorted(excluded) if str(y) >= days[0][:4])
    close = raw[as_of][2] * factor
    low_day = min(yr, key=lambda d: raw[d][2])
    return {
        'CURRENT_PRICE': round(close, 2),
        'PE_PCTL': {k: round(multiples[int(p * (len(multiples) - 1))], 1) for k, p in pctls.items()},
        'PE_NOW_PCTL': round(sum(x <= close / last_eps for x in multiples) / len(multiples) * 100),
        'WINDOW_LABEL': label,
        'YEARLY_MIN_PE': [(y, round(x, 1), d) for y, (x, d) in lows.items()],
        'VOL_ANNUAL_PCT': round(vol, 3), 'VOL_BETA': round(beta, 2),
        'VOL_52W_LOW': round(min(raw[d][1] for d in yr) * factor, 2),
        'VOL_52W_HIGH': round(max(raw[d][0] for d in yr) * factor, 2),
        'REF_LOW': round(raw[low_day][2] * factor, 2),
        'REF_LOW_LABEL': MONTHS[int(low_day[5:7]) - 1],
    }


def filing_profile(facts, as_of):
    """Only filing evidence can change the narrative. Risk and score stay fixed."""
    p = max((x for x in facts['profiles'] if x['published'] <= as_of), key=lambda x: x['published'])
    year, source = p['fiscal_year'], p['source']
    if facts['sources'][source]['published'] != p['published']:
        raise ValueError(f'Bad profile publication date for {source}')
    text = (f"Insurance float of about ${p['float_b']:g}B at FY{year} end can earn income before claims fall due. "
            "Underwriting losses can offset that benefit. Diversified operations limit dependence on any one business. "
            f"{p['assessment']} ({source}, PDF pp. {p['float_pdf_page']} and {p['pdf_page']})")
    return dict(kind='DURABLE', risk=2, why=text, theme_watch=p['theme_watch'], evidence=[source])


def build(as_of, facts, raw, spx, engine, out):
    if not facts['start'] <= as_of <= facts['end'] or as_of not in raw:
        raise ValueError(f'{as_of} is outside the sourced BRK.B trading days')
    public = [e for e in facts['prints'] if e['published'] <= as_of]
    previous, latest = public[-2:]
    vintage = [v for v in facts['history_vintages'] if v['published'] <= as_of][-1]
    history = {int(y): row for y, row in vintage['fiscal_years'].items()}
    ids = [sid for a in facts['calibration'].values() for sid in a['sources']]
    ids += [sid for a in history.values() for sid in a['sources']]
    ids += previous['sources'] + latest['sources']
    profile = filing_profile(facts, as_of)
    ids += profile['evidence']
    watch = profile['theme_watch']
    theme = ', '.join(w['theme'] for w in watch)
    ratio = facts['old_ratio']
    split = facts.get('split')
    if split and split['published'] <= as_of:
        ratio *= split['factor']
        ids.append(split['source'])
    factor = retro_tool.split_factor(chart(), as_of)
    if ratio * factor != 1500:
        raise ValueError('Yahoo changed the Class B share basis. Check split evidence before building.')
    excluded = {y: a['exclude_eps'] for y, a in history.items() if 'exclude_eps' in a}
    eps_hist = {y: a['eps'] / ratio for y, a in history.items() if y not in excluded}
    revenues = {y: a['revenue'] / 1000 for y, a in history.items()}
    shares = {y: a['shares'] * ratio / 1e9 for y, a in history.items()}
    year = max(history)
    anchor = max(eps_hist)
    annual = history[year]
    margin = 100 * annual['net'] / annual['revenue']
    fy = year + 1
    current = latest['actual']
    quarter = latest['quarter']
    sig = signals(current, latest['year_ago'])
    growth = round(sig['sales_pct'], 1)
    # All lines and comparatives are from one dated earnings statement,
    # including any amendment visible by this close. Changes from a loss
    # are shown in dollars to avoid sign-reversed growth rates.
    groups = [(name, amount / 1000, pct(amount, prior) if prior > 0 else None)
              for name, (amount, prior) in vintage['groups'].items()]
    group_deltas = {name: (amount - prior) / 1000
                    for name, (amount, prior) in vintage['groups'].items() if prior <= 0}
    assert math.isclose(sum(row[1] for row in groups), revenues[year])
    notes = [f'Class B represents 1/{ratio:,} of Class A on this date.']
    if 'operating_earnings' in current:
        notes.append(f"Berkshire reports operating earnings of ${current['operating_earnings']:,}M for the quarter.")
    notes.append('Valuation retains recurring investment gains and losses in GAAP earnings.')
    if 'revision' in vintage:
        notes.append(vintage['revision'])
    if quarter.startswith('Q4'):
        table = ' The annual report gives revenue directly.' if 'quarterly_data' in facts['sources'][latest['sources'][0]]['pdf_pages'] else ''
        notes.append('Q4 figures use annual results less nine months where no quarterly amount is available.' + table)
    if year in excluded:
        notes.append(f'The bridge uses the FY{year} net margin. Valuation carries FY{anchor} EPS forward.')
    accounting = facts.get('accounting')
    if accounting and accounting['published'] <= as_of:
        ids.append(accounting['source'])
        notes.append(accounting['note'])
    if excluded:
        notes.append('EPS exclusions: ' + ', '.join(f'FY{y} ({reason})' for y, reason in excluded.items()) + '.')
    for notice in facts.get('preliminary', []):
        if latest['published'] < notice['published'] <= as_of:
            ids.append(notice['source'])
            notes.extend([notice['note'], 'The latest complete quarter supplies the signals until the full statement is public.'])
    prices = price_fields(as_of, raw, spx, eps_hist, year, excluded, factor)
    sources = []
    for sid in dict.fromkeys(ids):
        src = facts['sources'][sid]
        if src['published'] > as_of:
            raise ValueError(f'{sid} not yet published on {as_of}')
        sources.append(dict(id=sid, **src))
    sources.append(dict(id='Y0', published=as_of, title='Daily BRK.B and S&P 500 prices through the as-of date',
                        url='https://finance.yahoo.com/quote/BRK-B/history',
                        supports=f"Class B close ${prices['CURRENT_PRICE']:.2f} in as-traded units, "
                                 f"{prices['WINDOW_LABEL']} P/E range, 52-week range, volatility and beta"))
    constants = {
        'TICKER': SYMBOL, 'YAHOO_SYMBOL': YAHOO_SYMBOL, 'COMPANY': 'Berkshire Hathaway Inc.', 'EXCHANGE': 'NYSE',
        'AS_OF': as_of, 'PRICE_DATE': as_of,
        'METHODOLOGY': 'house v2 (EPP-distance adjustment), 6-section format, retro method r2, Berkshire rule T',
        'SOURCES': sources,
        'PIT_PROFILE': profile,
        'HISTORY_PUBLISHED': vintage['published'],
        'HISTORY_SOURCES': {year_: r['sources'] for year_, r in history.items()},
        'SIGNAL_SOURCES': latest['sources'], 'PREVIOUS_SOURCES': previous['sources'],
        'REQUIRED_RETURN': 0.15, 'HORIZON_YEARS': 2,
        **prices,
        'EPS_NORM': eps_hist, 'EPS_EXCLUDED': excluded,
        'REVENUE_HIST': revenues, 'SHARES_HIST': shares,
        'FY_E': f'FY{fy}E', 'FY_E_S': f'FY{fy % 100:02d}E', 'FY_H': f'FY{fy + 2}E', 'FY_PREV': f'FY{year}',
        'PREV_FY_MARGIN': margin, 'CONS_DIVIDEND': vintage['dividend'], 'VOL_DIVIDEND': vintage['dividend'],
        'RULE_T': rule_t(facts['calibration']),
        'LATEST_USD_M': {k: current[k] for k in ('revenue', 'premiums', 'uw', 'ii', 'net')},
        'LATEST': dict(sig, quarter=quarter, release=latest['published'], sales_b=current['revenue'] / 1000,
                       premiums_b=current['premiums'] / 1000, net_b=current['net'] / 1000,
                       ii_b=current['ii'] / 1000, seq_pct=pct(current['revenue'], previous['actual']['revenue'])),
        'PREV_SALES': (pct(previous['actual']['revenue'], previous['year_ago']['revenue']), previous['quarter']),
        'EPP_TODAY_EPS': eps_hist[anchor],
        'EPS_LABEL': f'FY{anchor} GAAP earnings per Class B equivalent anchor the valuation.',
        'ANCHOR_FY': f'FY{anchor}',
        'FWD_GUIDE': (growth, growth), 'FWD_GUIDE_LABEL': f'{quarter} revenue', 'FWD_PERIOD': quarter,
        'FWD_BASIS_SHORT': 'quarterly revenue YoY',
        'GUIDE_TEXT': 'No consolidated numeric guide identified. The latest full quarter supplies revenue growth, with no margin step.',
        'MARGIN_GUIDED': False, 'FY_MARGIN_BASE': margin,
        'FY_REVENUE_B': revenues[year] * (1 + growth / 100), 'FY_REVENUE_LABEL': f'{quarter} revenue YoY',
        'SHARES_DIL_B': current['shares'] * ratio / 1e9,
        'SHARE_BASIS': current.get('share_basis', 'quarterly average'),
        'GROUPS': groups, 'GROUP_DELTAS': group_deltas, 'GROUPS_BASIS': f'FY{year} reported revenue components',
        'NEXT_PRINT': 'Next quarterly statement',
        'SHARE_GAIN_TEXT': 'Franchise: insurance and diversified operating businesses',
        'BALANCE_TEXT': 'Capital retention through reinvestment of earnings',
        'REVENUE_TEXT': ' '.join(notes), 'CAPITAL_RETURN': 'No cash dividend declared',
        'THEME_FACTORS': [], 'THEME_SIGNAL_NAME': 'Disruption risk (watch)' if watch else 'Disruption risk (neutral)',
        'THEME_SIGNAL_TRIGGER': 'Pressure spreads beyond one business' if watch else 'No group-wide threat identified',
        'THEME_SUMMARY': f'monitor {theme} at subsidiary level' if watch else 'no group-wide disruption identified',
        'KEY_TRIGGER_TAIL': 'Watch casualty claims and insurance investment income.',
        'CATALYST_3': f"(3) Premiums earned — {sig['premium_pct']:+.1f}% year over year",
        'CATALYST_4': f"(4) Insurance investment income — {sig['ii_pct']:+.1f}% year over year",
    }
    head = f'#!/usr/bin/env python3\n# Generated from dated Berkshire Hathaway filings as of {as_of}.\n\n'
    head += '# Generated by retro/build_brkb.py from retro/facts/BRK.B.json. Do not edit by hand.\n'
    for key, value in constants.items():
        rendered = pformat(value, sort_dicts=False, width=110) if key in ('SOURCES', 'PIT_PROFILE', 'HISTORY_SOURCES', 'GROUPS') else repr(value)
        head += f'{key} = {rendered}\n'
    folder = Path(out) / as_of
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'model.py').write_text(head + '\n' + engine, encoding='utf-8')
    return quarter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dates', nargs='*')
    parser.add_argument('--weekly', nargs=2, metavar=('START', 'END'))
    parser.add_argument('--facts', type=Path, default=FACTS)
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    facts = json.loads(args.facts.read_text())
    raw, spx = load_series(YAHOO_SYMBOL), load_series('^GSPC')
    engine = ENGINE.read_text(encoding='utf-8')
    dates = args.dates
    if args.weekly:
        dates += weekly_dates(*args.weekly, sorted(raw), facts['prints'])
    for as_of in sorted(set(dates)):
        print(f'{as_of} | {build(as_of, facts, raw, spx, engine, args.out)}')


if __name__ == '__main__':
    main()
