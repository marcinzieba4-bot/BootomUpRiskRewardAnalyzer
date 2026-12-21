#!/usr/bin/env python3
"""Regenerate the MS release ledger from EDGAR complete submissions (lxml).

Supply a directory holding the SHA-256 checked raw .txt submissions specified in
sources.csv. No price data or hindsight files are read here.
"""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

from lxml import html

HERE = Path(__file__).resolve().parent


def read_tables(raw):
    """Keep row order in the primary release, then its Financial Supplement."""
    tables = []
    release = None
    for doc in raw.split(b'<DOCUMENT>'):
        if not re.search(b'<TYPE>EX-99', doc[:100]):
            continue
        tree = html.fromstring(doc.split(b'<TEXT>')[-1])
        if release is None:
            release = ' '.join(tree.text_content().split())
        for table in tree.iter('table'):
            rows = []
            for row in table.iter('tr'):
                cells = [' '.join(c.text_content().split()) for c in row.xpath('./td|./th')]
                cells = [c.replace('$', '').strip() for c in cells if c not in ('$', '%', '', ')', '%)')]
                if len(cells) >= 1:
                    rows.append((cells[0].lower(), cells[1:]))
            if rows:
                tables.append(rows)
    return release, tables


def number(cell):
    value = cell.replace(',', '').replace('(', '-').replace(')', '')
    if value in ('-', '--', '—', '–'):
        return 0
    return float(value) if '.' in value else int(value)


def segment_growth(current, previous):
    prior = dict(previous)
    return {name: (value / prior[name] - 1) * 100 for name, value in current
            if prior.get(name, 0) > 0}


