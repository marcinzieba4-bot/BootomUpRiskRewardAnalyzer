#!/usr/bin/env python3
"""Build standalone Take-Two r2 models from the filing ledger and daily prices."""
import argparse
import json
import math
from datetime import date
from functools import lru_cache
from pathlib import Path
from pprint import pformat
from statistics import median

import retro_tool
from build_acn import MONTHS, load_series, minus_years, weekly_dates

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FACTS = HERE / 'facts' / 'TTWO.json'
ENGINE = HERE / 'templates' / 'ttwo_engine.py.tmpl'
OUT = ROOT / 'staging' / 'retrospective' / 'TTWO'
SYMBOL = YAHOO_SYMBOL = 'TTWO'
RULES = {'sales_pct': (1, False), 'gross_bp': (10, False), 'marketing_pp': (1, True),
         'research_pp': (1, True), 'margin_bp': (10, False)}


def pct(now, prior):
    return (now / prior - 1) * 100


def signals(now, prior):
    sales = pct(now['revenue'], prior['revenue'])

    def change(field):
        return 10000 * (now[field] / now['revenue'] - prior[field] / prior['revenue'])

    return dict(sales_pct=sales, gross_bp=change('gross'),
                marketing_pp=pct(now['marketing'], prior['marketing']) - sales,
                research_pp=pct(now['research'], prior['research']) - sales,
                margin_bp=change('operating'),
                gross=100 * now['gross'] / now['revenue'], margin=100 * now['operating'] / now['revenue'])


def rule_t(calibration):
    ordered = [calibration[k] for k in sorted(calibration)]
    assert len(ordered) == 11
    values = [signals(now, prior) for prior, now in zip(ordered, ordered[1:])]
    result = {}
    for key, (unit, lower) in RULES.items():
        obs = [row[key] for row in values]
        worst, mid, best = min(obs), median(obs), max(obs)
        if lower:
            worst, best = best, worst
        result[key] = tuple(math.floor(x / unit + 0.5) * unit for x in (2 * worst - mid, worst, mid, best))
    return result


@lru_cache(maxsize=1)
def chart():
    return retro_tool.chart(SYMBOL)


def fiscal_year(day, march):
    # Recut only after the new March guidance. Keep the October results
    # through FY2009. The next five months form a non-annual transition.
    year = int(day[:4])
    if march and day > '2009-10-31':
        return year + (day[5:7] > '03')
    return year + (day[5:7] > '10')


def price_fields(as_of, raw, spx, eps_hist, fy, eps_now, march):
    """Use the EPS vintage at this close. Omit loss years and partial fiscal years."""
    cutoff = minus_years(as_of, 10)
    days = sorted(d for d in raw if cutoff < d <= as_of)
    cutoff = minus_years(as_of, 1)
    yr = [d for d in days if d > cutoff]
    common = [d for d in yr if d in spx]
    def returns(px):
        return [math.log(px[now][2] / px[old][2]) for old, now in zip(common, common[1:])]
    ra, rm = returns(raw), returns(spx)
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = math.sqrt(sum((r - ma) ** 2 for r in ra) / len(ra) * 252)
    beta = sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / sum((y - mm) ** 2 for y in rm)
    window, lows, omitted = {}, {}, set()
    for d in days:
        year = fiscal_year(d, march)
        if year < min(eps_hist):
            continue
        eps = eps_hist.get(year) if year < fy else eps_now
        if eps is None:
            omitted.add(year)
            continue
        window[d] = raw[d][2] / eps
        if d[:4] not in lows or window[d] < lows[d[:4]][0]:
            lows[d[:4]] = (window[d], d)
    multiples = sorted(window.values())
    pctls = {'p5': .05, 'p10': .1, 'p25': .25, 'median': .5, 'p75': .75, 'p90': .9, 'max': 1}
    span = (date.fromisoformat(as_of) - date.fromisoformat(next(iter(window)))).days / 365.25
    label = '10-yr' if span > 9.9 else f'{span:.1f}-yr'
    label += ''.join(f' ex-FY{y % 100:02d}' for y in sorted(omitted))
    close = raw[as_of][2]
    low_day = min(yr, key=lambda d: raw[d][2])
    return {
        'CURRENT_PRICE': round(close, 2),
        'PE_PCTL': {k: round(multiples[int(p * (len(multiples) - 1))], 1) for k, p in pctls.items()},
        'PE_NOW_PCTL': round(sum(x <= close / eps_now for x in multiples) / len(multiples) * 100),
        'WINDOW_LABEL': label, 'PE_OBSERVATIONS': len(window),
        'YEARLY_MIN_PE': [(y, round(x, 1), d) for y, (x, d) in lows.items()],
        'VOL_ANNUAL_PCT': round(vol, 3), 'VOL_BETA': round(beta, 2),
        'VOL_52W_LOW': round(min(raw[d][1] for d in yr), 2),
        'VOL_52W_HIGH': round(max(raw[d][0] for d in yr), 2),
        'REF_LOW': round(raw[low_day][2], 2),
        'REF_LOW_LABEL': MONTHS[int(low_day[5:7]) - 1],
    }


