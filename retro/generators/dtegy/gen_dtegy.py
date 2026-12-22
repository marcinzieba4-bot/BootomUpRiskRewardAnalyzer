#!/usr/bin/env python3
"""Regenerate DTEGY.json offline. See verify_sources.py for checks against issuer PDFs and the ECB.

The CSV is a transcription of annual consolidated accounts. Each cell has a source
line and a physical PDF page in sources.json. Interim values are read directly from
the saved rows of each release. Split FY 2022 and 2023 statements use the group
(management) view here to retain the common group perimeter, including towers.
"""
import csv
from copy import deepcopy
import json
from pathlib import Path
import re
import statistics
import math

HERE = Path(__file__).resolve().parent
SOURCES = json.loads((HERE / 'sources.json').read_text(encoding='utf-8'))
METRICS = ['revenue', 'ebitda', 'ebit', 'cash', 'profit']
OUT = HERE.parents[1] / 'facts' / 'DTEGY.json'
ECB = 'https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip'


def report(year, q=4):
    return f'R{year}Q{q}'


def line(key, field):
    return SOURCES[key]['evidence'][field][1]


def check_cell(key, field, target):
    """Allow English and German grouping. Negative signs on the tax line show expenses."""
    v = abs(target)
    t = f'{v:.1f}' if field.endswith(('intl', 'revised_geo', 'geography revision')) else f'{v:.2f}' if isinstance(v, float) else f'{v:,}'
    pattern = re.sub('[.,]', '[,. ]', t)
    if (target < 0 and field != 'tax') or (target > 0 and field == 'tax'):
        pattern = r'\(' + pattern + r'\)'
    assert re.search(r'(?<!\d)' + pattern + r'(?!\d)', line(key, field)), (key, field, target, line(key, field))


def annual_rows():
    data = {}
    with (HERE / 'annual.csv').open() as f:
        for record in csv.DictReader(f):
            year = int(record.pop('year'))
            values = {k: (float(v) if '.' in v else int(v)) for k, v in record.items() if v}
            for field, value in values.items():
                check_cell(report(max(2006, year)), (str(year) + '.' if year < 2006 else '') + field, value)
            data[year] = values
    return data


# Corrections enter only with the later report. Revised cash-flow classifications,
# revised parent income, IAS 19, gross/net recognition and geographic presentation.
CHANGES = {
    2007: [(2006, 'cash', 14222, 'revised_cash'), (2005, 'cash', 15058, 'revised_cash')],
    2008: [(2006, 'profit', 3173, 'revised prior profit'), (2007, 'profit', 571, 'revised_profit'), (2007, 'adjusted_profit', 3005, 'revised_profit')],
    2013: [(2012, 'ebitda', 17995, 'revised_ebitda'), (2012, 'ebit', -3962, 'revised_ebitda'),
           (2011, 'ebitda', 19999, 'revised_ebitda'), (2011, 'ebit', 5563, 'revised_ebitda'),
           (2012, 'profit', -5353, 'revised_profit'), (2011, 'profit', 538, 'revised_profit'),
           (2012, 'adjusted_profit', 2537, 'revised_adjusted'), (2011, 'adjusted_profit', 2879, 'revised_adjusted'),
           (2012, 'eps', -1.24, 'revised_eps')],
    2022: [(2021, 'revenue', 107811, 'revised_revenue'), (2020, 'revenue', 100139, 'revised_revenue'),
           (2020, 'intl', 75.6, 'geography revision')],
    2025: [(2024, 'intl', 77.3, 'revised_geo')],
}


