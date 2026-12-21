#!/usr/bin/env python3
"""Check the offline ledger, optionally re-reading every source PDF and ECB fixing.

python3 retro/generators/dtegy/verify_sources.py
python3 retro/generators/dtegy/verify_sources.py --cache /tmp/dtegy --download
The second command requires curl and pdftotext (Poppler). It uses the cache
directory only for source documents. Re-run without --download to work offline.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import unicodedata
from zipfile import ZipFile

from gen_dtegy import extract, OUT, SOURCES, ECB


def clean(text):
    return ' '.join(unicodedata.normalize('NFKC', text).replace('\u00ad', '').split())


def verify(directory, download):
    def cached(name, url):
        path = directory / name
        if not path.exists() and download:
            subprocess.run(['curl', '-fsSL', '--retry', '2', '--max-time', '120', url, '-o', str(path)], check=True)
        return path

    def check_pdf(item):
        key, record = item
        path = cached(key + '.pdf', record['url'])
        assert sha256(path.read_bytes()).hexdigest() == record['sha256'], (key, 'different PDF')
        text = subprocess.run(['pdftotext', '-layout', str(path), '-'], check=True, capture_output=True)
        pages = [set(map(clean, page.split('\n'))) for page in text.stdout.decode('utf-8').split('\f')]
        for field, (number, excerpt) in record['evidence'].items():
            assert excerpt in pages[number-1], (key, number, field)
        return len(record['evidence'])

    directory.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        n = sum(pool.map(check_pdf, SOURCES.items()))
    print(f'{len(SOURCES)} matching issuer PDFs, {n} field and page checks')
    with ZipFile(cached('eurofxref-hist.zip', ECB)) as z:
        rows = csv.reader(z.read(z.namelist()[0]).decode('utf-8').splitlines())
        assert next(rows)[:2] == ['Date', 'USD']
        observed = {d: float(x) for d, x, *_ in rows if '2005-01-01' <= d <= '2026-12-11'}
    return observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path)
    parser.add_argument('--download', action='store_true')
    args = parser.parse_args()
    if args.download and not args.cache:
        parser.error('--download requires --cache')
    facts = extract()
    assert json.dumps(facts, ensure_ascii=False, indent=2) + '\n' == OUT.read_text(encoding='utf-8')
    registry = facts['sources']
    for group in ('prints', 'dividends', 'events', 'profiles', 'alternate_guides', 'listings', 'fx'):
        for row in facts[group]:
            assert registry[row['source']]['published'] <= row['published']
    for h in facts['history_vintages']:
        for k in h['sources'] + h['date_sources']:
            assert registry[k]['published'] <= h['published']
        used = set(h['eps_normalized'])
        omitted = set(h['eps_excluded'])
        years = set(h['diluted_shares_m'])
        assert used and used.isdisjoint(omitted) and (used | omitted) == years == set(h['revenue_m'])
        assert len(years) <= 10 and max(years) == h['fy']
    print(f"{len(facts['history_vintages'])} annual vintages, {len(facts['prints'])} quarters, "
          f"{len(facts['events'])} dated updates. Ledger regenerated exactly.")
    if args.cache:
        rates = verify(args.cache, args.download)
        assert rates == {r['published']: r['usd_per_eur'] for r in facts['fx']}
        print(f'{len(rates)} ECB daily USD per EUR rates verified')


if __name__ == '__main__':
    main()
