#!/usr/bin/env python3
"""Build Deutsche Telekom ADR retrospectives from the dated DTEGY ledger.

Usage: python3 retro/build_dtegy.py --weekly 2008-01-01 2009-12-31
Regenerate inputs with retro/generators/dtegy/gen_dtegy.py.

The domestic and international bridge, EPS growth and signals use euros. The
USD price of a single ADR represents one ordinary share. For daily P/E we
translate current-FY earnings with that session's last public ECB rate. For
today's anchor, dividend and projections we hold the latest rate constant.
IFRS diluted EPS is retained subject to the house distortion tests. Special
factors include recurring workforce costs, so the issuer's adjusted earnings
and adjusted EPS guidance are shown separately. No numeric group revenue
growth or operating margin assumption is inferred from EBITDA or cash flow.
"""
import argparse
from bisect import bisect_right
from datetime import date
from functools import lru_cache
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import retro_tool
import anchor_cap
from build_acn import MONTHS, load_series, minus_years, weekly_dates

SYMBOL = 'DTEGY'
FACTS = HERE / 'facts' / 'DTEGY.json'
ENGINE = HERE / 'templates' / 'dtegy_engine.py.tmpl'
OUT = HERE.parent / 'staging' / 'retrospective' / SYMBOL
THRESHOLDS = dict(revenue=[-2, 1, 4, 18], ebitda=[-40, -19, 2, 43],
                  ebit=[-8810, -4510, -210, 4910], cash=[-2130, -1140, -150, 480],
                  profit=[-1209, -603, 3, 354])


def last(rows, as_of):
    return next(row for row in reversed(rows) if row['published'] <= as_of)


def pct(a, b):
    return round((a - b) / abs(b) * 100, 1)


def quarter_end(fy, q):
    """Deutsche Telekom's fiscal year is the calendar year."""
    return f"{fy}-{('03-31', '06-30', '09-30', '12-31')[q - 1]}"


def signals(p, preceding):
    a, b = p['current'], p['prior']
    def margin(field):
        return round((a[field] / a['revenue'] - b[field] / b['revenue']) * 10000, 1)
    return dict(quarter=p['quarter'], release=p['published'], sales_b=a['revenue'] / 1000,
                sales_pct=pct(a['revenue'], b['revenue']), seq_pct=pct(a['revenue'], preceding['current']['revenue']),
                ebitda_pct=pct(a['ebitda'], b['ebitda']), ebit_bp=margin('ebit'),
                cash_bp=margin('cash'), profit_pct=pct(a['profit'], b['profit']))


def operating_bridge(p, annual):
    """Use each release's own comparatives, including revised geographic mix."""
    current, prior = annual['current'], annual['prior']
    total = current['revenue'] - prior['revenue']
    abroad = (current['revenue'] * current['intl'] - prior['revenue'] * prior['intl']) / 100
    a, b = p['current'], p['prior']
    delta = {k: a[k] - b[k] for k in ('ebitda', 'ebit', 'cash', 'profit')}
    ytd, old = (current, prior) if p['q'] == 4 else (p['ytd'], p['prior_ytd'])
    return dict(
        SALES_MIX=(f"FY{annual['fy']} sales change (€m). Group {total:+,}, "
                   f"of which international {abroad:+,.0f} and Germany {total - abroad:+,.0f} "
                   "based on rounded revenue shares."),
        CASH_BRIDGE=(f"{p['quarter']} change from a year ago (€m). EBITDA {delta['ebitda']:+,}, "
                     f"EBIT {delta['ebit']:+,}, operating cash {delta['cash']:+,}, "
                     f"profit attributable to the parent {delta['profit']:+,}."),
        YTD_MONTHS=3 * p['q'], YTD_GROWTH=pct(ytd['revenue'], old['revenue']),
        GROUP_AFTER_TAX_M=current['pretax'] - current['tax'], PARENT_PROFIT_M=current['profit'])