def period_values(key):
    """Read Q1–Q3, the same-period comparator and both 9M amounts.

    The interim financial summary put the quarter first until FY2021.
    Starting in FY2022 it puts the cumulative period first.
    """
    year, q = int(key[1:5]), int(key[-1])
    german = line(key, 'revenue').startswith(('Umsatz', 'Konzern'))
    amounts = {name: {} for name in ('current', 'prior', 'ytd', 'prior_ytd')}
    for field in METRICS:
        text = line(key, field)
        if german:
            text = text.translate(str.maketrans('.,', ',.')).replace('n,a,', 'n.a.')
            if key in ('R2009Q1', 'R2015Q3'):
                # In these two PDFs thousands use spaces. Two adjacent 3-digit
                # quarterly values on the Q3 parent-profit line are separate cells.
                text = text.replace('809 506', '809 | 506')
                text = re.sub(r'(?<=\d) (?=\d{3}\b)', ',', text)
        cells = re.findall(r'\(?-?\d+(?:,\d{3})?(?:\.\d+)?\)?|n\.\s?a\.?', text)
        if key == 'R2007Q1':
            del cells[2]  # additional absolute change column
        assert len(cells) == (4 if q == 1 else 7), (key, field, cells, text)
        for period, offset in [('', 3 if year >= 2022 and q > 1 else 0), ('ytd', 3 if year < 2022 and q > 1 else 0)]:
            cur, prev, pct = cells[offset:offset + 3]
            def number(x):
                return x.replace('(', '-').replace(')', '').replace(',', '')
            a, b = int(number(cur)), int(number(prev))
            if 'a' not in pct:
                assert abs(100 * (a - b) / abs(b) - float(number(pct))) < 0.16, (key, field, a, b, pct)
            amounts[period or 'current'][field] = a
            amounts['prior_ytd' if period else 'prior'][field] = b
    return amounts


def history(annual, year):
    """IFRS diluted EPS is retained unless the company's net list of special
    factors exceeds earnings (or its positive gains exceed underlying income).
    Staff measures recur. Adjusted profit is a screen and a sensitivity only.
    As for AMD, later excluded years leave gaps. Their shares and sales stay.
    """
    start = max(2005, year - 9)
    rows = {y: annual[y] for y in range(start, year + 1)}
    eligible, excluded = {}, {}
    adj = {}
    for y, row in rows.items():
        profit, normalized = row['profit'], row['adjusted_profit']
        adj[y] = row.get('adjusted_eps', round(normalized / row['shares'], 4))
        if profit <= 0 or normalized > 2 * profit or profit > 2 * normalized:
            excluded[y] = dict(eps=row['eps'], profit=profit, adjusted_profit=normalized)
        else:
            eligible[y] = row['eps']
    return dict(published=SOURCES[report(year)]['published'], fy=year,
                sources=[report(y) for y in range(max(start, 2006), year + 1)],
                eps_normalized=eligible, eps_excluded=excluded, adjusted_sensitivity=adj,
                diluted_shares_m={y: v['shares'] for y, v in rows.items()},
                revenue_m={y: v['revenue'] for y, v in rows.items()},
                current=annual[year], prior=annual[year - 1])


# Rule T reads the decade of the FY2006 vintage, the latest annual report public on the
# first model date. Each change comes from the latest report published by then that
# reports both years. Within it the statements (EUR millions) win over the summaries
# (EUR billions). The FY1997-FY2003 changes are German GAAP (HGB), the rest IFRS.
RULE_T_DATE, RULE_T_YEARS = '2008-01-04', range(1997, 2007)
NUMBER = re.compile(r'\(?-?\d[\d,]*(?:\.\d+)?\)?')


def table_row(key, field, years):
    """Map the last numbers of an evidence line to its columns (None skips a change column)."""
    tokens = NUMBER.findall(line(key, field))
    assert len(tokens) >= len(years), (key, field)
    row = {}
    for year, token in zip(years, tokens[-len(years):]):
        if year is not None:
            assert token.startswith('(') == token.endswith(')'), (key, field, token)
            value = float(token.strip('()-').replace(',', ''))
            row[year] = -value if token[0] in '(-' else value
    return row


def rule_t_rows(field, rows):
    if field == 'ebit':
        return ['revenue', 'operating'] if 'operating' in rows else ['revenue', 'ordinary', 'financial']
    return ['revenue', 'cash'] if field == 'cash' else [field]


