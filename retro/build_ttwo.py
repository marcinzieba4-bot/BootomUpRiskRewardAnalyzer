#!/usr/bin/env python3
"""Build standalone Take-Two r4 models from the filing ledger and daily prices."""
import argparse
import json
import math
from datetime import date
from functools import lru_cache
from pathlib import Path
from pprint import pformat
from statistics import median

import retro_tool
import anchor_cap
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


def rule_t(changes):
    """Each FY1998-2007 change comes from the latest filing by 2007-12-20 that reports both years (AAPL, LOW)."""
    assert sorted(changes) == [str(y) for y in range(1998, 2008)]
    values = [signals(c['current'], c['prior']) for _, c in sorted(changes.items())]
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


# Theme slots reviewed for this business. GENAI is live from 2022 but its taxonomy scope (AI substituting the core
# product: software seats, IT services, professional information, search, education content, mobility) does not
# cover game publishing, so it stays off the watch list (the AVGO precedent). Any other theme going live needs review.
REVIEWED_THEMES = {'OFFSHORE', 'CLOUD', 'ECOMMERCE', 'STREAMING', 'ENERGY_TRANSITION', 'EV', 'CRYPTO', 'GLP1', 'GENAI'}


def doc_names(facts):
    """Name each source as a reader would: 'Q4 FY2020 release of 2020-05-21', 'FY2020 10-K of 2020-05-26'."""
    names = {}
    for sid, src in facts['sources'].items():
        form = src['title'].split()[1]
        day = src['published']
        if form in ('10-K', '10-KT'):
            year = int(day[:4])
            year = year if day >= '2011' or day[5:7] >= '11' else year - 1
            names[sid] = f"{'transition-period 10-KT' if form == '10-KT' else f'FY{year} 10-K'} of {day}"
        else:
            names[sid] = f'{form} of {day}'
    for p in facts['prints']:
        for sid in p['sources']:
            form = facts['sources'][sid]['title'].split()[1]
            what = {'8-K': 'release', '8-K/A': 'release tables (8-K/A)'}.get(form, form)
            names[sid] = f"{p['quarter']} {what} of {facts['sources'][sid]['published']}"
        comp = p.get('filed_comparison')
        if comp and facts['sources'][comp['source']]['title'].split()[1] == '10-Q':
            names[comp['source']] = f"{p['quarter']} 10-Q of {comp['published']}"
        fix = p.get('correction')
        if fix:
            names[fix['source']] = f"amended {p['quarter']} release of {fix['published']}"
    for d in facts['profiles']:
        if d['fiscal_year'] != 2010:
            names[d['source']] = f"FY{d['fiscal_year']} 10-K of {d['published']}"
    for g in facts['guides']:
        # A year-ago base outside the release ledger (the FY2008 opening comparisons): name its quarter.
        sid = g.get('base_source')
        if sid and names[sid].startswith(('10-Q', '8-K')):
            q, fy = g['next_quarter'].split()
            names[sid] = f"{q} FY{int(fy[2:]) - 1} {names[sid]}"
    return names


def filing_profile(doc, as_of, names):
    live = {k for k, v in taxonomy_themes().items() if v['live_from'] <= as_of}
    if live - REVIEWED_THEMES:
        raise ValueError(f'{as_of} needs additional filing review')
    quotes = [f"“{doc['industry']}”"] if doc.get('industry') else []
    quotes += [f"“{doc['concentration']}”", f"“{doc['risk']}”"]
    why = [f"Take-Two: {', '.join(quotes[:-1])} and {quotes[-1]} ({names[doc['source']]}).",
           'Sequels reuse its characters and brands, while release delays and reliance on hits make earnings '
           'volatile: a hit-driven risk, not an obsolescence one.']
    if 'ai' in doc and 'GENAI' in live:
        why.append(f"The 10-K also lists AI among its risks: “{doc['ai']}” GENAI is not on watch, because its "
                   'taxonomy scope does not cover game publishing.')
    return dict(kind='DURABLE', risk=2, why=' '.join(why), theme_watch=[], evidence=[doc['source']])


def band(pair, money=''):
    lo, hi = pair
    return f'{money}{lo:g} to {money}{hi:g}'


def dollars(pair, per_share=False):
    """'$775-825M', '$2.63-2.73B', '$2.60 to $2.85', '$(2.79) to $(2.45)'."""
    if per_share:
        return ' to '.join(f'${x:.2f}' if x >= 0 else f'$({-x:.2f})' for x in pair)
    if pair[1] >= 1000:
        def bn(x):
            text = f'{x / 1000:.3f}'
            return text[:-1] if text.endswith('0') else text
        return f'${bn(pair[0])}-{bn(pair[1])}B'
    return f'${pair[0]:,.0f}-{pair[1]:,.0f}M'