@lru_cache(maxsize=1)
def taxonomy_themes():
    return retro_tool.load_taxonomy()['themes']


def filing_profile(doc, as_of):
    sid, year = doc['source'], doc['fiscal_year']
    why = [f"FY{year} filing {sid} reports “{doc['concentration']}”.",
           f"Risk factors state “{doc['risk']}”",
           'Sequels can reuse characters and brands. Delays and dependence on individual hits raise earnings risk.']
    if doc.get('industry'):
        why.append('The filing describes the industry as cyclical. The durability test concerns the publisher’s own franchise.')
    live = {k for k, v in taxonomy_themes().items() if v['live_from'] <= as_of}
    outside = {'OFFSHORE': 'IT services', 'CLOUD': 'enterprise infrastructure',
               'ECOMMERCE': 'physical retail', 'STREAMING': 'pay TV',
               'ENERGY_TRANSITION': 'oil and gas', 'EV': 'powertrains',
               'CRYPTO': 'financial intermediaries', 'GLP1': 'food and medical devices'}
    if live - set(outside) - {'GENAI'}:
        raise ValueError(f'{as_of} needs additional filing review')
    why.append('The game publishing franchise falls outside ' +
               ', '.join(f'{v} ({k})' for k, v in outside.items() if k in live) + '.')
    watches = []
    if 'GENAI' in live:
        if 'ai' in doc:
            reason = (f"“{doc['ai']}” Watch competing titles made at lower cost. The filing alone does not "
                      'establish substitution for playing games or a market repricing of this stock.')
            watches.append(dict(theme='GENAI', status='live, company-acknowledged, no market read',
                                reason=reason, evidence=[sid]))
            why.append(f'GENAI watch. {reason}')
        else:
            why.append('GENAI is live. No evidence here of players replacing paid titles with generated games.')
    return dict(kind='DURABLE', risk=2, why=' '.join(why), theme_watch=watches, evidence=[sid])


def band(pair, money=''):
    lo, hi = pair
    return f'{money}{lo:g} to {money}{hi:g}'


def outlook(g, latest, growth):
    period = g['next_quarter']
    basis = g['basis']
    label = f'{period} {basis} revenue'
    notes = [f"{g['published']} ({g['source']}) outlook in USD millions.",
             f"{label} {band(g['quarter'])}."]
    if 'base' in g:
        notes.append(f"Prior-year base {g['base']:g} ({g['base_source']}).")
        guide = tuple(round(pct(x, g['base']), 1) for x in g['quarter'])
    else:
        guide = (round(growth, 1),) * 2
        period, label = latest['quarter'], latest['quarter'] + ' reported revenue'
    annual = f"FY{g['fy']} {basis} revenue"
    notes.append(f"{annual} {band(g['annual'])}.")
    if 'annual_eps' in g:
        notes.append(f"Full-year GAAP EPS {band(g['annual_eps'], '$')}.")
    if 'annual_non_gaap_eps' in g:
        notes.append(f"Full-year adjusted EPS {band(g['annual_non_gaap_eps'], '$')} excludes recurring costs and is shown separately.")
    if 'operational' in g:
        notes.append(f"{g['operational']} guidance is separate. Quarter {band(g['quarter_operational'])}, "
                     f"year {band(g['annual_operational'])}.")
    if 'note' in g:
        notes.append(g['note'])
    notes.append('No explicit operating margin target. The margin step is zero.')
    return dict(FWD_GUIDE=guide, FWD_GUIDE_LABEL=label, FWD_PERIOD=period, FWD_BASIS_SHORT=label,
                GUIDE_TEXT=' '.join(notes), FY_REVENUE_B=sum(g['annual'])/2000,
                FY_REVENUE_LABEL=annual + ' midpoint')


