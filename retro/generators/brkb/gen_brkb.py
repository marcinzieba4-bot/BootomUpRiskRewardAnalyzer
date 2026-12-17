#!/usr/bin/env python3
"""Regenerate the Berkshire Hathaway Class B r2 input ledger.

From the repo root, with pdftotext installed and BRK-B daily chart cached:
    python3 retro/generators/brkb/gen_brkb.py /path/to/scratch --download
With no --download, read the cached SEC submissions (s, s2) and issuer PDFs
and text in the same folder. Earlier transcriptions and page numbers are in
gen_early.py. A primary 8-K keyword review is separate from the table inputs.
"""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import subprocess
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from gen_early import ledger
from statements import figures, tables

HERE = Path(__file__).resolve().parent
RETRO = HERE.parents[1]
BASE = 'https://www.berkshirehathaway.com/'
SEC = 'https://data.sec.gov/submissions/CIK0001067983'
NEWS = json.loads((HERE / 'releases.json').read_text())
PERIODS = [(y, q) for y in range(2006, 2027) for q in range(1, 5)
           if (2006, 3) <= (y, q) <= (2026, 3)]


def report_url(year, quarter):
    if quarter == 4:
        return BASE + f'{year}ar/{year}ar.pdf'
    prefix = ('1st', '2nd', '3rd')[quarter - 1]
    return BASE + f'qtrly/{prefix}qtr{year % 100:02d}.pdf'


def download(root):
    root.mkdir(exist_ok=True, parents=True)
    urls = {'s': SEC + '.json', 's2': SEC + '-submissions-001.json'}
    urls.update({f'{y}q{q}.pdf': report_url(y, q) for y, q in PERIODS})
    urls.update({f'r{k}.pdf': BASE + 'news/' + file for k, file in NEWS.items()})
    for key, url in urls.items():
        doc = root / key
        if not doc.exists():
            req = Request(url, headers={'User-Agent': 'BottomUpRetro research-bot'})
            with urlopen(req, timeout=60) as response:
                doc.write_bytes(response.read())
        if key.endswith('.pdf'):
            subprocess.run(['pdftotext', '-layout', str(doc), str(doc.with_suffix('.txt'))], check=True)