# Reader-facing wording for the ledger's outlook notes (the ledger keeps the original text).
NOTE_TEXT = {
    'BioShock 2 moved out of the fourth quarter.': 'Revised after BioShock 2 moved out of the fourth quarter.',
    'Preliminary estimates for the completed fourth quarter.': 'Preliminary estimate for the completed fourth quarter.',
    'Distribution is discontinued. The forward comparison retains the consolidated year-ago release. Latest quarter '
    'comparisons use the recast figures.':
        'The guide excludes the sold distribution business. The year-ago base is the published quarter, which '
        'includes it: no recast year-ago quarter is public yet.',
    'Calendar change. No matching prior quarter in the statements then available. Use the reported quarterly growth '
    'rate.': 'After the calendar change no matching year-ago quarter is published, so BASE uses the latest reported '
             'growth.',
    'First deferral-adjusted outlook comparisons use the year-ago reported quarter before separate reporting began.':
        'The year-ago base is reported revenue: adjusted revenue for that quarter was not yet published.',
    'Annual range uses the more precise dollar amounts in the outlook table.':
        'The annual range uses the dollar amounts in the outlook table.',
    'Standalone outlook before the proposed combination.': 'The outlook excludes Zynga.',
    'Includes Zynga from acquisition against a standalone prior-year quarter.':
        'The guide includes Zynga; the year-ago quarter does not.',
    'Year-ago comparison includes just 39 days of Zynga.': 'The year-ago quarter includes only 39 days of Zynga.',
}


def annual_base(g, year, annual, prints, as_of):
    """Method r3: the latest full year on the guide's revenue measure, as (revenue, its source or None), or None when
    r2's quarter input stands: the guided year is not the one after the history's latest year (the calendar change), a
    notice lowers the year without a new range (no figure is derived), or no full year on that measure is published."""
    if g['fy'] != year + 1 or 'cut' in g:
        return None
    if g['basis'] == 'GAAP':
        return annual['revenue'], None
    q4 = next((p for p in prints if p['fy'] == year and p['q'] == 4 and p['published'] <= as_of and p['metric']
               and p['metric']['label'] == 'Non-GAAP revenue' and p['metric'].get('annual')), None)
    return (q4['metric']['annual'], q4['sources'][0]) if q4 else None


def outlook(g, latest, growth, names, yearly=None):
    period = g['next_quarter']
    basis = g['basis']
    label = f'{period} {basis} revenue'
    quarter = f"{label} {dollars(g['quarter'])}"
    if 'base' in g:
        guide = tuple(round(pct(x, g['base']), 1) for x in g['quarter'])
        base = f"{g['base']:,.3f}".rstrip('0').rstrip('.')
        quarter += (f" against ${base}M a year earlier ({names[g['base_source']]}), "
                    f"{guide[0]:+.1f}% to {guide[1]:+.1f}%")
    else:
        guide = (round(growth, 1),) * 2
        period, label = latest['quarter'], latest['quarter'] + ' reported revenue'
    annual = f"FY{g['fy']} {basis} revenue"
    notes = [f"Outlook ({names[g['source']]}): {quarter}."]
    quarter_guide = guide
    if 'cut' in g:
        notes.append(f"{annual} {dollars(g['annual'])} in the {names[g['initial_source']]}.")
    elif yearly:
        base, sid = yearly
        guide = tuple(round(pct(x, base), 1) for x in g['annual'])
        where = f" ({names[sid]})" if sid else ''
        notes.append(f"{annual} {dollars(g['annual'])} against ${base:,.1f}M in FY{g['fy'] - 1}{where}, "
                     f"{guide[0]:+.1f}% to {guide[1]:+.1f}%: the r3 rule takes this full-year growth for BASE and the "
                     'growth factor.')
        period, label = f"FY{g['fy']}", annual
    else:
        notes.append(f"{annual} {dollars(g['annual'])}.")
    if 'annual_eps' in g:
        notes.append(f"GAAP EPS {dollars(g['annual_eps'], True)} for the year.")
    if 'annual_non_gaap_eps' in g:
        notes.append(f"Adjusted EPS {dollars(g['annual_non_gaap_eps'], True)} for the year (not used: it excludes "
                     'recurring costs).')
    if 'operational' in g:
        notes.append(f"{g['operational']}, reported separately: {dollars(g['quarter_operational'])} for the quarter, "
                     f"{dollars(g['annual_operational'])} for the year.")
    if 'continuing' in g:
        c = g['continuing']
        notes.append(f"Updated guide without distribution: {dollars(c['quarter'])} for {g['next_quarter']}, "
                     f"{dollars(c['annual'])} for FY{g['fy']}, adjusted EPS {dollars(c['annual_non_gaap_eps'], True)}.")
    if 'note' in g:
        notes.append(NOTE_TEXT.get(g['note'], g['note']))
    fy_label = annual + ' midpoint'
    if 'cut' in g:
        fy_label += f" ({names[g['initial_source']]}, before the Max Payne 3 cut)"
    return dict(FWD_GUIDE=guide, FWD_GUIDE_LABEL=label, FWD_PERIOD=period, FWD_BASIS_SHORT=label,
                GUIDE_TEXT=' '.join(notes), FY_REVENUE_B=sum(g['annual'])/2000,
                FY_REVENUE_LABEL=fy_label, BASE_FROM_ANNUAL=bool(yearly), QUARTER_GUIDE_PCT=quarter_guide)