def rule_t_change(field, a, b):
    """Growth over the absolute prior amount (HGB losses), margins in basis points."""
    if field in ('ebit', 'cash'):
        def margin(r):
            amount = r['cash'] if field == 'cash' else r.get('operating', r.get('ordinary', 0) - r.get('financial', 0))
            return amount / r['revenue']
        return round((margin(b) - margin(a)) * 10000, 1)
    return round((b[field] - a[field]) / abs(a[field]) * 100, 2)


def rule_t(annual):
    tables = []
    for key, src in SOURCES.items():
        for unit, spec in src.get('rule_t', {}).items():
            assert src['published'] <= RULE_T_DATE
            rows = {name: table_row(key, field, years) for name, (field, years) in spec.items()}
            tables.append(dict(source=key, unit=unit, published=src['published'], rows=rows))
            if (key, unit) == ('R2006Q4', 'm'):
                for name, row in rows.items():
                    assert all(annual[y]['ebit' if name == 'operating' else name] == v for y, v in row.items())
    changes, values, used = {f: {} for f in METRICS}, {f: {} for f in METRICS}, set()
    for y in RULE_T_YEARS:
        for field in METRICS:
            fits = [t for t in tables if all({y - 1, y} <= set(t['rows'].get(r, {})) for r in rule_t_rows(field, t['rows']))]
            rank = max((t['published'], t['unit'] == 'm') for t in fits)
            best, = [t for t in fits if (t['published'], t['unit'] == 'm') == rank]
            names = rule_t_rows(field, best['rows'])
            a, b = ({r: best['rows'][r][x] for r in names} for x in (y - 1, y))
            values[field][y] = rule_t_change(field, a, b)
            changes[field][y] = dict(source=best['source'], unit=best['unit'], prior=a, current=b, value=values[field][y])
            used.add(best['source'])
    bounds = {}
    for field, v in values.items():
        s = sorted(v.values())
        med = s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2
        unit = 10 if field in ('ebit', 'cash') else 1
        bounds[field] = [math.floor(x / unit + .5) * unit for x in (2 * s[0] - med, s[0], med, s[-1])]
    sources = sorted(used, key=lambda k: SOURCES[k]['published'])
    return dict(published=SOURCES[sources[-1]]['published'], sources=sources, changes=changes, values=values, thresholds=bounds)