def rule_t(rt):
    """Rule T over the ten FY1997-FY2006 changes in the fact sheet (HGB to FY2003, then IFRS): XBULL the best,
    BULL the median, BASE the worst, BEAR one median-to-worst step beyond it. Growth is over the absolute prior
    amount; margins are in basis points. Rounded half up to whole percent and to 10 bp."""
    assert rt['published'] <= '2008-01-04'    # the first weekly date
    for k in THRESHOLDS:
        changes = rt['changes'][k]
        assert sorted(map(int, changes)) == list(range(1997, 2007))
        values = []
        for y, c in changes.items():
            a, b = c['prior'], c['current']
            if k in ('ebit', 'cash'):
                def margin(r):
                    amount = r['cash'] if k == 'cash' else r.get('operating', r.get('ordinary', 0) - r.get('financial', 0))
                    return amount / r['revenue']
                v = round((margin(b) - margin(a)) * 10000, 1)
            else:
                v = round((b[k] - a[k]) / abs(a[k]) * 100, 2)
            assert v == c['value'] == rt['values'][k][y] and c['source'] in rt['sources']
            values.append(v)
        s = sorted(values)
        med = (s[4] + s[5]) / 2
        unit = 10 if k in ('ebit', 'cash') else 1
        assert [math.floor(x / unit + .5) * unit for x in (2 * s[0] - med, s[0], med, s[-1])] == THRESHOLDS[k]
    assert rt['thresholds'] == THRESHOLDS
    return rt['thresholds']