def extract(raw, filed, fiscal_year, q):
    release, tables = read_tables(raw)
    data = [row for table in tables for row in table]

    def first(pattern, rows=data, size=3):
        return next(v for k, v in rows if re.fullmatch(pattern, k) and len(v) >= size)

    # The release's consolidated income statement has three quarterly columns.
    # Through Q1 2010 they are current, year ago, sequential. Later they are
    # current, sequential, year ago. Q4 reports add the two full-year columns.
    statement = next(t for t in tables if any(k == 'compensation and benefits' for k, v in t))
    prior = 1 if filed < '2010-07' else 2
    periods = next([k] + v for k, v in (tables[tables.index(statement)-1] if filed.startswith("2007-09") else statement) if re.match(r'[a-z]+ \d+, ?20\d\d', k) and len(v) >= 2)
    assert periods[0][:3] == periods[prior][:3].lower() and periods[0][:3] != periods[3-prior][:3].lower(), periods
    assert str(fiscal_year) in periods[0] and str(fiscal_year - 1) in periods[prior]
    fields = {
        'net_revenue_m': first('net revenues', statement),
        'compensation_m': first('compensation and benefits', statement),
        'operating_expenses_m': first('total non-interest expenses', statement),
        'pretax_income_m': first(r'income.*before.*taxes|from unconsolidated investees and taxes', statement),
        'tax_expense_m': first(r'provision.*for income taxes|income tax provision.*from continuing operations', statement),
    }
    for k, v in statement:
        if k == 'provision for credit losses':
            fields['credit_provision_m'] = v

    # Use diluted EPS from continuing operations whenever separately disclosed.
    i = next(i for i, (k, v) in enumerate(data) if k == 'earnings per diluted share' and (len(v) >= 5 or filed.startswith('2019-04') and len(v) == 3))
    fields['diluted_eps'] = data[i][1]
    if data[i-2][0] == 'income from continuing operations':
        fields['diluted_eps'] = data[i-2][1]
    if data[i-1][0] == 'earnings per diluted share from continuing operations':
        fields['diluted_eps'] = data[i-1][1]
    # The 99.2 supplement originally displayed five to eight quarters in time
    # order. Its three-quarter format began one release earlier than 99.1's.
    assets = first(r'(?:total )?assets(?: \(millions\))?')
    bidx = (3+q, q-1) if filed < '2010-04' else (0, 2)
    if filed < '2008-06':
        # The summary includes junior subordinated debt in "Shareholders'
        # equity (millions) (6)". The reconciliation gives GAAP equity.
        equity = first("shareholders' equity")
        for index in bidx:
            assert number(equity[index]) == (number(first('common equity')[index])
                                             + number(first('preferred equity')[index]))
    elif filed < '2015-07':
        equity = first(r"(?:morgan stanley )?shareholders' equity.*")
    else:
        common = first('common equity')
        preferred = first(r'preferred equity(?: .*|)')
        equity = [str(number(c) + number(p)) for c, p in zip(common[:3], preferred[:3])]
    sh = first(r'diluted|average diluted common shares outstanding.*')
    scale = 1000000 if filed < '2010-04' else (1000 if filed < '2011' else 1)
    shares_ix = bidx[0] if filed[:4] == '2009' or filed.startswith('2010-01') else 0
    dividend = re.search(r'\$([0-9.]+) quarterly dividend per (?:common )?share', release, re.I)
    if not dividend:
        dividend = re.search(r'quarterly (?:common stock )?dividend (?:increased )?to \$([0-9.]+) per share', release, re.I)
    if filed.startswith('2009-04'):
        dividend = re.search(r'reduced the quarterly dividend per common share covering.+?to \$([0-9.]+) ', release, re.I)
    assert dividend, filed

    def bundle(column):
        b = {k: number(v[column]) for k, v in fields.items()}
        assert (b['net_revenue_m'] - b['operating_expenses_m'] - b.get('credit_provision_m', 0)
                == b['pretax_income_m']), b
        return b

    actual, year_ago = bundle(0), bundle(prior)
    for row, col in zip((actual, year_ago), bidx):
        row.update(total_assets_m=number(assets[col]), shareholders_equity_m=number(equity[col]))
        assert 5 < row['total_assets_m'] / row['shareholders_equity_m'] < 60, row
    actual['diluted_shares_m'] = number(sh[shares_ix]) / scale
    assert 500 < actual['diluted_shares_m'] < 2500, actual
    result = dict(actual=actual, year_ago=year_ago, quarterly_dividend=float(dividend.group(1)),
                  sequential_revenue_m=number(fields['net_revenue_m'][3-prior]))
    if filed.startswith('2009-04'):
        # A separate transition-month distribution accompanies the regular dividend.
        stub = re.search(r'declared a \$([\d.]+) dividend per common share covering the period from December 1', release)
        total = re.search(r'total dividend of \$([\d.]+) per common share', release)
        result['stub_dividend'] = float(stub.group(1))
        assert round(result['quarterly_dividend'] + result['stub_dividend'], 6) == float(total.group(1))
    if q == 4:
        annual = bundle(5)
        annual['fiscal_end'] = str(fiscal_year) + ('-11-30' if fiscal_year <= 2008 else '-12-31')
        if fiscal_year == 2009:
            annual_shares = first('weighted average common shares outstanding and common stock equivalents.*')[-1]
        else:
            annual_shares = sh[3 if len(sh) == 5 else 5]
        annual['diluted_shares_m'] = number(annual_shares) / scale if fiscal_year != 2009 else number(annual_shares)
        assert 500 < annual['diluted_shares_m'] < 2500, (annual, sh)
        seg = next(i for i, (k, v) in enumerate(data)
                   if k.startswith('institutional securities') and len(v) >= 7
                   and data[i+3][0].startswith('intersegment eliminations')
                   and 'net revenues' in data[i+4][0])
        annual['groups'] = []
        comparative = bundle(6)
        comparative['groups'] = []
        for label, values in data[seg:seg+4]:
            name = re.sub(r' \(\d+\)$', '', label).title()
            now, prev = number(values[5]), number(values[6])
            annual['groups'].append([name, now])
            comparative['groups'].append([name, prev])
        for row in (annual, comparative):
            assert sum(v for k, v in row['groups']) == row['net_revenue_m'], row
        annual['group_growth'] = segment_growth(annual['groups'], comparative['groups'])
        # Starting with Q4 FY2016 the release compares total EPS, which cannot
        # overwrite the previous year's separately published continuing EPS.
        if fiscal_year >= 2016:
            comparative.pop('diluted_eps')
        # Use the issuer's full-year figures excluding discrete tax effects
        # and acquisition integration costs. DVA is a recurring trading mark.
        if 2017 <= fiscal_year <= 2022:
            adjustment = first('earnings per diluted share excluding net discrete tax provision / benefit'
                               if fiscal_year == 2017 else 'adjusted earnings per diluted share', size=7)
            annual['adjusted_eps'] = number(adjustment[5])
            annual['adjustment'] = 'net discrete tax items' if fiscal_year <= 2019 else 'integration expenses'
            if fiscal_year == 2017:
                # The tax reconciliation gives FY2016 on this basis for the first time.
                comparative.update(adjusted_eps=number(adjustment[6]), adjustment=annual['adjustment'])
        if fiscal_year in (2020, 2021, 2022):
            # Firm-wide pre-tax costs in the financial metrics footnotes.
            costs = {2020: 231, 2021: 456, 2022: 470}[fiscal_year]
            assert f'${costs} million' in release
            annual['integration_m'] = costs
        result['annual'] = annual
        # FY2009 compared December to December. The prior fiscal year ended
        # in November. Do not put that calendar comparison in fiscal history.
        if fiscal_year == 2009:
            annual['comparison'] = 'calendar year ended December 2008'
        elif fiscal_year > 2007:
            result['comparative'] = comparative
        if year_ago['net_revenue_m'] <= 0:
            result['ytd_revenue_m'] = [annual['net_revenue_m'], number(fields['net_revenue_m'][6])]
    return result