def build(as_of, facts, raw, spx, engine, out):
    if not facts['start'] <= as_of <= facts['end'] or as_of not in raw:
        raise ValueError(f'{as_of} is outside the sourced TTWO trading days')
    if retro_tool.split_factor(chart(), as_of) != 1:
        raise ValueError('Update the price, EPS and shares basis for a new split.')
    def public(section):
        return [r for r in facts[section] if r['published'] <= as_of]
    previous, latest = public('prints')[-2:]
    g = public('guides')[-1]
    vintage = public('history_vintages')[-1]
    annual_doc = public('profiles')[-1]
    profile = filing_profile(annual_doc, as_of)
    cal = facts['calibration']
    assert cal['published'] <= as_of and latest['published'] <= g['published']
    history = {int(y): row for y, row in vintage['fiscal_years'].items()}
    year = max(history)
    fy = g['fy']
    current, prior = latest['actual'], latest['year_ago']
    filed = latest.get('filed_comparison', {})
    if filed and filed['published'] > as_of:
        filed = {}
    if filed:
        current = {**current, **filed.get('actual', {})}
        prior = {**prior, **filed.get('year_ago', {})}
    quarter = latest['quarter']
    sig = signals(current, prior)
    seq = pct(current['revenue'], previous['actual']['revenue'])
    announcements = {e['kind']: e for e in public('events')}
    march = 'calendar' in announcements and fy > 2010
    events = [e for k, e in announcements.items() if k == 'calendar' or e['published'] >= vintage['published']]
    ids = [sid for a in cal['annual'].values() for sid in a['sources']]
    ids += [cal['evidence'], vintage['source']] + profile['evidence']
    ids += [sid for a in history.values() for sid in a['sources']]
    signal_ids = list(latest['sources'])
    if filed and filed['source'] not in signal_ids:
        signal_ids.append(filed['source'])
    recurrent = latest['recurrent_pct']
    correction = latest.get('correction')
    if correction and correction['published'] <= as_of:
        signal_ids.append(correction['source'])
        recurrent = correction['recurrent_pct']
    ids += previous['sources'] + signal_ids
    ids += [g[k] for k in ('source', 'base_source', 'initial_source', 'scope_source') if k in g]
    ids += [e['source'] for e in events]
    eps_hist = {y: a['eps'] for y, a in history.items() if a['eps'] > 0}
    excluded = {y: f"Loss per share of ${-a['eps']:.2f}" for y, a in history.items() if y not in eps_hist}
    if march and 2010 not in history and year == 2009:
        excluded[2010] = 'Five-month transition'
    gaap = sum(g.get('annual_eps', [0, 0])) / 2
    if gaap > 0:
        anchor, eps_now = f'FY{fy}E', gaap
        label = f'{anchor} midpoint of the company’s GAAP EPS range.'
    else:
        anchor, eps_now = f'FY{max(eps_hist)}', eps_hist[max(eps_hist)]
        label = f'{anchor} last positive diluted EPS. No positive annual GAAP guide.'
    revenues = {y: a['revenue'] / 1000 for y, a in history.items()}
    shares = {y: a['shares'] / 1000 for y, a in history.items()}
    annual = history[year]
    margin = 100 * annual['operating'] / annual['revenue']
    notes = []
    if latest['quote']:
        notes.append(f"Release excerpt on business drivers “{latest['quote']}…”")
    metric = latest['metric']
    if metric:
        notes.append(f"{metric['label']} ${metric['current']:,.1f}M vs ${metric['prior']:,.1f}M "
                     f"({pct(metric['current'],metric['prior']):+.1f}% YoY). The signals use GAAP revenue.")
    if 'marketing' in filed.get('year_ago', {}):
        notes.append('The 10-Q reports prior-year marketing of $91.821M. The earnings release transposed that amount '
                     'with general and administrative expenses of $74.833M.')
    if 'shares' in filed.get('actual', {}):
        notes.append(f"Use {current['shares']:.3f}M diluted common shares from the 10-Q EPS note "
                     f"against {latest['actual']['shares']:.3f}M on the release.")
    if recurrent is not None:
        notes.append(f"Recurrent consumer spending accounted for {recurrent}% of quarterly GAAP net revenue.")
        if recurrent != latest['recurrent_pct']:
            notes.append(f"The {correction['published']} amended release replaces the original {latest['recurrent_pct']}% share.")
    if current.get('goodwill_impairment'):
        notes.append(f"Goodwill impairment of ${current['goodwill_impairment']:,.1f}M weighs on operating profit.")
    if annual.get('goodwill_impairment'):
        charge = annual['goodwill_impairment']
        remainder = annual['operating'] + charge
        notes.append(f"FY{year} goodwill impairment was ${charge:,.1f}M. Adding back only this charge to "
                     f"operating income leaves {remainder:+,.1f}M USD ({remainder / annual['revenue']:+.1%} of sales). "
                     "This check precedes interest and taxes. The bridge keeps the published net margin.")
    if quarter == 'Q4 FY2008':
        notes.append('Annual adjusted EPS removes share compensation as well as unusual charges. The model retains GAAP EPS.')
    if quarter == 'Q1 FY2010':
        seq = None
        notes.append('Sale of distribution alters the perimeter. Sequential growth omitted.')
    if quarter.startswith('Three') or quarter == 'Q3 FY2011':
        if quarter == 'Q3 FY2011':
            seq = None
        notes.append('The October period overlaps the March fiscal calendar. The bridge excludes the five-month transition.')
    if march:
        notes.append('Year-end is now March 31. P/E treats November through March of the transition separately from prior October years.')
    if 'stub' in vintage:
        notes.append('The transition filing updates prior years for discontinued operations.')
    if excluded:
        notes.append('P/E history omits ' + ', '.join(f'FY{y}' for y in excluded) + '.')
    if year in excluded:
        notes.append(f'FY{year} net margin carries the loss into the bridge check. Positive EPS alone enters P/E.')
    if g['basis'] != 'GAAP':
        notes.append('The revenue outlook adjusts for deferrals. The bridge compares it to GAAP geography and net margin only as a check.')
    for e in events:
        if e['kind'] == 'calendar' and march:
            continue
        notes.append(f"{e['published']} ({e['source']}) “{e['quote']}”. {e['reading']}")
    groups = [(name, amount / 1000, pct(amount, prior)) for name, (amount, prior) in latest['geography'].items()]
    # Keep the distribution sale and the overlapping fiscal year out of the annual comparison.
    annual_growth = None
    if g['basis'] == 'GAAP' and fy == year + 1 and fy != 2010:
        annual_growth = pct(sum(g['annual']) / 2, annual['revenue'])
    prices = price_fields(as_of, raw, spx, eps_hist, fy, eps_now, march)
    sources = []
    for sid in dict.fromkeys(ids):
        src = facts['sources'][sid]
        if src['published'] > as_of:
            raise ValueError(f'{sid} not yet published on {as_of}')
        sources.append(dict(id=sid, **src))
    sources.append(dict(id='Y0', published=as_of, title='Daily TTWO and S&P 500 prices through the as-of date',
                        url='https://finance.yahoo.com/quote/TTWO/history',
                        supports=f"Take-Two close ${prices['CURRENT_PRICE']:.2f}, {prices['WINDOW_LABEL']} P/E range, "
                                 "52-week range, volatility and beta"))
    watch = bool(profile['theme_watch'])
    constants = {
        'TICKER': SYMBOL, 'YAHOO_SYMBOL': YAHOO_SYMBOL, 'COMPANY': facts['company'], 'EXCHANGE': facts['exchange'],
        'AS_OF': as_of, 'PRICE_DATE': as_of,
        'METHODOLOGY': 'house v2 (EPP-distance adjustment), 6-section format, retro method r2, Take-Two rule T',
        'SOURCES': sources, 'PIT_PROFILE': profile,
        'HISTORY_PUBLISHED': vintage['published'], 'HISTORY_BASIS': vintage['basis'],
        'HISTORY_SOURCES': {k: a['sources'] for k, a in history.items()},
        'SIGNAL_SOURCES': signal_ids, 'PREVIOUS_SOURCES': previous['sources'],
        'REQUIRED_RETURN': 0.15, 'HORIZON_YEARS': 2,
        **prices,
        'EPS_NORM': eps_hist, 'EPS_EXCLUDED': excluded, 'MARCH_YEAR_END': march,
        'REVENUE_HIST': revenues, 'SHARES_HIST': shares,
        'FY_E': f'FY{fy}E', 'FY_E_S': f'FY{fy % 100:02d}E', 'FY_H': f'FY{fy + 2}E', 'FY_PREV': f'FY{year}',
        'PREV_FY_MARGIN': margin, 'CONS_DIVIDEND': annual_doc['dividend'], 'VOL_DIVIDEND': annual_doc['dividend'],
        'RULE_T': rule_t(cal['annual']), 'RULE_T_SOURCES': {k: a['sources'] for k, a in cal['annual'].items()},
        'RECURRENT_REVENUE_PCT': recurrent,
        'GTA_PROFILE': (annual_doc['fiscal_year'], annual_doc['franchise_share']),
        'ANNUAL_GUIDE_GROWTH_PCT': annual_growth,
        'LATEST_USD_M': current, 'YEAR_AGO_USD_M': prior, 'QUARTER_METRIC': metric,
        'LATEST': dict(sig, quarter=quarter, release=latest['published'], sales_b=current['revenue'] / 1000,
                       net_b=current['net'] / 1000, seq_pct=seq),
        'PREV_SALES': (pct(previous['actual']['revenue'], previous['year_ago']['revenue']), previous['quarter']),
        'EPP_TODAY_EPS': eps_now, 'EPS_LABEL': label, 'ANCHOR_FY': anchor,
        'GUIDE_USD_M': {k:v for k,v in g.items() if k not in ('fy', 'note')},
        **outlook(g, latest, sig['sales_pct']),
        'MARGIN_GUIDED': False, 'FY_MARGIN_BASE': margin, 'CHECK_NET_MARGIN': annual['net'] / annual['revenue'],
        'SHARES_DIL_B': current['shares'] / 1000, 'SHARE_BASIS': 'quarterly average diluted shares',
        'GROUPS': groups, 'GROUPS_BASIS': f'{quarter} geographic mix',
        'NEXT_PRINT': 'Next quarterly statement',
        'SHARE_GAIN_TEXT': 'Sequels and catalog sales support franchise value. The weight stays fixed across launches.',
        'BALANCE_TEXT': f"Cash and equivalents of ${annual_doc['cash']:,.1f}M at FY{annual_doc['fiscal_year']} reporting date",
        'REVENUE_TEXT': ' '.join(notes), 'CAPITAL_RETURN': 'No regular cash dividend',
        'THEME_FACTORS': [], 'THEME_SIGNAL_NAME': 'GENAI watch' if watch else 'Disruption risk (neutral)',
        'THEME_SIGNAL_TRIGGER': 'New tools erode title economics' if watch else 'Franchise displacement emerges',
        'THEME_SUMMARY': 'GENAI watch' if watch else 'no evidence of franchise displacement',
        'KEY_TRIGGER_TAIL': 'Watch new releases, catalog demand and development spending.',
        'CATALYST_3': f"(3) Marketing growth less revenue growth — {sig['marketing_pp']:+.1f}pp",
        'CATALYST_4': (f"(4) Recurrent consumer spending — {recurrent}% of quarterly GAAP revenue" if recurrent is not None else
                       f"(4) R&D growth less revenue growth — {sig['research_pp']:+.1f}pp"),
    }
    head = f'#!/usr/bin/env python3\n# Take-Two filings through {as_of}. USD millions except per-share figures.\n'
    head += '# Generated by retro/build_ttwo.py from retro/facts/TTWO.json. Do not edit by hand.\n'
    for key, value in constants.items():
        rendered = pformat(value, sort_dicts=False, width=110) if isinstance(value, (dict,list)) else repr(value)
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