def extract():
    annual = annual_rows()
    calibration = rule_t(annual)
    assert annual[2004]['adjusted_profit'] > 2 * annual[2004]['profit']
    years, prints, dividends = [], [], []
    for year in range(2006, 2027):
        for q in range(1, 5):
            if year == 2006 and q < 4 or year == 2026 and q == 4:
                continue
            key = report(year, q)
            pub = SOURCES[key]['published']
            record = dict(published=pub, source=key, fy=year, q=q, quarter=f'Q{q} {year}')
            if q != 4:
                actual = period_values(key)
                prints.append(dict(**record, **actual))
                continue
            for y, field, value, ref in CHANGES.get(year, ()):
                check_cell(key, ref, value)
                annual[y][field] = value
            years.append(deepcopy(history(annual, year)))
            dividends.append(dict(source=key, published=pub, fy=year, annual=annual[year]['dividend']))
            if year > 2006:
                q3 = prints[-1]
                assert q3['fy'] == year and q3['q'] == 3
                current = {k: annual[year][k] - q3['ytd'][k] for k in METRICS}
                prior = {k: annual[year - 1][k] - q3['prior_ytd'][k] for k in METRICS}
                prints.append(dict(**record, current=current, prior=prior, subtract=q3['source']))
    with (HERE / 'eurusd.csv').open() as f:
        fx = [dict(published=d, usd_per_eur=float(v), source='ECB') for d, v in list(csv.reader(f))[1:]]
    assert len(prints) == 79 and len(years) == 20
    for series in (prints, years, dividends, fx):
        assert all(a['published'] < b['published'] for a, b in zip(series, series[1:]))
    sources = {}
    for k, src in SOURCES.items():
        pages = ', '.join(map(str, sorted({e[0] for e in src['evidence'].values()})))
        sources[k] = {x: src[x] for x in ('published', 'url', 'title', 'supports')}
        if pages:
            sources[k]['supports'] += f' PDF pp. {pages}.'
    sources['ECB'] = dict(published=fx[0]['published'], title='ECB daily reference rate series',
                          url=ECB, supports='Daily USD per EUR. Each observation carries its own publication date.')
    sources['A09'] = dict(published='2009-04-21', title='Deutsche Telekom Form 6-K, ad hoc announcement',
                          url='https://www.sec.gov/Archives/edgar/data/946770/000094677009000021/dtagadhoc.htm',
                          supports='Preliminary revenue and adjusted EBITDA only, revised EBITDA and cash outlook.')
    sources['F25'] = dict(published='2010-06-11', title='Deutsche Telekom Form 25',
                          url='https://www.sec.gov/Archives/edgar/data/946770/000094677010000030/form25.htm',
                          supports='Withdrawal of the NYSE listing, effective ten days after filing.')
    sources['OTC'] = dict(published='2010-06-21', title='First OTCQX quotation of Deutsche Telekom ADRs',
                          url='https://www.telekom.com/en/investor-relations/share/adr-program',
                          supports='Public trading event date. Issuer listing history confirms DTEGY, 1 ADR per ordinary share.')
    sources['SprintDeal'] = dict(published='2018-04-30', title='T-Mobile US merger agreement, Form 8-K',
                                 url='https://www.sec.gov/Archives/edgar/data/1283699/000110465918028086/a18-12444_18k.htm',
                                 supports='Sprint combination agreement. EDGAR acceptance before the open.')
    sources['SprintClose'] = dict(published='2020-04-01', title='T-Mobile US merger completion, Form 8-K',
                                  url='https://www.sec.gov/Archives/edgar/data/1283699/000119312520093622/d886127d8k.htm',
                                  supports='Sprint combination effective April 1. EDGAR acceptance before the open.')
    listings = [dict(published=sources['R2006Q4']['published'], symbol='DT', exchange='NYSE', source='R2006Q4'),
                dict(published=sources['OTC']['published'], symbol='DTEGY', exchange='OTCQX', source='OTC')]
    profiles, events, alternate_guides = [], [], []
    for h in years:
        k = report(h['fy'])
        debt = SOURCES[k]['profile']['net_debt_bn']
        assert f'{debt:.1f}' in line(k, 'debt').replace(',', '.')
        profiles.append(dict(source=k, published=h['published'], **SOURCES[k]['profile']))
        h['date_sources'] = [name for name in SOURCES if name[0] in ('B', 'P') and name[1:] == k[1:]]
        if h['fy'] in (2013, 2024, 2025):
            alternate_guides.append(dict(published=h['published'], fy=h['fy'] + 1,
                                         source=k if h['fy'] == 2013 else 'P' + k[1:],
                                         eps={2013: .60, 2024: 2., 2025: 2.20}[h['fy']]))
    for k, src in SOURCES.items():
        for note in src.get('events', []):
            events.append(dict(published=src['published'], source=k, note=note))
    events += [dict(published=sources['SprintDeal']['published'], source='SprintDeal',
                    note='T-Mobile US has signed a combination agreement with Sprint. The model includes no forecast synergies.'),
               dict(published=sources['SprintClose']['published'], source='SprintClose',
                    note='T-Mobile US completed its combination with Sprint. The model uses actual consolidated results as released.'),
               dict(published=sources['A09']['published'], source='A09',
                    note='The April update indicated first-quarter revenue up about 6% including OTE and projected a 2–4% adjusted EBITDA decline. The model keeps the last full quarter until the Q1 report.'),
               dict(published=sources['F25']['published'], source='F25',
                    note='The company filed to end its NYSE listing.')]
    events.sort(key=lambda e: e['published'])
    return dict(profiles=profiles, events=events, alternate_guides=alternate_guides, listings=listings, ticker='DTEGY', company='Deutsche Telekom AG', sources=sources,
                history_vintages=years, prints=prints, dividends=dividends, rule_t=calibration,
                fx=fx, fx_url=ECB)


if __name__ == '__main__':
    data = extract()
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(OUT, data['rule_t']['thresholds'])