def filings(root):
    rows = {}
    recent = json.loads((root / 's').read_text())['filings']['recent']
    for data in [recent, json.loads((root / 's2').read_text())]:
        for i, form in enumerate(data['form']):
            if form in ('10-K', '10-Q'):
                row = {k: v[i] for k, v in data.items()}
                end = row['reportDate']
                rows[(int(end[:4]), int(end[5:7]) // 3)] = row
    return rows


def trading_days():
    chart = json.loads((RETRO / '.cache/BRK-B.json').read_text())['chart']['result'][0]
    return [dt.datetime.fromtimestamp(t, ZoneInfo('America/New_York')).date().isoformat()
            for t, p in zip(chart['timestamp'], chart['indicators']['quote'][0]['close']) if p]


def q4_rows(full, nine, release):
    # Current and prior year from the SAME dated reports. Use the 10-K
    # quarterly table for revenue when it exists, including its recasts.
    out = []
    for i in [0, 1]:
        a, b = full[i], nine[2+i]
        row = {k: a[k] - b[k] for k in ('net', 'premiums', 'revenue', 'uw', 'ii')}
        if 'q4_revenue' in a:
            row['revenue'] = a['q4_revenue']
        row['shares'] = a['shares']
        row['share_basis'] = 'annual average'
        if release:
            line = re.search(r'Average (?:Class A equivalent|equivalent Class A) shares outstanding[.\s]+[\d,]+.*',
                             release, re.I)
            values = figures(line[0], 4)
            assert values[2+i] == a['shares']
            row['shares'] = values[i]
            row['share_basis'] = 'quarterly average'
        out.append(row)
    return out


def early_disclosures(root, sources):
    # Partial Q1 announcements give no total revenue or complete statement.
    entries = []
    for year, day in [(2009, '05-04'), (2010, '05-03'), (2011, '05-02'), (2016, '05-02')]:
        source = f'BRKP{year}'
        published = f'{year}-{day}'
        if year == 2009:
            url = 'https://www.sec.gov/Archives/edgar/data/1067983/000119312509096976/dex991.htm'
            note = 'Preliminary Q1 operating earnings of about $1.7 billion were disclosed at the annual meeting.'
        else:
            url = BASE + 'news/' + NEWS[f'p{year}']
            text = (root / f'rp{year}.txt').read_text()
            op = figures(re.search('Operating earnings .*', text)[0], 2)[0]
            net = figures(re.search('Net earnings .*', text)[0], 2)[0]
            note = f'Preliminary Q1 after-tax operating earnings of ${op:,}M and net earnings of ${net:,}M were announced.'
        sources[source] = dict(published=published, title=f'Berkshire preliminary Q1 FY{year} figures', url=url)
        entries.append(dict(source=source, published=published, note=note))
    return entries


def effective_date(row, days):
    accepted = dt.datetime.fromisoformat(row['acceptanceDateTime'].replace('Z', '+00:00'))
    eastern = accepted.astimezone(ZoneInfo('America/New_York'))
    cutoff = eastern.date() + dt.timedelta(days=int(eastern.hour >= 16))
    return next(day for day in days if day >= cutoff.isoformat()), eastern


def generate(root):
    h = ledger()
    sources, initial = h['sources'], h['annual']
    days, sec = trading_days(), filings(root)
    for year in range(1998, 2007):
        row = sec[(year, 4)]
        source = sources[f'BRKH{year}']
        assert row['accessionNumber'] in source['title']
        source['published'], eastern = effective_date(row, days)
        source['accepted_et'] = eastern.isoformat()
    sources['BRKS'] = dict(published='2010-01-21', title='Berkshire Class B split and conversion ratio',
                            url=BASE + 'news/' + NEWS['split'])
    split = (root / 'rsplit.txt').read_text()
    assert '50-for-1' in split and '1,500 shares of New Class B' in split
    preliminary = early_disclosures(root, sources)
    prints, vintages = [], []
    history = {int(y): dict(r) for y, r in initial.items()}
    for year, q in PERIODS:
        key = f'{year}q{q}'
        row = sec[(year, q)]
        published, eastern = effective_date(row, days)
        title = f'Q{q} FY{year} results'
        source = f'BRK{year}Q{q}'
        sources[source] = dict(title=f"{title} ({row['form']} {row['accessionNumber']})",
                               url=report_url(year, q), published=published, accepted_et=eastern.isoformat())
        text = (root / f'{key}.txt').read_text()
        cols = tables(text, year, q)
        ids = [source]
        release = ''
        if key in NEWS:
            release = (root / f'r{key}.txt').read_text()
            release_id = f'BRKR{year}Q{q}'
            sources[release_id] = dict(title=f'{title} (Berkshire news release)',
                                       url=BASE + 'news/' + NEWS[key], published=published)
            ids.append(release_id)
            if key == '2018q1':
                assert 'unrealized gains/losses of our equity security investments' in ' '.join(release.split())
                accounting = dict(source=release_id, published=published,
                                  note='Since FY2018, changes in unrealized equity gains and losses enter net earnings. '
                                       'This can make GAAP EPS a volatile guide to the operating businesses.')
            # Guard against a mistyped URL or a release arriving after the filing.
            dated = re.search(r'([A-Z][a-z]+ \d{1,2}, 20\d\d)', release)
            stamp = dt.datetime.strptime(dated[1], '%B %d, %Y').date()
            assert 0 <= (dt.date.fromisoformat(published) - stamp).days <= 4, key
        if q == 3:
            nine = cols
        if q != 4:
            actual, prior = cols[:2]
        else:
            assert 'Berkshire has not declared a cash dividend since 1967' in ' '.join(text.split())
            for i, a in enumerate(cols):
                history[year-i] = {k: v for k, v in a.items() if k != 'q4_revenue'}
                history[year-i]['sources'] = [source]
            if year <= 2020:
                # The five-year table revises two more years of total revenue.
                clean = re.sub('[. ]{2,}', ' ', text.replace('\xa0', ' '))
                selected = list(re.finditer('selected financial data', clean, re.I))[-1]
                block = clean[selected.start():][:2400]
                totals = figures(re.search(r'Total revenues.*', block)[0], 5)
                assert totals[:3] == [r['revenue'] for r in cols]
                for i in [3, 4]:
                    a = history[year-i]
                    history[year-i] = dict(a, revenue=totals[i], sources=a['sources'] + [source])
            if year == 2006:
                assert all(cols[0][k] == initial['2006'][k] for k in ('net', 'eps', 'shares', 'uw', 'ii', 'revenue', 'premiums'))
            if year == 2017:
                assert re.search(r'Tax Cuts and Jobs Act of 2017.*29,106', text)
                assert cols[0]['net'] < 2 * 29106
            # Initial history starts after the individually disclosed FY2001
            # terrorist-attack losses. Later exclusions enter as latest-year gaps.
            annual = {}
            for y in range(max(2002, year - 9), year + 1):
                a = dict(history[y])
                if y == 2017:
                    a['exclude_eps'] = 'Tax Act benefit above half of net earnings'
                    a['sources'] = list(dict.fromkeys(a['sources'] + ['BRK2017Q4']))
                elif a['eps'] <= 0:
                    a['exclude_eps'] = 'GAAP loss'
                annual[str(y)] = a
            vintages.append(dict(published=published, source=source, fiscal_years=annual, dividend=0))
            if year == 2006:
                continue
            actual, prior = q4_rows(cols, nine, release)
            ids.append(f'BRK{year}Q3')
        if (year, q) < (2007, 2):
            continue
        if release:
            op = re.search(r'^\s*Operating earnings[.$ \t]+[\d,]+.*', release, re.M | re.I)
            actual['operating_earnings'] = figures(op[0], 2 if q == 1 else 4)[0]
        prints.append(dict(quarter=f'Q{q} FY{year}', published=published, sources=ids, actual=actual, year_ago=prior))
    assert len(prints) == 78 and len(vintages) == 20
    return dict(
        _doc='Berkshire Hathaway. USD millions except GAAP EPS and share counts on an equivalent Class A basis. '
             'After-tax insurance underwriting (uw) and investment income (ii) come from the MD&A. '
             'Published is the effective US trading date. Q4 is the year less nine months except for direct quarterly disclosures.',
        ticker='BRK.B', start='2008-01-04', end='2026-12-11',
        business='Berkshire combines insurance and reinsurance with a diversified group of operating businesses.',
        history_note='The opening EPS history starts after FY2001. The FY2005 five-year table reports a $1.5B after-tax attack loss against $795M of net earnings.',
        old_ratio=30, split=dict(published='2010-01-21', source='BRKS', factor=50),
        sources=sources, accounting=accounting, calibration=initial, history_vintages=vintages, prints=prints, preliminary=preliminary)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch', type=Path)
    parser.add_argument('--download', action='store_true')
    parser.add_argument('--out', type=Path, default=RETRO / 'facts' / 'BRK.B.json')
    args = parser.parse_args()
    if args.download:
        download(args.scratch)
    args.out.write_text(json.dumps(generate(args.scratch), indent=1, ensure_ascii=False) + '\n')