def price_fields(as_of, prices, spx, fx_rows, history, adjusted=False, fixed_fx=False, guide=None):
    """The adjusted and fixed-FX switches are for the separate sensitivity tests only."""
    fx = {r['published']: r['usd_per_eur'] for r in fx_rows if r['published'] <= as_of}
    fx_dates = sorted(fx)
    rate = fx[fx_dates[-1]]
    def convert(d):
        if fixed_fx:
            return rate
        i = bisect_right(fx_dates, d)
        assert i > 0 and (date.fromisoformat(d) - date.fromisoformat(fx_dates[i-1])).days <= 6
        return fx[fx_dates[i-1]]

    eps = {int(k): v for k, v in history['adjusted_sensitivity' if adjusted else 'eps_normalized'].items()}
    fy = history['fy'] + 1
    anchor = eps[max(eps)] if guide is None else guide
    by_year = {**eps, fy: anchor}
    days = sorted(d for d in prices if d <= as_of)
    price = prices[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    common = [d for d in yr if d in spx]
    def demean(series):
        log = [math.log(series[d][2] / series[p][2]) for d, p in zip(common[1:], common)]
        avg = sum(log) / len(log)
        return [r - avg for r in log]
    stock, market = demean(prices), demean(spx)
    beta = sum(a*b for a, b in zip(stock, market)) / sum(r*r for r in market)
    low = min(yr, key=lambda d: prices[d][2])
    start = min(int(y) for y in history['revenue_m'])
    window = [d for d in days if d > minus_years(as_of, 10) and int(d[:4]) >= start]
    year = lambda d: min(int(d[:4]), fy)
    gaps = sorted({year(d) for d in window if year(d) not in by_year})
    assert adjusted or set(gaps) <= {int(y) for y in history['eps_excluded']}
    pe = {d: prices[d][2] / (by_year[year(d)] * convert(d)) for d in window if year(d) in by_year}
    ordered = sorted(pe.values())
    pctls = {'p5': .05, 'p10': .1, 'p25': .25, 'median': .5, 'p75': .75, 'p90': .9, 'max': 1}
    bands = {k: round(ordered[int(q * (len(ordered) - 1))], 1) for k, q in pctls.items()}
    minima = {}
    for d, value in pe.items():
        minima[d[:4]] = min(minima.get(d[:4], (value, d)), (value, d))
    span = (date.fromisoformat(as_of) - date.fromisoformat(window[0])).days / 365.25
    label = ('10-yr' if span > 9.9 else f'{span:.1f}-yr') + ''.join(f' ex-FY{y%100:02d}' for y in gaps)
    return dict(CURRENT_PRICE=round(price, 2), USD_PER_EUR=rate, FX_DATE=fx_dates[-1], EPS_NORM=eps,
                EPP_TODAY_EPS=anchor * rate, PE_PCTL=bands,
                PE_NOW_PCTL=round(100 * sum(v <= pe[as_of] for v in ordered) / len(ordered)),
                YEARLY_MIN_PE=[(y, round(p, 1), d) for y, (p, d) in minima.items()], WINDOW_LABEL=label,
                VOL_ANNUAL_PCT=round(math.sqrt(252*sum(r*r for r in stock)/len(stock)), 3),
                VOL_BETA=round(beta, 2), VOL_52W_LOW=round(min(prices[d][1] for d in yr), 2),
                VOL_52W_HIGH=round(max(prices[d][0] for d in yr), 2), REF_LOW=round(prices[low][2], 2),
                REF_LOW_LABEL=MONTHS[int(low[5:7])-1])


@lru_cache(None)
def live_dates():
    return {t: v['live_from'] for t, v in retro_tool.load_taxonomy()['themes'].items()}


WATCHED = ('OFFSHORE', 'CLOUD', 'STREAMING', 'GENAI')
AREA = dict(OFFSHORE='IT services', CLOUD='IT services', STREAMING='TV', GENAI='IT services')
LEAD = dict(OFFSHORE='Price pressure in IT services', CLOUD='Cloud and IT outsourcing', STREAMING='Pay TV',
            GENAI='IT services')
PAIR_LABELS = dict(CLOUD=('Cloud services', 'Deutsche Telekom sells them as well', 'Cloud competition'),
                   OFFSHORE=('Offshore delivery', 'T-Systems uses it as well', 'Offshore price pressure'))


def report_name(doc):
    """Name an annual report as a reader would, with its release date."""
    german = 'en' in doc['quotes']['competition']
    return f"FY{doc['source'][1:5]} annual report{', German edition' if german else ''} ({doc['published']})"


def said(quote, english_only=False, trim=False):
    """A verbatim quote; fragments of one passage are joined with an ellipsis. German adds our translation.
    trim drops a closing full stop so the quote can sit inside a longer sentence."""
    text = ' … '.join(quote['text']) if isinstance(quote['text'], list) else quote['text']
    en = quote.get('en')
    if trim:
        text, en = text.rstrip('.'), en and en.rstrip('.')
    if en is None:
        return f"'{text}'"
    if english_only:
        return f"'{en}' (our translation)"
    return f"'{text}' (in English: '{en}')"


def joined(items):
    items = list(items)
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


def profile(doc, as_of, annual):
    """Point-in-time profile from verbatim, dated annual-report quotes (retro/facts/DTEGY.json profiles)."""
    sid, quotes = doc['source'], doc['quotes']
    live = {k for k, pub in live_dates().items() if pub <= as_of}
    peripheral = {'ECOMMERCE', 'ENERGY_TRANSITION', 'EV', 'GLP1', 'CRYPTO'}
    if live - peripheral - set(WATCHED):
        raise ValueError(f'{as_of} needs review of a new disruption theme')
    report = report_name(doc)
    # A live theme goes on watch only when this report has a sentence that matches it.
    watches = [dict(theme=theme, evidence=[sid], status='live, adjacent to the networks; no market read',
                    reason=f"{LEAD[theme]}. {report}: {said(quotes[theme])}")
               for theme in WATCHED if theme in live and theme in quotes]
    themes = [w['theme'] for w in watches]
    areas = joined(dict.fromkeys(AREA[t] for t in themes))
    fy = doc['source'][1:5]
    why = (f"Deutsche Telekom's {report} says {said(quotes['competition'], trim=True)}. That is a competition "
           f"and regulation risk, not an obsolescence one. International business was {annual['intl']:.1f}% of "
           f"FY{fy} revenue and year-end net debt was €{doc['net_debt_bn']:.1f}bn.")
    if themes:
        why += (f" {joined(themes)} {'is' if len(themes) == 1 else 'are'} on watch through the {areas} "
                f"business{'es' if ' and ' in areas else ''} the same report describes; no dated evidence shows "
                "the market pricing displacement of Deutsche Telekom's networks.")
    pair = quotes.get('pair')
    factors = []
    if pair and pair['theme'] in themes:
        own, comment, risk = PAIR_LABELS[pair['theme']]
        factors = [(f"{own}: {said(pair['own'], True)} — {comment}", 0.20, 0.10),
                   (f"{risk}, {report}: {said(pair['risk'], True)}", -0.20, 0.10)]
    note = f"Competition — {report}: {said(quotes['competition'])}"
    return dict(kind='DURABLE', risk=2, evidence=[sid], theme_watch=watches, why=why), note, factors


def literal(value):
    """Avoid four-digit quantities being mistaken for future calendar references."""
    if isinstance(value, float):
        return re.sub(r'(?<=\.)(20\d)(\d)\b', r'\1_\2', repr(value))
    return repr(value)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw or not '2008-01-01' <= as_of <= '2026-12-11':
        raise ValueError(f'{as_of} outside the supported ADR sessions')
    if retro_tool.split_factor(retro_tool.chart(SYMBOL), as_of) != 1:
        raise ValueError('An ADR factor requires a share-basis review')
    h = last(facts['history_vintages'], as_of)
    doc = last(facts['profiles'], as_of)
    dividend = last(facts['dividends'], as_of)
    venue = last(facts['listings'], as_of)
    public = [p for p in facts['prints'] if p['published'] <= as_of]
    prev, p = public[-2:]
    fy = h['fy'] + 1
    assert fy == p['fy'] + int(p['q'] == 4)
    if p['q'] == 4:
        assert p['published'] == h['published'] and p['subtract'] == prev['source']
    profile_data, risk, theme_factors = profile(doc, as_of, h['current'])
    assert h['published'] == doc['published'] == dividend['published']
    market = price_fields(as_of, raw, spx, facts['fx'], h)
    latest = signals(p, prev)
    growth = latest['sales_pct']
    rate = market['USD_PER_EUR']
    prior, current = h['prior'], h['current']
    a, b = p['current'], p['prior']
    quarter = p['quarter']
    source_ids = facts['rule_t']['sources'] + h['sources'] + [venue['source'], 'R2007Q3', dividend['source']]
    for item in (p, prev):
        source_ids.append(item['source'])
        if item['q'] == 4:
            source_ids.append(item['subtract'])
    for item in [v for v in facts['history_vintages'] if v['published'] <= as_of][-10:]:
        source_ids += item.get('date_sources', [])
    source_ids += [doc['source'], f"R{max(2006, fy-2)}Q4"]
    events = [v for v in facts['events'] if h['published'] <= v['published'] <= as_of]
    if any(e['source'] == 'SprintClose' for e in events):
        events = [e for e in events if 'conditional' not in e['note']]
    source_ids += [e['source'] for e in events]
    sources = [dict(id=k, **facts['sources'][k]) for k in dict.fromkeys(source_ids)]
    sources += [
        dict(id='ECB', published=market['FX_DATE'], title='ECB daily euro reference exchange rates', url=facts['sources']['ECB']['url'],
             supports='USD per EUR through this fixing. Last public rate for non-publication days.'),
        dict(id='Y0', published=as_of, title='Yahoo Finance ADR closes and S&P 500',
             url='https://finance.yahoo.com/quote/DTEGY/history',
             supports='ADR price, trailing high and low, volatility, beta and daily P/E through this session.'),
    ]
    if as_of >= '2019-10-16':
        sources.append(dict(id='ADR19', published=min(as_of, '2019-10-31'),
                            title='Deutsche Telekom ADR trading history from Macrotrends',
                            url='https://www.macrotrends.net/stocks/charts/DTEGY/deutsche-telekom/stock-price-history',
                            supports='Daily USD ADR quotes for the October trading sessions beginning on October 16, 2019.'))
    assert all(s['published'] <= as_of for s in sources)
    groups = []
    for name in ('Germany', 'International'):
        def segment(row):
            pct_share = row['intl'] if name == 'International' else 100 - row['intl']
            return row['revenue'] * pct_share / 100000
        groups.append((name, round(segment(current), 6), pct(segment(current), segment(prior))))
    eps_year = max(market['EPS_NORM'])
    anchor_cap.check(as_of, fy, eps_year)
    euro_eps = market['EPS_NORM'][eps_year]
    excluded = {int(y): v['eps'] for y, v in h['eps_excluded'].items()}
    gap_text = ', '.join(f'FY{y} €{v:.2f}' for y, v in sorted(excluded.items()))
    earnings_note = (f"FY{fy}E carries FY{eps_year} diluted EPS of €{euro_eps:.2f} at today's ECB rate; "
                     "Deutsche Telekom gives no IFRS EPS guidance")
    if h['fy'] > eps_year:
        stale = [f'FY{y}' for y in range(eps_year + 1, h['fy'] + 1)]
        age = h['fy'] - eps_year
        earnings_note += (f". {joined(stale)} EPS {'fails' if age == 1 else 'fail'} the screen, so the anchor is "
                          f"{age} year{'s' if age > 1 else ''} older than the latest accounts")
    history_note = ('The screen omits a loss year and any year whose IFRS profit is below half or above twice profit '
                    "before special factors, which include recurring staff costs. "
                    + (f'Omitted in this vintage: {gap_text}.' if gap_text
                       else 'No year in this vintage fails it; the usable history starts after the omitted FY2004.'))
    # Read the next print against the annual outlook and its latest update public on the date.
    updates = [e for e in events if 'outlook' in e['note']]
    updates = [e['note'] for e in updates if e['published'] == updates[-1]['published']] if updates else []
    outlook = doc['outlook'].split('. ')[0].rstrip('.').replace('The annual outlook', f'the FY{fy} outlook', 1) + '.'
    outlook += ''.join(f' {u}' for u in updates if 'EBITDA' in u or len(updates) == 1)
    guide_text = (f"{doc['outlook']} No target gives an IFRS EPS or operating margin step, so BASE takes "
                  f"{quarter} reported revenue growth in euros ({growth:+.1f}%).")
    # The Sprint closing as public on the date (the replay check removes later facts).
    close = next((e['published'] for e in facts['events'] if e['source'] == 'SprintClose' and e['published'] <= as_of), None)
    notes = [x['note'] for x in events]
    growth_label = f'{quarter} reported revenue growth'
    if close and quarter_end(p['fy'] - 1, p['q']) < close <= quarter_end(p['fy'], p['q']):
        growth_label += ' including Sprint'
        # Acquired growth: said once here, so the dated Sprint notes behind it are not repeated.
        guide_text += (f" That growth includes Sprint, which T-Mobile US consolidated from {close} and the year-ago "
                       "quarter does not include. Method r2 keeps acquired revenue in growth.")
        notes = [n for n in notes if 'Sprint' not in n]
    if notes:
        guide_text += ' ' + ' '.join(notes)
    geo = f"{current['intl']:.1f}% of FY{fy-1} revenue is international"
    dividend_note = (f"FY{dividend['fy']} gross dividend proposal €{dividend['annual']:.2f} per ordinary share "
                     f"(${dividend['annual'] * rate:.2f} per ADR at current FX, before fees and withholding)")
    planned = [e for e in events if 'planned' in e['note']]
    if planned:
        amount = re.search(r'€[\d.]+', planned[-1]['note']).group()
        dividend_note += f"; a planned {amount} for FY{fy}, subject to approval ({planned[-1]['published']})"
    target = (p['fy'], p['q'] + 1) if p['q'] < 4 else (p['fy'] + 1, 1)
    # The same release a year earlier: a quarter, or for Q4 the annual report (FY2006 precedes the quarterly series).
    earlier = [x['published'] for x in public if (x['fy'], x['q']) == (target[0] - 1, target[1])]
    earlier += [v['published'] for v in facts['history_vintages']
                if target[1] == 4 and v['fy'] == target[0] - 1 and v['published'] <= as_of]
    next_print = f"Q{target[1]} {target[0]} release" + (f" (a year earlier on {earlier[0]})" if earlier else '')
    revenue_change = pct(current['revenue'], prior['revenue'])
    quarter_note = (f"Quarter versus year ago (€m). Revenue {a['revenue']:,} vs {b['revenue']:,}, EBITDA {a['ebitda']:,} "
                    f"vs {b['ebitda']:,}, EBIT {a['ebit']:,} vs {b['ebit']:,}, operating cash {a['cash']:,} vs "
                    f"{b['cash']:,}, parent profit {a['profit']:,} vs {b['profit']:,}.")
    basis = ('FY less nine months, with comparative columns as published.' if p['q'] == 4
             else 'Interim summary, three-month columns as published.')
    watch = [w['theme'] for w in profile_data['theme_watch']]
    constants = dict(
        TICKER=SYMBOL, LISTED_SYMBOL=venue['symbol'], EXCHANGE=venue['exchange'], COMPANY=facts['company'],
        AS_OF=as_of, PRICE_DATE=as_of,
        METHODOLOGY='House v2, EPP distance, six sections and robustness. Retro method r4. EUR operations, USD ADR.',
        SOURCES=sources, PIT_PROFILE=profile_data, FILING_RISK=risk, REQUIRED_RETURN=.15, HORIZON_YEARS=2,
        **market, EPS_EXCLUDED=excluded, HISTORY_NOTE=history_note,
        REVENUE_HIST={int(y): v/1000 for y, v in h['revenue_m'].items()},
        SHARES_HIST={int(y): v for y, v in h['diluted_shares_m'].items()},
        FY_E=f'FY{fy}E', FY_E_S=f'FY{fy%100:02d}E', FY_H=f'FY{fy+2}E', FY_PREV=f'FY{fy-1}',
        PREV_FY_MARGIN=current['ebit'] / current['revenue'] * 100,
        CHECK_PRETAX_MARGIN=current['pretax'] / current['revenue'] * 100, TAX_RATE=current['tax']/current['pretax'],
        CONS_DIVIDEND=dividend['annual']*rate, VOL_DIVIDEND=dividend['annual']*rate,
        RULE_T=rule_t(facts['rule_t']), LATEST=latest, **operating_bridge(p, h),
        PREV_SALES=(pct(prev['current']['revenue'], prev['prior']['revenue']), prev['quarter']),
        EPS_LABEL=earnings_note, FWD_GUIDE=(growth, growth), FWD_GUIDE_LABEL=growth_label,
        FWD_PERIOD=quarter, FWD_BASIS_SHORT='quarterly sales growth', GUIDE_TEXT=guide_text,
        MARGIN_GUIDED=False, FY_MARGIN_BASE=current['ebit']/current['revenue']*100,
        FY_REVENUE_B=current['revenue']/1000*(1+growth/100), FY_REVENUE_LABEL='latest reported quarter, no group sales range',
        SHARES_DIL_B=current['shares']/1000, GROUPS=groups, GROUPS_BASIS=f'FY{fy-1} domestic and international sales mix',
        NEXT_PRINT=next_print,
        SHARE_GAIN_TEXT=(f"Franchise: FY{fy-1} revenue {revenue_change:+.1f}% to €{current['revenue']/1000:.1f}bn, "
                         f"{current['intl']:.1f}% international; {quarter} EBITDA {latest['ebitda_pct']:+.1f}% YoY"),
        BALANCE_TEXT=(f"FY{fy-1} year-end net debt €{doc['net_debt_bn']:.1f}bn, operating cash flow "
                      f"€{current['cash']/1000:.2f}bn, dividend proposal €{dividend['annual']:.2f} a share"),
        REVENUE_TEXT=f"{basis} {doc['basis']}", QUARTER_TABLE=quarter_note, CAPITAL_RETURN=dividend_note,
        THEME_FACTORS=theme_factors, THEME_SIGNAL_NAME='Adjacent service risks',
        THEME_SIGNAL_TRIGGER='IT or media contracts migrate',
        THEME_SUMMARY=(', '.join(watch) + ' on watch, no market read') if watch else 'no disruption theme on watch',
        CATALYST_1=f"(1) {next_print} — revenue after {growth:+.1f}% YoY in {quarter}; {outlook}",
        CATALYST_3=(f"(3) Operating cash — €{a['cash']:,}m vs €{b['cash']:,}m a year earlier in {quarter} "
                    f"({latest['cash_bp']:+.1f} bp of sales): the cash behind the network build and the dividend"),
        CATALYST_4=f"(4) Currency — {geo}; a weaker euro lowers translated ADR earnings")
    head = (f"#!/usr/bin/env python3\n# Deutsche Telekom, {venue['exchange']} {venue['symbol']}, as of {as_of}.\n"
            "# Generated by retro/build_dtegy.py from retro/facts/DTEGY.json.\n"
            "# EPS_NORM, revenue and operating signals in EUR. ADR prices and projected EPS in USD.\n\n")
    head += ''.join(f'{key} = {literal(value)}\n' for key, value in constants.items())
    folder = Path(out) / as_of
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'model.py').write_text(head + '\n' + engine, encoding='utf-8')
    return quarter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dates', nargs='*')
    parser.add_argument('--weekly', nargs=2, metavar=('START', 'END'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    facts = json.loads(FACTS.read_text(encoding='utf-8'))
    engine = ENGINE.read_text(encoding='utf-8')
    raw, spx = load_series(SYMBOL), load_series('^GSPC')
    dates = args.dates
    if args.weekly:
        dates += weekly_dates(*args.weekly, sorted(raw), facts['prints'])
    for day in sorted(set(dates)):
        try:
            print(day, build(day, facts, raw, spx, engine, args.out))
        except anchor_cap.StaleAnchor as skipped:
            print(day, 'skipped:', skipped)


if __name__ == '__main__':
    main()