def load(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


def generate(folder):
    facts = load('calibration.json')
    facts.update(
        start='2008-01-04', end='2026-12-11',
        kind='DURABLE',
        guidance_note='No numeric consolidated revenue, EPS or margin guide in the covered filings. '
                      'Use the latest comparable net revenue growth and no margin step.',
        prints=[], history_vintages=[], profiles=[],
    )
    for row in facts['calibration']:
        row['published'] = facts['sources'][row['source']]['published']
    sources = facts['sources']
    sources['K2006'] = dict(
        published='2007-02-13', accepted_et='2007-02-12T20:30:30-05:00', title='Morgan Stanley FY2006 Form 10-K',
        url='https://www.sec.gov/Archives/edgar/data/895421/000119312507027693/d10k.htm',
        supports='Business segments and market risks')
    with (HERE / 'sources.csv').open(encoding='utf-8', newline='') as stream:
        for record in csv.DictReader(stream):
            fy, q = int(record['fy']), int(record['q'])
            filed = record['filed']
            raw = (folder / f'{filed}.8K.txt').read_bytes()
            if hashlib.sha256(raw).hexdigest() != record['sha256']:
                raise ValueError(f'Unexpected filing bytes on {filed}')
            accepted = re.search(rb'<ACCEPTANCE-DATETIME>([0-9]+)', raw)[1].decode()
            assert accepted == re.sub(r'\D', '', record['accepted_et'][:19])
            label = f'Q{q} FY{fy}'
            sid = f'R{fy}Q{q}'
            published = record['published']
            sources[sid] = dict(published=published, accepted_et=record['accepted_et'],
                                title=f'{label} results (Morgan Stanley 8-K)',
                                url=record['url'],
                                supports='Exhibits 99.1 and 99.2, consolidated statements, '
                                         'segment and per-share data, balance sheet and common dividend')
            if filed < '2008-06':
                sources[sid]['supports'] += '. Equity from the reconciliation before junior subordinated debt.'
            if fy == 2017 and q == 4:
                sources[sid]['supports'] += '. Net discrete tax reconciliation includes the FY2016 comparative.'
            result = extract(raw, filed, fy, q)
            annual = result.pop('annual', None)
            comparative = result.pop('comparative', None)
            eps_q = result['actual'].pop('diluted_eps')
            facts['prints'].append(dict(fy=fy, q=q, quarter=label, published=published,
                                        source=sid, eps_q=eps_q, **result))
            if annual:
                years = {str(fy): annual}
                if comparative:
                    years[str(fy-1)] = comparative
                facts['history_vintages'].append(dict(published=published, source=sid,
                                                      fiscal_years=years))

    for item in load('annual_filings.json') + load('quarterly_updates.json') + load('revisions.json'):
        sid = item['id']
        sources[sid] = item['source']
        stamp = dict(source=sid, published=item['source']['published'])
        if 'annual' in item:
            for year, row in item['annual'].items():
                if 'groups' in row:
                    assert sum(v for k, v in row['groups']) == row['net_revenue_m'], (year, sid)
                    prior = item['annual'].get(str(int(year)-1), {})
                    row['group_growth'] = segment_growth(row['groups'], prior.get('groups', []))
                    if sid == 'K2009' and year == '2009':
                        row['comparison'] = 'fiscal year ended November 2008'
            facts['history_vintages'].append(dict(**stamp, fiscal_years=item['annual']))
        for revision in [item, item.get('previous', {})]:
            if 'q' not in revision:
                continue
            p = next(p for p in facts['prints'] if (p['fy'], p['q']) == (revision['fy'], revision['q']))
            update = {k: revision[k] for k in ('actual', 'year_ago', 'sequential_revenue_m') if k in revision}
            if 'diluted_eps' in update.get('actual', {}):
                update['eps_q'] = update['actual'].pop('diluted_eps')
            p.setdefault('restated', []).append(dict(**stamp, **update))

    profiles = load('profiles.json')
    expected = [sid for sid in sources if re.fullmatch('K[0-9]{4}', sid)]
    if set(expected) != set(profiles):
        raise ValueError('Every annual report needs its own filing-based risk assessment')
    for sid in sorted(profiles):
        source = sources[sid]
        source['supports'] = source['supports'].rstrip('.') + '. Business risks in ' + profiles[sid]['section'] + '.'
        facts['profiles'].append(dict(source=sid, published=source['published'], **profiles[sid]))
    facts['history_vintages'].sort(key=lambda v: v['published'])
    for p in facts['prints']:
        p.get('restated', []).sort(key=lambda v: v['published'])
    assert len(facts['prints']) == 77
    return facts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(generate(args.folder), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