# Reader-facing context for company notices, by publication date; an empty string prints the quote alone.
READINGS = {
    '2008-02-25': 'The board rejected it; the share price can carry a bid premium.',
    '2008-03-14': 'The scenarios still value Take-Two on its own.',
    '2008-04-22': 'The scenarios still value Take-Two on its own.',
    '2008-09-05': '',
    '2008-09-22': 'A one-time payment, not a dividend.',
    '2009-07-14': '',
    '2009-12-04': 'Preliminary figures; the full fourth-quarter statement follows.',
    '2009-12-22': '',
    '2010-03-04': 'Reported results now exclude distribution, and the release recasts the year-ago quarter.',
    '2010-10-26': 'Results for the quarter to October 2010 will overlap the new calendar.',
    '2013-02-06': '',
    '2013-09-19': 'Retail sell-through, not Take-Two revenue.',
    '2013-09-20': 'Retail sell-through, not Take-Two revenue.',
    '2016-08-03': '',
    '2018-08-03': 'Year-on-year revenue changes compare Topic 606 with the previous standard.',
    '2020-11-11': '',
    '2021-01-13': '',
    '2022-01-11': 'Reported history excludes Zynga until the deal closes.',
    '2022-05-26': 'The outlook in force still excludes Zynga.',
    '2022-08-09': 'Year-on-year comparisons include acquired Zynga revenue and the shares issued for it.',
    '2024-03-28': '',
    '2024-06-12': '',
    '2025-05-02': 'The notice gives no new revenue range.',
    '2025-05-23': '',
    '2025-11-07': '',
    '2026-11-10': '',
    '2026-11-20': 'Retail sell-through, not Take-Two revenue.',
}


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
    names = doc_names(facts)
    profile = filing_profile(annual_doc, as_of, names)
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
    ids = [sid for c in cal['changes'].values() for sid in c['sources']]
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
    anchor_cap.check(as_of, fy, fy if gaap > 0 else max(eps_hist))
    revenues = {y: a['revenue'] / 1000 for y, a in history.items()}
    shares = {y: a['shares'] / 1000 for y, a in history.items()}
    annual = history[year]
    margin = 100 * annual['operating'] / annual['revenue']
    notes = []
    if latest['quote']:
        notes.append(f"The release names its drivers: “{latest['quote']}…”")
    metric = latest['metric']
    if metric:
        notes.append(f"{metric['label']} ${metric['current']:,.1f}M vs ${metric['prior']:,.1f}M "
                     f"({pct(metric['current'],metric['prior']):+.1f}% YoY). The signals use GAAP revenue.")
    if 'marketing' in filed.get('year_ago', {}):
        notes.append('The 10-Q reports prior-year marketing of $91.821M. The earnings release transposed that amount '
                     'with general and administrative expenses of $74.833M.')
    if 'shares' in filed.get('actual', {}):
        notes.append(f"Diluted common shares are {current['shares']:.3f}M from the 10-Q EPS note "
                     f"({latest['actual']['shares']:.3f}M in the release).")
    if recurrent is not None:
        notes.append(f"Recurrent consumer spending accounted for {recurrent}% of quarterly GAAP net revenue.")
        if recurrent != latest['recurrent_pct']:
            notes.append(f"The {correction['published']} amended release replaces the original {latest['recurrent_pct']}% share.")
    if current.get('goodwill_impairment') and current['goodwill_impairment'] != annual.get('goodwill_impairment'):
        notes.append(f"{quarter} includes a goodwill impairment of ${current['goodwill_impairment']:,.1f}M.")
    if annual.get('goodwill_impairment'):
        charge = annual['goodwill_impairment']
        remainder = annual['operating'] + charge
        what = 'an operating loss' if remainder < 0 else 'operating income'
        notes.append(f"FY{year} includes a goodwill impairment of ${charge:,.1f}M. Adding back only this charge "
                     f"leaves {what} of ${abs(remainder):,.1f}M ({remainder / annual['revenue']:+.1%} of sales), "
                     "before interest and tax; the bridge keeps the published net margin.")
    if quarter == 'Q4 FY2008':
        notes.append('Annual adjusted EPS removes share compensation as well as unusual charges, so the model keeps GAAP EPS.')
    if quarter == 'Q1 FY2010':
        seq = None
        notes.append('Distribution left the reported perimeter with its sale, so no sequential growth is shown.')
    if quarter.startswith('Three') or quarter == 'Q3 FY2011':
        if quarter == 'Q3 FY2011':
            seq = None
        notes.append('The October period overlaps the March fiscal calendar. The bridge excludes the five-month transition.')
    if march and minus_years(as_of, 10) < '2010-04-01':
        # Only while the ten-year P/E window still reaches the October fiscal years.
        notes.append('Year-end is now March 31. In the P/E window, November 2009 to March 2010 forms its own '
                     'period apart from the earlier October years.')
    if 'stub' in vintage:
        notes.append('The transition filing updates prior years for discontinued operations.')
    if excluded:
        notes.append('P/E history omits ' + ', '.join(f'FY{y}' for y in excluded) + '.')
    if year in excluded:
        notes.append(f'The bridge check carries the FY{year} loss margin; only positive EPS enters P/E.')
    if g['basis'] != 'GAAP':
        notes.append('The revenue outlook is deferral-adjusted (non-GAAP); the bridge applies GAAP geography and net '
                     'margin to it only as a check.')
    for e in events:
        if e['kind'] == 'calendar' and march:
            continue
        reading = READINGS.get(e['published'], e['reading'])
        doc = names[e['source']]
        notes.append(f"{doc[:1].upper() + doc[1:]}: “{e['quote']}”." + (f' {reading}' if reading else ''))
    groups = [(name, amount / 1000, pct(amount, prior)) for name, (amount, prior) in latest['geography'].items()]
    # Method r3: the full-year guide feeds BASE when a full year on its revenue measure precedes it.
    yearly = annual_base(g, year, annual, public('prints'), as_of)
    if yearly and yearly[1]:
        ids.append(yearly[1])
    fallback = ('' if yearly else
                'the Max Payne 3 notice lowers the year without a new range, and no figure is derived' if 'cut' in g else
                f'FY{fy} does not follow FY{year}, the latest full year in the history' if fy != year + 1 else
                f'no FY{year} {g["basis"]} revenue is published to compare the annual range with')
    # From March 2010 the outlook excludes distribution (the December 2009 table reprints the consolidated range).
    if yearly and g.get('note', '').startswith('Distribution is discontinued'):
        notes.append(f'The FY{fy} outlook excludes the sold distribution business and FY{year} includes it: no recast '
                     'year is public yet, so the comparison is kept as published, as for the quarter.')
    # Date-specific text for the structural rows, KEY TRIGGER and catalysts, from this date's facts only.
    doc_fy = annual_doc['fiscal_year']
    year_end = f"{'October' if doc_fy <= 2009 else 'March'} 31, {doc_fy}"
    share = annual_doc['franchise_share']
    franchise = (f"Grand Theft Auto {share:.1f}% of FY{doc_fy} net revenue ({names[annual_doc['source']]})"
                 if share is not None else f"no franchise share in the {names[annual_doc['source']]}")
    if year - 1 in history:
        change = pct(annual['revenue'], history[year-1]['revenue'])
        franchise += f"; FY{year} revenue ${annual['revenue']:,.1f}M ({f'{change:+.1f}%' if abs(change) >= .05 else 'flat'})"
    if recurrent is not None:
        franchise += f"; recurrent consumer spending {recurrent}% of {quarter} revenue"
    first = min(shares)
    capital = (f"no dividend ever paid; diluted shares {shares[year]*1000:.1f}M in FY{year} vs "
               f"{shares[first]*1000:.1f}M in FY{first}; cash ${annual_doc['cash']:,.1f}M at {year_end}")
    for e in events:
        if e['kind'] == 'equity':
            capital += f"; “{e['quote']}” ({names[e['source']]})"
    nxt = g['next_quarter']
    if 'base' in g:
        lo, hi = (pct(x, g['base']) for x in g['quarter'])
        read = f"{g['basis']} revenue against the {dollars(g['quarter'])} guide ({lo:+.1f}% to {hi:+.1f}% YoY)"
    else:
        read = (f"{g['basis']} revenue against the {dollars(g['quarter'])} guide "
                '(no published year-ago quarter, so BASE uses reported growth)')
    if 'cut' in g:
        read += f"; FY{fy} revenue {dollars(g['cut'])} lower after the Max Payne 3 move"
    mkt, rd = sig['marketing_pp'], sig['research_pp']
    way = lambda x: 'faster' if x > 0 else 'slower'
    costs = (f"marketing and R&D grew {abs(mkt):.1f}pp and {abs(rd):.1f}pp {way(mkt)} than revenue" if way(mkt) == way(rd)
             else f"marketing grew {abs(mkt):.1f}pp {way(mkt)} than revenue and R&D {abs(rd):.1f}pp {way(rd)}")
    trigger = (f"The bear case needs a launch to slip or sell poorly after its costs are spent. In {quarter} operating "
               f"margin was {sig['margin']:.1f}%, and {costs}. Next read: {nxt} {read}.")
    notices = [e for e in events if e['kind'] == 'schedule']
    if notices:
        e = notices[-1]
        trigger += f" Latest title notice ({names[e['source']]}): “{e['quote']}”."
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
    constants = {
        'TICKER': SYMBOL, 'YAHOO_SYMBOL': YAHOO_SYMBOL, 'COMPANY': facts['company'], 'EXCHANGE': facts['exchange'],
        'AS_OF': as_of, 'PRICE_DATE': as_of,
        'METHODOLOGY': 'house v2 (EPP-distance adjustment), 6-section format, retro method r4, Take-Two rule T',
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
        'RULE_T': rule_t(cal['changes']), 'RULE_T_SOURCES': {k: c['sources'] for k, c in cal['changes'].items()},
        'RECURRENT_REVENUE_PCT': recurrent,
        'GTA_PROFILE': (annual_doc['fiscal_year'], annual_doc['franchise_share']),
        'LATEST_USD_M': current, 'YEAR_AGO_USD_M': prior, 'QUARTER_METRIC': metric,
        'LATEST': dict(sig, quarter=quarter, release=latest['published'], sales_b=current['revenue'] / 1000,
                       net_b=current['net'] / 1000, seq_pct=seq),
        'PREV_SALES': (pct(previous['actual']['revenue'], previous['year_ago']['revenue']), previous['quarter']),
        'EPP_TODAY_EPS': eps_now, 'EPS_LABEL': label, 'ANCHOR_FY': anchor,
        'GUIDE_USD_M': {k:v for k,v in g.items() if k not in ('fy', 'note')},
        **outlook(g, latest, sig['sales_pct'], names, yearly), 'R3_FALLBACK': fallback,
        'MARGIN_GUIDED': False, 'FY_MARGIN_BASE': margin, 'CHECK_NET_MARGIN': annual['net'] / annual['revenue'],
        'SHARES_DIL_B': current['shares'] / 1000, 'SHARE_BASIS': 'quarterly average diluted shares',
        'GROUPS': groups, 'GROUPS_BASIS': f'{quarter} geographic mix',
        'SIGNAL_DOCS': list(dict.fromkeys(names[sid] for sid in signal_ids)), 'HISTORY_DOC': names[vintage['source']],
        'CATALYST_1': f"(1) {nxt} release — {read}",
        'SHARE_GAIN_TEXT': f"Franchise: {franchise}",
        'BALANCE_TEXT': (f"Cash only: ${annual_doc['cash']:,.1f}M of cash and equivalents at {year_end} "
                         f"({names[annual_doc['source']]}); debt is not tracked"),
        'REVENUE_TEXT': ' '.join(notes), 'CAPITAL_RETURN': capital,
        # GENAI stays off watch by scope (see REVIEWED_THEMES); the theme slot is neutral and no theme pair applies.
        'THEME_FACTORS': [], 'THEME_SIGNAL_NAME': 'Disruption risk (neutral)',
        'THEME_SIGNAL_TRIGGER': 'Franchise displacement emerges',
        'THEME_SUMMARY': 'no evidence of franchise displacement',
        'KEY_TRIGGER_TEXT': trigger,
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
        try:
            print(f'{as_of} | {build(as_of, facts, raw, spx, engine, args.out)}')
        except anchor_cap.StaleAnchor as skipped:
            print(f'{as_of} | skipped: {skipped}')


if __name__ == '__main__':
    main()
